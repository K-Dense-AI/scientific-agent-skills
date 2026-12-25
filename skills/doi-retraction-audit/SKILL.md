---
name: doi-retraction-audit
description: Audit academic manuscripts, Markdown notes, LaTeX drafts, and BibTeX bibliographies for fabricated DOIs, retracted publications, and author or year metadata drift against live Crossref and OpenAlex registries. Use when reviewing LLM-assisted drafts, verifying submission-ready bibliographies, or gating scientific repositories against broken and retracted citations without requiring API keys.
license: MIT
compatibility: Requires Python 3.9+ (standard library only, zero external packages). Live verification requires outbound HTTPS access to api.crossref.org and api.openalex.org; deterministic offline testing is supported via --mock-file.
allowed-tools: Read Write Edit Bash
metadata:
  version: "1.0"
  skill-author: Lewis Muguna
---

# DOI Retraction Audit

## Overview

`doi-retraction-audit` performs deterministic reference-integrity auditing on scientific manuscripts (`.md`, `.qmd`, `.tex`, `.bib`, `.rst`). Unlike general literature-search workflows such as **citation-management**, this skill focuses exclusively on pre-submission and CI integrity verification: confirming every DOI resolves in authoritative registries, flagging retracted studies across both Crossref and OpenAlex, and catching BibTeX author or publication-year drift.

## When to Use

Use this skill when:
- Reviewing a manuscript, literature review, or grant proposal drafted with LLM assistance before submission.
- Auditing an existing `.bib` file for silently retracted studies or broken DOIs.
- Verifying whether claimed BibTeX first-author surnames and publication years match the official DOI record.
- Running a zero-dependency, zero-API-key citation gate in local workflows or CI pipelines.

## Core Workflow

### Step 1: Run the Offline-Safe Audit Script

Execute `scripts/audit_dois.py` against one or more manuscript or bibliography files:

```bash
python3 scripts/audit_dois.py references.bib manuscript.md --json
```

For deterministic offline tests or air-gapped CI runs, pass `--mock-file`:

```bash
python3 scripts/audit_dois.py references.bib --mock-file fixtures/mock_registry.json --json
```

### Step 2: Interpret the Five-State Verdict

Every unique DOI receives one verdict:

| Verdict | Meaning | Exit Impact |
| --- | --- | --- |
| `VERIFIED` | Resolves in Crossref or OpenAlex, not retracted, no BibTeX drift | Pass (`0`) |
| `METADATA_MISMATCH` | DOI resolves, but claimed BibTeX year differs by > 1 year or first-author surname disagrees | Warning (`1` with `--strict-drift`, else `0`) |
| `RETRACTED` | Flagged via Crossref retraction metadata or OpenAlex `is_retracted: true` | Fail (`1`) |
| `NOT_FOUND` | Returned HTTP 404 in both Crossref and OpenAlex | Fail (`1`) |
| `NETWORK_ERROR` | Transient timeout or HTTP 429/5xx in both registries | Error (`2`) |

### Step 3: Remediate Findings

1. **`NOT_FOUND`**: Never invent or guess a replacement DOI. Search Crossref or OpenAlex by exact paper title via **citation-management**, confirm title/author/year match, or remove the unsupported claim.
2. **`RETRACTED`**: Inspect the retraction notice linked in Crossref (`update-to` / `updated-by` / `relation.is-retracted-by`). Remove the study or explicitly mark it as retracted if discussing the retraction itself.
3. **`METADATA_MISMATCH`**: Check whether the BibTeX entry conflated two papers or copied a wrong DOI. Note that a 1-year difference is tolerated by default to handle December online-first vs January print dates.

## Implementation Notes

- Fenced Markdown code blocks (` ``` ... ``` `) are stripped before DOI extraction so illustrative examples do not trigger false alarms.
- Lines containing `verify-citations: ignore` are skipped during scanning.
- See [references/registry-retraction-fields.md](references/registry-retraction-fields.md) for the exact Crossref and OpenAlex JSON fields checked for retraction notices and polite-pool `User-Agent` etiquette.

## Anti-Patterns

- Relying on HTTP 200 from `https://doi.org/{doi}` alone without inspecting retraction flags or metadata fields.
- Treating network timeouts or HTTP 429 responses as `VERIFIED`.
- Allowing an agent to fabricate a plausible-looking replacement DOI when an entry returns `NOT_FOUND`.
