# Crossref and OpenAlex Retraction Metadata Fields

This reference documents the exact JSON fields inspected by `scripts/audit_dois.py`.

## Crossref REST API

Endpoint: `https://api.crossref.org/works/{url_encoded_doi}`

Polite pool header:
```text
User-Agent: doi-retraction-audit/1.0 (mailto:you@institution.edu)
```

Fields inspected inside `response["message"]`:
- **Title**: `title[0]`
- **Publication year**: First available `date-parts[0][0]` across `published-print`, `published-online`, `issued`, `created`.
- **First author surname**: `author[0]["family"]`
- **Retraction signals**:
  - Any object in `update-to` whose `type` contains `"retract"` (case-insensitive, e.g., `retraction`).
  - Any object in `updated-by` whose `type` contains `"retract"`.
  - Non-empty list under `relation["is-retracted-by"]`.

## OpenAlex Works API

Endpoint: `https://api.openalex.org/works/https://doi.org/{url_encoded_doi}`

Fields inspected at top level:
- **Title**: `title`
- **Publication year**: `publication_year`
- **First author surname**: Last whitespace token of `authorships[0]["author"]["display_name"]`
- **Retraction signal**: Boolean `is_retracted`

## Combining Both Registries

Crossref and OpenAlex occasionally ingest retraction notices on different schedules. Checking both and flagging `RETRACTED` if either registry reports a retraction reduces false negatives while providing fallback metadata when a publisher registers DOIs through DataCite rather than Crossref.
