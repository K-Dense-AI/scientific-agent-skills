# Health Vietnam MCP Public Contract

Source repository: <https://github.com/healthvietnam/healthvietnam.com> (CC-BY-4.0
docs, skills, and metadata exports).

## Connection

- Endpoint: `https://healthvietnam.com/mcp`
- Protocol version negotiated on `initialize`: `2025-03-26`
- Transport: Stateless Streamable HTTP (JSON-RPC 2.0 POST)
- Authentication: None required
- Server info: `healthvn-medical-mcp` `v1.0.0` (9 read-only tools)

Call `tools/list` at runtime to verify live schemas. Send a descriptive
`User-Agent` (for example `HealthVietnam-MCP-Client/1.0`) for raw HTTP clients.

## Supported `lang` codes

- Full live MCP search and calculators: `vi`, `en`, `zh`, `lo`, `km`, `my`, `th`, `id`
- Additional global gateway locales in the GitHub directory: `ru`, `pt`, `fr`,
  `de`, `ja`, `ko`, `hi`

## Primary Clinical Tools

### `recommend_clinical_tools`

```json
{
  "query": "type 2 diabetes screening and kidney function",
  "lab_keys": ["creatinine", "hba1c"],
  "lang": "en",
  "limit": 5
}
```

### `get_clinical_methodology`

```json
{
  "tool": "egfr",
  "lang": "en"
}
```

Omit `tool` to retrieve the catalog of all 41 calculators.

### `calculate_health_metric`

Required parameters: `tool` (string enum) and `inputs` (object). Optional: `lang`.

Supported `tool` slugs (41):
`bmi`, `protein`, `waist-body-fat`, `macro`, `hba1c`, `lipid`, `blood-pressure`,
`homa-ir`, `egfr`, `fib4`, `sleep`, `exercise-calories`, `due-date`, `child-bmi`,
`diabetes-risk`, `depression-anxiety-bipolar`, `alcohol-suite`, `nicotine-quit`,
`bhyt-calculator`, `kidney-risk`, `colorectal-cancer-risk`, `ibs-screening`,
`hearing-check`, `menopause-map`, `child-milestones`, `calcium-bone`,
`allergy-navigator`, `seasonal-disease-advisor`, `diabetes-plate`, `celiac-risk`,
`palliative-care`, `psychosis-screening`, `substance-addiction`,
`teen-self-esteem`, `noise-exposure`, `cardio-prevent`, `symptom-checker`,
`lab-units`, `cbc`, `ovulation`, `doctor-visit-prep`.

Example (calling `get_clinical_methodology` first ensures exact parameter names):

```json
{
  "tool": "bmi",
  "lang": "en",
  "inputs": {
    "sex": "female",
    "age": 32,
    "heightCm": 165,
    "weightKg": 60,
    "activityFactor": 1.375
  }
}
```

Verified response excerpt: `"bmi": 22`, `"category": "normal"`, `"bmr": 1310`,
`"tdee": 1801`, `"healthyMinKg": 50.4`, `"healthyMaxKg": 62.3`.

### Knowledge & Hub Tools

- `search_medical_guides`: `{"query": "...", "lang": "en", "limit": 6}`
- `search_medical_hubs`: `{"query": "I10", "kind": "disease", "lang": "en", "limit": 10}`
- `get_medical_knowledge_graph`: `{"hub": "disease:sot-xuat-huyet-dengue", "lang": "en"}` (or `slug`, `topic`, `tool`)
- `list_health_topics`: `{"lang": "en"}`

### Vietnam Healthcare Workforce Tools

- `calculate_vn_salary_benefits`: 10 Vietnam 2026 payroll/PIT/BHXH slugs (`luong-gross-net`,
  `luong-phu-cap-y-te`, `so-sanh-offer-da-nguon`, `quyet-toan-thue-y-te`, `che-do-thai-san`,
  `che-do-om-dau`, `luong-tang-ca-thuong`, `tro-cap-that-nghiep`, `bhxh-mot-lan`, `luong-huu`)
- `search_healthcare_jobs`: `{"query": "...", "scope": "all", "lang": "en", "limit": 8}`
