---
name: biophysical-binding-analysis
description: "Processes raw biophysical binding-kinetics and calorimetry instrument files — Cytiva/GE Biacore T200 SPR (.bme), Sartorius/ForteBio Octet BLI (.frd / HTSettings.efrd), and Malvern MicroCal VP-ITC / iTC200 / PEAQ-ITC (.itc / .apj) — plus deterministic 1H NMR peak-table candidate ranking and round-trip verified editable ChemDraw (.cdxml) export via the hosted MyMol Chemistry MCP server (Streamable HTTP, no API key required). Use when a scientific agent needs vendor-validated 1:1 mass-transport SPR fitting, Octet BLI kon/koff/KD fitting, one-site ITC thermodynamic fitting with c-value and identifiability QC flags, or shipped open-licensed sample runs (t200_usp5, octet_r8, peaq_apj)."
license: MIT
compatibility: Requires network access to chemillusion.com (Streamable HTTP MCP at https://chemillusion.com/mcp/marketplace/mcp, no credentials required) and an MCP-capable host, or curl/Python stdlib for direct JSON-RPC POST requests.
metadata:
  version: "1.0"
  last-reviewed: "2026-12-21"
  skill-author: "MolLogic LLC (ChemIllusion)"
  website: "https://chemillusion.com/docs/mymol-chemistry-mcp.html"
  github: "https://github.com/scottmreed/chemillusion-chemistry-mcp"
---

# Biophysical Binding Analysis (SPR, BLI, ITC) via MyMol MCP

Use the hosted **MyMol Chemistry MCP** server to decode raw biophysical
instrument files in an isolated sandbox and fit vendor-validated binding models
with explicit identifiability and QC flags. Nothing is stored for instrument
analyses.

Hosted Streamable HTTP endpoint (no account or API key required):

```text
https://chemillusion.com/mcp/marketplace/mcp
```

Public plugin manifest, skills, and smoke test:
<https://github.com/scottmreed/chemillusion-chemistry-mcp>

## Select the Right Skill

Use this skill for:

- **SPR (Biacore T200 `.bme` or `.zip`):** 1:1 Binding with mass transport
  (global $k_a$, $k_d$, $R_{\max}$, $t_c$; local $RI$) or Steady State Affinity
  ($K_D$, $R_{\max}$, offset) with column-scaled Jacobian standard errors and
  comparison to stored Biacore Evaluation fits when present.
- **BLI (Sartorius/ForteBio Octet `.frd` folder `.zip` or single `.frd`):**
  applies `HTSettings.efrd` processing recipes when present (reference
  subtraction, Y-alignment, inter-step correction, Savitzky-Golay smoothing)
  and fits global or local 1:1 kinetics ($k_{\text{on}}$, $k_{\text{off}}$,
  $K_D$, $k_{\text{obs}}$).
- **ITC (Malvern MicroCal `.itc` or PEAQ-ITC `.apj`, optional buffer-control
  `.itc` in `.zip`):** baseline integration and one-site thermodynamic fitting
  ($N$, $K$, $K_D$, $\Delta H$, $\Delta G$, $-T\Delta S$, $c$-value).
- **Companion chemistry workflows on the same endpoint:** deterministic 1D
  $^1\text{H}$ NMR peak-table candidate ranking (`solve_nmr_structure`) and
  round-trip verified editable ChemDraw `.cdxml` export
  (`create_editable_chemistry_artifact`).

Prefer other skills when they fit better:

- Use `rdkit` or `datamol` for local Python cheminformatics pipelines and batch
  descriptor calculation.
- Use `nmrglue` for custom local Python processing of raw NMR arrays.
- Do not attach PDF reports, screenshots, or Excel exports to the SPR/BLI/ITC
  tools — they require native instrument files or a shipped sample identifier.

## Quick Verification with Shipped Sample Runs

Each instrument tool includes an open-licensed sample run so an agent can verify
connectivity and output schema without uploading a file:

| Modality | Tool | Shipped sample argument | Dataset license |
|---|---|---|---|
| SPR (Biacore T200) | `analyze_spr_kinetics` | `{"sample": "t200_usp5", "item": "UBT12570"}` | CC BY 4.0 (SGC, Zenodo 3543630) |
| BLI (Octet R8) | `analyze_bli_kinetics` | `{"sample": "octet_r8"}` | CC0 (LMU data.818) |
| ITC (PEAQ-ITC) | `analyze_itc_titration` | `{"sample": "peaq_apj"}` | CC BY 4.0 (Zenodo 21529576) |

Direct JSON-RPC call (for hosts without native MCP transport):

```bash
curl --silent --show-error --fail-with-body --max-time 60 \
  -X POST https://chemillusion.com/mcp/marketplace/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"analyze_spr_kinetics","arguments":{"sample":"t200_usp5","item":"UBT12570"}}}'
```

## Interpreting QC Flags and Scientific Boundaries

Always separate **observations** (decoded sensorgrams, report points,
integrated heats) from **model interpretations** (fitted parameters) and surface
every QC flag returned in `structuredContent`:

1. **SPR (`analyze_spr_kinetics`):**
   - If a fit is flagged non-identifiable (for example, $K_D$ well above the
     highest concentration tested or standard error $\ge K_D$), report
     "$K_D \gg [\text{top concentration}]$" rather than quoting an
     unconstrained point estimate.
   - Flag mass-transport-limited kinetics ($t_c$ dominating $k_a$) when reported.
2. **BLI (`analyze_bli_kinetics`):**
   - Check `systematic_misfit` (triggered when 1:1 residuals exceed 3% of the
     maximum response). Do not report a 1:1 $K_D$ as definitive when the
     sensorgrams show biphasic or heterogeneous binding.
   - Single `.frd` files have no reference sensor; require a zipped experiment
     folder for reference-subtracted kinetics.
3. **ITC (`analyze_itc_titration`):**
   - Inspect the Wiseman $c$-value ($c = N \cdot [M] / K_D$). When $c < 1$
     (weak binding) or $c > 1000$ (tight binding), $K_D$ or $N$ may not be
     uniquely determined; use `fix_n` only when stoichiometry is independently
     known, and state that constraint explicitly.
   - Subtract a buffer-into-buffer or titrant-into-buffer control run
     (`control_member` in a `.zip`) when heats of dilution are significant.
4. **Limits and Privacy:**
   - Anonymous usage allows **3 instrument runs per hour per tool** (HTTP 429
     with `Retry-After` when exceeded). Run sample calls sequentially rather
     than concurrently if the decoder reports busy.
   - Instrument files are decoded in an isolated no-network sandbox and nothing
     is stored. Full contract details are in
     [references/mcp-contract.md](references/mcp-contract.md).
