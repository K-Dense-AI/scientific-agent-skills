---
name: health-vietnam-clinical-mcp
description: "Query 41 deterministic clinical and nutrition calculators (WHO Asia-Pacific BMI, CKD-EPI 2021 eGFR, ADAG HbA1c, FIB-4, AHA PREVENT 2024), ICD-10/WHO ATC medical hubs, a 2-level medical knowledge graph, and 15-language clinical guides through the zero-auth Health Vietnam Streamable HTTP MCP server. Use when an agent needs verified medical formula evaluation, ICD-10/ATC hub resolution, or bilingual/multilingual reference citations without patient-identifying PHI."
license: CC-BY-4.0
compatibility: Requires outbound HTTPS access to https://healthvietnam.com/mcp (stateless Streamable HTTP MCP, no credentials) and an MCP-capable host or curl/HTTP client using a standard client User-Agent.
metadata:
  version: "1.0"
  last-reviewed: "2026-12-17"
  skill-author: "Health Vietnam"
  website: "https://healthvietnam.com"
  github: "https://github.com/healthvietnam/healthvietnam.com"
---

# Health Vietnam Clinical MCP

Use the zero-auth Health Vietnam Streamable HTTP MCP server to run validated
clinical formulas, inspect clinical calculation methodologies, search evidence-based
medical reference articles across active languages, and traverse a 2-level
read-only medical knowledge graph linking ICD-10 condition hubs, WHO ATC drug
hubs, vaccines, and calculators.

Hosted endpoint:

```text
https://healthvietnam.com/mcp
```

No account or API key is required. Public documentation, 5 upstream agent skills,
and OpenAPI/CSV metadata exports are published under CC-BY-4.0 at
<https://github.com/healthvietnam/healthvietnam.com>.

## Minimal connection example

```bash
curl --silent --show-error --fail-with-body --max-time 30 \
  -A 'HealthVietnam-MCP-Client/1.0' \
  -X POST https://healthvietnam.com/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```

When using raw `curl` or Node/Python HTTP libraries, pass a descriptive `User-Agent`
header (such as `HealthVietnam-MCP-Client/1.0`) rather than bare default crawler
headers. Check both transport status and JSON-RPC `result.isError` before
consuming tool output; see [the public MCP contract](references/mcp-contract.md).

## Safety and input boundaries

1. **No PHI or personal identifiers:** Do not transmit patient names, medical
   record numbers, phone numbers, addresses, or identifiable clinical documents.
   Submit only structured numeric labs/vitals, non-identifying category inputs, or
   public medical terminology queries.
2. **Non-diagnostic reference scope:** Calculator outputs, screening thresholds,
   and article summaries support clinical education and reference review only; they
   are not medical diagnoses, prescriptions, or autonomous triage decisions.
3. **Never approximate formulas:** Always call `recommend_clinical_tools` or
   `get_clinical_methodology` followed by `calculate_health_metric` instead of
   computing eGFR, HbA1c, BMI, or risk scores mentally.
4. **Cite canonical URLs:** Cite the canonical HTML URL returned by the MCP
   response (`canonicalUrl`) rather than `.md` URLs or unverified memory.

## Verified live tool catalog

Verify live availability with `tools/list`. The server exposes 9 read-only tools:

- `recommend_clinical_tools` — Match natural-language questions or extracted lab
  keys (for example `["creatinine", "ast", "alt", "platelets", "hba1c"]`) to exact
  calculator slugs and input schemas.
- `get_clinical_methodology` — Retrieve formulas, clinical thresholds, Asia-Pacific
  adaptations, references, and input schemas for one calculator or omit `tool` to
  list all 41 tools.
- `calculate_health_metric` — Evaluate deterministic formulas for all 41 clinical
  and nutrition calculators and screeners.
- `search_medical_guides` — Hybrid FTS5 + synonym + semantic search across 8
  active languages (`vi`, `en`, `zh`, `lo`, `km`, `my`, `th`, `id`).
- `search_medical_hubs` — Look up standardized `disease:<slug>` (ICD-10),
  `drug:<slug>` (WHO ATC), and `vaccine:<slug>` hubs.
- `get_medical_knowledge_graph` — Retrieve a 2-level read-only knowledge graph
  around an article, specialty topic, standardized hub, or calculator slug.
- `list_health_topics` — List medical specialties, subcategories, and article counts.
- `calculate_vn_salary_benefits` — Stateless Vietnam 2026 healthcare payroll, PIT,
  and social-insurance benefit formulas (10 slugs).
- `search_healthcare_jobs` — Search Vietnam healthcare openings and employers.

## Clinical calculation workflow

1. Call `recommend_clinical_tools` or `get_clinical_methodology` with the target
   calculator slug to confirm exact required keys in `inputs`.
2. Call `calculate_health_metric` with `tool` (slug), `inputs` (object), and
   optional `lang` (default `"vi"`, supports `"en"`, `"zh"`, `"lo"`, `"km"`, `"my"`,
   `"th"`, `"id"`).
3. Inspect `result.isError`. On validation errors (e.g., missing required keys or
   `unsupported_tool`), adjust inputs according to the returned error schema rather
   than guessing thresholds.
4. For clinical context or medication codes alongside a calculation, chain
   `search_medical_hubs` (`kind: "disease" | "drug" | "vaccine"`) or
   `get_medical_knowledge_graph`.
