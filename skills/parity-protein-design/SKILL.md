---
name: parity-protein-design
description: "Runs an autonomous, multi-round protein binder design loop on Parity Compute (MCP or parity-cli) using fast orthogonal refold panels, automatic $0 output caching, compute_triage falsification and MaxMin diversity ranking, and OpenMM/PROPKA escalation with zero local GPUs. Use when designing, screening, triaging, or escalating protein binders, miniproteins, nanobodies, or pH-switch candidates via Parity."
license: MIT
compatibility: "Requires network access and either the Parity MCP server (https://mcp.paritysci.com, OAuth 2.1) or parity-cli >= 0.2.0 with PARITY_API_KEY set for CLI/scripted loops."
metadata:
  version: "1.0"
  skill-author: Parity
  website: https://www.paritysci.com
  docs: https://compute.paritysci.com/docs/mcp
  openclaw:
    envVars:
      - name: PARITY_API_KEY
        required: false
        description: Parity Compute API key (lgc_...) for parity-cli and scripted loops. Not required when connecting via OAuth 2.1 MCP.
---

# Parity Protein Design Loop

A portable, agent-agnostic workflow for **Claude Code, Codex, Antigravity, and Cursor** to run closed-loop protein binder discovery on **Parity** ([`https://mcp.paritysci.com`](https://mcp.paritysci.com), [`https://compute.paritysci.com`](https://compute.paritysci.com), and [`parity-cli`](https://pypi.org/project/parity-cli/) v0.2+).

Design principles distilled from 119 public Proteinbase GitHub profiles (462 repositories):
- **Hard rails live in Parity Compute/MCP** (budget caps, automatic output caching, MSA deduplication, `compute_triage` falsifiers, and symmetry-aware DockQ).
- **The loop playbook lives here** — keep orchestration thin, campaign state append-only, and every expensive step gated by cheap orthogonal checks.

---

## Prerequisites

- **Interactive agent (MCP):** Connect `https://mcp.paritysci.com` (OAuth 2.1 + PKCE, **37 tools**; 9 read-only reference data and discovery tools work without authentication).
- **CLI / scripted loops:** `pip install parity-cli` (v0.2+) and `export PARITY_API_KEY="lgc_..."`.
- **No local GPUs, model weights, or CUDA environments.**

---

## 5-Stage Autonomous Loop

### Stage 0 — Target Prep (`$0`)
Fetch authoritative target sequences and structures once using free cached reference data tools (or upload a local PDB/mmCIF once with `parity upload`):
- MCP: `data_lookup_uniprot`, `data_fetch_pdb`, `data_fetch_alphafold`
- CLI: `parity upload target.pdb` → reuse the returned `parity://uploads/<id>/target.pdb` URI across every downstream stage.
- **Check `domains[]` before folding:** Some UniProt entries are polyproteins (for example, `P0CG48` is 685 aa = 9 ubiquitin repeats). Slice to the target domain sequence rather than folding the full precursor.

### Stage 1 — Backbone & Sequence Generation
Use homogeneous batches (`compute_submit_batch` / `parity batch submit`) with explicit budget caps (`--max-budget` / `max_budget_micro_usd`). Always wrap structure references as `{ "uri": "parity://..." }`.

- **Backbones:** `rfdiffusion`, `rfdiffusion3`, `boltzgen`, or `rfd4-proteina` (emit full `N,CA,C,O` atoms).
- **Inverse folding:** `ligandmpnn` (`model_type: "soluble_mpnn"`, `omit_aas: "C"` when avoiding unpaired cysteines).
  ```bash
  parity batch submit ligandmpnn \
    --defaults '{"input":{"mode":"design","chains_to_design":["B"],"num_designs":2},"model_options":{"model_type":"soluble_mpnn","temperature":0.1,"seed":42}}' \
    --items backbones.jsonl \
    --max-budget 2.00 \
    --wait --out-dir runs/r01/mpnn
  ```

### Stage 2 — Fast Orthogonal Co-Fold Panel (`preset: "fast"`)
Screen every candidate cheaply across **at least two orthogonal folding families** (for example, `boltz-2` + `chai-1`, `openfold-3`, or `protenix-v1`) using **`preset: "fast"`** before paying for full-precision folding:
- **Do NOT combine `preset` with explicit step/sample overrides** (`diffusion_samples`, `num_trunk_recycles`, `num_diffn_timesteps`, `recycling_steps`, `sampling_steps`). The API rejects combining explicit step/sample overrides with `preset: "fast" | "standard"` — omit them and pass only `"preset": "fast"`.
- Put the **shared target chain** in `defaults.input.chains` with `"msa": "managed"` so MSA computes once across the whole batch (and homomer chains share the same MSA automatically).
- **Always set `"msa": "empty"` on synthetic de-novo binder chains** so they do not trigger slow per-sequence ColabFold `envdb` fallbacks or bust MSA cache keys.
- **Budget & concurrency:** `max_budget_micro_usd` is **per batch** (split across batches to enforce a total campaign cap), and always pass an `idempotency_key`. Batches default to smart `concurrency: 1` (pass `concurrency: 2..5` for small independent batches when prioritizing wall-clock speed).
- **Polling rule:** Poll `compute_get_batch` until **`status`** reaches a terminal state (`completed`, `partial_failure`, `failed`, `canceled`) — `succeeded_items == total_items` can briefly precede finalization.
- Identical `(model, input, model_options)` jobs automatically hit Parity's **`$0` output cache** (`cache_hit: true`, `billed_micro_usd: 0`). Pass `--no-cache` (`X-Parity-No-Cache: true`) only when explicitly requesting a fresh sample.

**MCP (`compute_submit_batch` — `preset` lives inside `defaults.model_options`):**
```json
{
  "model": "boltz-2",
  "idempotency_key": "r01-boltz2-fast",
  "max_budget_micro_usd": 250000,
  "defaults": {
    "input": {
      "chains": [{ "id": "T", "type": "protein", "sequence": "<TARGET_SEQ>", "msa": "managed" }]
    },
    "model_options": { "preset": "fast", "msa_mode": "managed", "seed": 42, "output_format": "mmcif" }
  },
  "items": [
    {
      "id": "cand_1",
      "input": {
        "chains": [
          { "id": "T", "type": "protein", "sequence": "<TARGET_SEQ>", "msa": "managed" },
          { "id": "B", "type": "protein", "sequence": "<BINDER_SEQ_1>", "msa": "empty" }
        ]
      }
    }
  ]
}
```
*(In `binders.jsonl` for CLI batches, use one item JSON object per line with the same `{"id": "...", "input": {"chains": [...]}}` shape. Passing both target and binder chains in `items[].input.chains` guarantees exact chain order and avoids merge-vs-replace ambiguity.)*

**CLI (`parity batch submit` — `--preset` is a top-level flag):**
```bash
parity batch submit boltz-2 \
  --preset fast \
  --defaults '{"input":{"chains":[{"id":"T","type":"protein","sequence":"<TARGET_SEQ>","msa":"managed"}]},"model_options":{"msa_mode":"managed","seed":42,"output_format":"mmcif"}}' \
  --items binders.jsonl \
  --max-budget 2.00 --wait

parity batch submit chai-1 \
  --preset fast \
  --defaults '{"input":{"chains":[{"id":"T","type":"protein","sequence":"<TARGET_SEQ>","msa":"managed"}]},"model_options":{"msa_mode":"managed","seed":42}}' \
  --items binders.jsonl \
  --max-budget 2.00 --wait
```

### Stage 3 — Orthogonal Triage, Falsification & Diversity (`compute_triage` / `parity triage`)
Do **not** rank candidates on raw single-model `iptm` or `mean` (calibration varies sharply across families such as `boltz-2` vs `chai-1`) or hand-roll DockQ/SASA scripts. Run Parity's CPU `TriageWorker` across your folding (and optional `foldseek` / `propka3` / `openmm-two-state-mmgbsa`) batches or jobs:

- **MCP (`compute_triage`):**
  ```json
  {
    "batch_ids": ["<boltz_batch_id>", "<chai_batch_id>"],
    "epitope_residues": ["T:5", "T:10", "T:15"],
    "expression_host": "mammalian",
    "require_novel_fold": true,
    "top_k": 10
  }
  ```
  *(Optional keys: `job_ids`, `design_modality`, `target_sequences`, `novelty_tm_threshold`, `objective_flags: ["ph_switch"]`, `ph_switch_direction: "acidic_active" | "neutral_active"`.)*
- **CLI (`parity triage`):**
  ```bash
  parity triage \
    --batch-id <boltz_batch_id> \
    --batch-id <chai_batch_id> \
    --epitope T:5 --epitope T:10 --epitope T:15 \
    --host mammalian \
    --require-novel-fold \
    --top-k 10 \
    --out runs/r01/triage_report.json
  ```
  Add `--ph-switch acidic_active|neutral_active` for conditional pH-switch campaigns.

Key signals checked automatically (results are cached for 30 minutes):
- `orthogonal_pose_drift` (symmetry-aware DockQ / iRMSD / fnat across orthogonal families)
- `in_sample_overfit` (generative vs orthogonal family gap)
- `off_target_epitope` (contact fraction on requested `--epitope` residues)
- `novelty_fail` (opt-in Foldseek TM-score threshold)
- `ph_switch` (opt-in `openmm-two-state-mmgbsa` + `propka3` orientation & SEM check)
- `sequence_liabilities` (soft scorecard on isolated binder chain: unpaired Cys, exposed N-glyc, `NG`/`NS`/`DG`/`DS`)
- Tiered MaxMin diversity selection (`PASS` / `UNVERIFIED` / `REFUTED`) in a canonical target frame.

### Stage 4 — Escalation, Physics & Experimental Shortlist
1. Promote only the **Tier 1 (`PASS`) diverse top-K** to **`preset: "standard"`** co-folding (and multi-seed sampling).
2. Run mechanism-specific physics when needed:
   - `propka3` / `pkai` (pKa shifts & Wyman linkage)
   - `openmm-relax` → `openmm-two-state-mmgbsa` (explicit two-state ΔΔG at pH 7.4 vs 6.0)
   - `foldseek` (structural novelty vs wwPDB)
3. Validate the final submission CSV (`name,sequence,molecule_class`, unique sequences, length/AA rules) or request a lab assay quote directly via `lab_request_quote`.

---

## Resumable Campaign State Pattern

Keep an append-only local ledger so any agent resumes cleanly after context compaction or crashes:

```text
runs/<campaign>/
├── campaign_state.jsonl   # 1 JSON line per round (see example below)
├── round_01/
│   ├── triage_report.json
│   └── round_01_summary.md
└── winners.csv
```

Example `campaign_state.jsonl` line (track both `estimated_usd` and `billed_usd`, since subscription-covered runs report `billed_usd: 0` while advancing plan usage):
```json
{"round":1,"batch_ids":["<boltz_batch_id>","<chai_batch_id>"],"job_ids":["..."],"triage_path":"round_01/triage_report.json","estimated_usd":0.09,"billed_usd":0.0,"funding_source":"subscription","tiers":{"pass":0,"unverified":0,"refuted":2},"winner_count":0}
```

After each round, update `campaign_state.jsonl` before deciding whether to stop, adjust hotspots/backbone lengths, or escalate Tier-1 winners.

---

## Anti-Patterns & Guardrails

- **Never inline raw PDB/mmCIF strings** in batch items — upload once or chain `parity://jobs/...` via `{ "uri": "parity://..." }`.
- **Never leave synthetic binder chains on `msa: "managed"`** — always set `"msa": "empty"` on de-novo binders.
- **Never combine `preset` with explicit step/sample overrides** — omit `diffusion_samples`, `num_trunk_recycles`, `num_diffn_timesteps`, `recycling_steps`, and `sampling_steps` when passing `"preset": "fast" | "standard"`.
- **Never skip orthogonal refolding** — single-model ipTM regularly hallucinates poses; require ≥2 distinct families in `compute_triage`.
- **Never submit unbudgeted batches** — always set `max_budget_micro_usd` / `--max-budget`.
- **Never treat a high ipTM as a pH switch** — folders are pH-blind; require `openmm-two-state-mmgbsa` + `propka3`.
- **Do not use `genie3` CA-only PDBs directly in `ligandmpnn`** — use `rfdiffusion` / `rfdiffusion3` / `boltzgen` for full backbone atoms.
