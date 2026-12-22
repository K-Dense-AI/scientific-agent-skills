# MyMol Chemistry MCP Contract Reference

- **Endpoint:** `https://chemillusion.com/mcp/marketplace/mcp`
- **Transport:** Streamable HTTP (`POST` with `Content-Type: application/json`
  and `Accept: application/json, text/event-stream`)
- **Authentication:** None required for the anonymous marketplace surface
- **Server version verified:** `1.5.0` (47 tools total; 6 core read-only
  instrument/NMR/CDXML tools highlighted below)
- **Crawlable docs:** <https://chemillusion.com/docs/mymol-chemistry-mcp.html>
- **Privacy policy:** <https://chemillusion.com/privacy>

## Core Read-Only Tools

| Tool | Primary Input | Shipped Sample | Output Schema / Key Fields |
|---|---|---|---|
| `analyze_spr_kinetics` | Biacore T200 `.bme` or `.zip` (`file`), optional `mode` (`auto`/`kinetics`/`steady_state`), `item`, `exclude_edge_s`, `include_curves` | `sample="t200_usp5"` (optional `item="UBT12570"`) | `chemillusion.instrument_result/1` in `structuredContent` + inline PNG (`ImageContent`) |
| `analyze_bli_kinetics` | Octet `.frd` folder `.zip` or single `.frd` (`file`), optional `reference_sensor`, `fit` (`global`/`local`/`local_partial`), `include_curves` | `sample="octet_r8"` | `chemillusion.instrument_result/1` in `structuredContent` + inline PNG |
| `analyze_itc_titration` | MicroCal `.itc` / PEAQ-ITC `.apj` / `.zip` (`file`), optional `fix_n`, `exclude_injections`, `control_member`, `include_curves` | `sample="peaq_apj"` | `chemillusion.instrument_result/1` in `structuredContent` + inline PNG |
| `solve_nmr_structure` | `peaks` (list of `{center_ppm, integration?, multiplicity?, j_hz?}`), `candidates` (up to 20 SMILES), optional `formula`, `solvent`, `dept_classes` | — | Ranked candidate scores, proton-inventory/multiplicity fit, unmatched signals, suggested follow-up experiments |
| `predict_nmr_spectrum` | `smiles`, `nucleus` (`"1H"` or `"13C"`), optional `solvent` | — | Atom-indexed symmetry-grouped environments and approximate Tier A chemical-shift regions |
| `create_editable_chemistry_artifact` | `smiles_list`, `molblocks`, or `reaction_smiles`; `output_format="cdxml"` | — | Round-trip verified ChemDraw `.cdxml` artifact and fidelity report |

## Error Handling

- **HTTP 429 (JSON-RPC `-32000`):** Anonymous per-tool rate limit reached (3
  runs/hour per instrument tool). Respect `Retry-After` / `error.data.retry_after`.
- **Decoder busy:** Run instrument tool calls sequentially rather than in
  parallel when invoking multiple large datasets.
- **Invalid/unsupported format:** Returns structured error without storing the
  uploaded bytes. Do not retry with PDF, PNG, or spreadsheet exports.
