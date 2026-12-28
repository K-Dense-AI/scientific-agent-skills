#!/usr/bin/env python3
"""Zero-dependency DOI, retraction, and BibTeX drift auditor using Crossref and OpenAlex."""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

DOI_RE = re.compile(r"\b(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)\b")
TRAILING_PUNCT = ".,;:)]}>\"'"
BIB_ENTRY_RE = re.compile(r"@\w+\s*\{([^,]+),([\s\S]*?)\n\}", re.MULTILINE)
BIB_FIELD_RE = re.compile(r"(\w+)\s*=\s*(?:\{([^{}]*)\}|\"([^\"]*)\"|(\d{4}))")


def _strip_container_prefix(line: str) -> str:
    """Strip leading Markdown blockquote markers and indentation before fence detection."""
    s = re.sub(r"^(?:[ \t]*>[ \t]?)+", "", line)
    return s.lstrip(" \t")


def strip_fenced_blocks(text: str) -> str:
    """Remove Markdown fenced code blocks (including inside containers) and ignored lines."""
    kept: list[str] = []
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        stripped = _strip_container_prefix(line)
        if not fence_char:
            if stripped.startswith("```") or stripped.startswith("~~~"):
                ch = stripped[0]
                run = len(stripped) - len(stripped.lstrip(ch))
                rest = stripped[run:]
                if ch == "~" or "`" not in rest:
                    fence_char = ch
                    fence_len = run
                    continue
            if "verify-citations: ignore" not in line:
                kept.append(line)
        else:
            if stripped.startswith(fence_char * fence_len):
                run = len(stripped) - len(stripped.lstrip(fence_char))
                if run >= fence_len and stripped[run:].strip() == "":
                    fence_char = ""
                    fence_len = 0
    return "\n".join(kept)


def author_surname_matches(claimed_surname: str, reg_author: str, source: str) -> bool:
    if not claimed_surname.strip() or not reg_author.strip():
        return True
    claimed_tokens = re.findall(r"[^\W_]+(?:-[^\W_]+)*", claimed_surname.lower())
    reg_tokens = re.findall(r"[^\W_]+(?:-[^\W_]+)*", reg_author.lower())
    if not claimed_tokens or not reg_tokens:
        return False
    if source == "openalex":
        return len(reg_tokens) >= len(claimed_tokens) and reg_tokens[-len(claimed_tokens):] == claimed_tokens
    return claimed_tokens == reg_tokens


def normalize_doi(raw: str) -> str:
    doi = raw.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "http://dx.doi.org/", "doi:"):
        if doi.lower().startswith(prefix):
            doi = doi[len(prefix):]
    return doi.rstrip(TRAILING_PUNCT)


def extract_dois(text: str) -> list[str]:
    cleaned = strip_fenced_blocks(text)
    seen: set[str] = set()
    out: list[str] = []
    for match in DOI_RE.finditer(cleaned):
        doi = normalize_doi(match.group(1))
        key = doi.lower()
        if key and key not in seen:
            seen.add(key)
            out.append(doi)
    return out


def parse_bibtex_claims(text: str) -> dict[str, dict[str, Any]]:
    """Map normalized lowercase DOI -> claimed {key, year, first_author} from BibTeX entries."""
    claims: dict[str, dict[str, Any]] = {}
    for entry_match in BIB_ENTRY_RE.finditer(text):
        cite_key = entry_match.group(1).strip()
        body = entry_match.group(2)
        fields: dict[str, str] = {}
        for fm in BIB_FIELD_RE.finditer(body):
            fname = fm.group(1).lower()
            val = fm.group(2) or fm.group(3) or fm.group(4) or ""
            fields[fname] = val.strip()
        raw_doi = fields.get("doi", "")
        if not raw_doi:
            continue
        doi_key = normalize_doi(raw_doi).lower()
        year_val: int | None = None
        ym = re.search(r"\b(1[89]\d{2}|20\d{2})\b", fields.get("year", ""))
        if ym:
            year_val = int(ym.group(1))
        first_author = ""
        author_raw = fields.get("author", "")
        if author_raw:
            first_part = re.split(r"\s+and\s+", author_raw, maxsplit=1)[0].strip()
            if "," in first_part:
                first_author = first_part.split(",", 1)[0].strip()
            else:
                tokens = first_part.split()
                first_author = tokens[-1] if tokens else ""
        claims[doi_key] = {
            "cite_key": cite_key,
            "year": year_val,
            "first_author": first_author,
        }
    return claims


def fetch_json(url: str, user_agent: str, timeout: int = 12) -> tuple[int, dict[str, Any] | None]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": user_agent, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except Exception:
        return 0, None


def is_crossref_retracted(msg: dict[str, Any]) -> bool:
    for rel_key in ("update-to", "updated-by"):
        for item in msg.get(rel_key) or []:
            if "retract" in str(item.get("type", "")).lower():
                return True
    rel = msg.get("relation") or {}
    if rel.get("is-retracted-by"):
        return True
    return False


def audit_doi(
    doi: str,
    claim: dict[str, Any] | None,
    user_agent: str,
    mock_map: dict[str, Any] | None = None,
) -> dict[str, Any]:
    key = doi.lower()
    if mock_map is not None:
        rec = mock_map.get(key) or mock_map.get(doi)
        if rec is None:
            cr_code, cr_data, oa_code, oa_data = 404, None, 404, None
        else:
            cr_code = int(rec.get("crossref_status", 200 if rec.get("crossref") else 404))
            cr_data = rec.get("crossref")
            oa_code = int(rec.get("openalex_status", 200 if rec.get("openalex") else 404))
            oa_data = rec.get("openalex")
    else:
        enc = urllib.parse.quote(doi, safe="")
        cr_code, cr_data = fetch_json(f"https://api.crossref.org/works/{enc}", user_agent)
        oa_code, oa_data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{enc}", user_agent)

    cr_ok = cr_code == 200 and isinstance(cr_data, dict)
    oa_ok = oa_code == 200 and isinstance(oa_data, dict)
    cr_err = cr_code not in (200, 404)
    oa_err = oa_code not in (200, 404)

    if cr_code == 404 and oa_code == 404:
        return {"doi": doi, "status": "NOT_FOUND", "issues": ["DOI not found in Crossref or OpenAlex"]}

    retracted = False
    title = ""
    reg_year: int | None = None
    reg_author = ""
    reg_author_source = ""

    if cr_ok and isinstance(cr_data, dict):
        msg = cr_data.get("message", cr_data)
        retracted = retracted or is_crossref_retracted(msg)
        titles = msg.get("title") or []
        title = titles[0] if isinstance(titles, list) and titles else str(titles or "")
        for dk in ("published-print", "published-online", "issued", "created"):
            parts = (msg.get(dk) or {}).get("date-parts") or []
            if parts and parts[0]:
                reg_year = int(parts[0][0])
                break
        authors = msg.get("author") or []
        if authors:
            reg_author = str(authors[0].get("family", "")).strip()
            if reg_author:
                reg_author_source = "crossref"

    if oa_ok and isinstance(oa_data, dict):
        retracted = retracted or bool(oa_data.get("is_retracted"))
        if not title:
            title = str(oa_data.get("title") or "")
        if reg_year is None and oa_data.get("publication_year"):
            reg_year = int(oa_data["publication_year"])
        if not reg_author:
            authorships = oa_data.get("authorships") or []
            if authorships:
                dname = str((authorships[0].get("author") or {}).get("display_name") or "").strip()
                if dname:
                    reg_author = dname
                    reg_author_source = "openalex"

    issues: list[str] = []
    if retracted:
        issues.append("Publication flagged as retracted in scholarly registry")

    if cr_err or oa_err or (not cr_ok and not oa_ok):
        issues.append(f"Registry lookup incomplete (cr={cr_code}, oa={oa_code})")

    if claim:
        cy = claim.get("year")
        if cy and reg_year and abs(cy - reg_year) > 1:
            issues.append(f"Year drift: BibTeX={cy}, registry={reg_year}")
        ca = (claim.get("first_author") or "").strip()
        if ca and reg_author and not author_surname_matches(ca, reg_author, reg_author_source or "crossref"):
            issues.append(f"First-author drift: BibTeX={claim.get('first_author')}, registry={reg_author}")

    if retracted:
        status = "RETRACTED"
    elif cr_err or oa_err or (not cr_ok and not oa_ok):
        status = "NETWORK_ERROR"
    elif issues:
        status = "METADATA_MISMATCH"
    else:
        status = "VERIFIED"

    return {
        "doi": doi,
        "status": status,
        "registry_year": reg_year,
        "registry_first_author": reg_author,
        "title": title,
        "issues": issues,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit DOIs in Markdown, LaTeX, and BibTeX files against Crossref and OpenAlex."
    )
    parser.add_argument("files", nargs="+", help="Input manuscript or bibliography files to scan.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON output.")
    parser.add_argument("--mock-file", type=Path, default=None, help="JSON file mapping DOIs to mock registry payloads.")
    parser.add_argument("--strict-drift", action="store_true", help="Exit 1 on METADATA_MISMATCH findings.")
    parser.add_argument(
        "--mailto",
        default="research@example.org",
        help="Contact email placed in the Crossref/OpenAlex polite-pool User-Agent header.",
    )
    args = parser.parse_args(argv)

    mock_map = None
    if args.mock_file is not None:
        mock_map = json.loads(args.mock_file.read_text(encoding="utf-8"))

    all_dois: list[str] = []
    seen: set[str] = set()
    claims: dict[str, dict[str, Any]] = {}

    for raw_path in args.files:
        p = Path(raw_path)
        if not p.is_file():
            print(f"Error: file not found: {raw_path}", file=sys.stderr)
            return 2
        content = p.read_text(encoding="utf-8")
        if p.suffix.lower() == ".bib":
            claims.update(parse_bibtex_claims(content))
        for doi in extract_dois(content):
            k = doi.lower()
            if k not in seen:
                seen.add(k)
                all_dois.append(doi)

    ua = f"doi-retraction-audit/1.0 (mailto:{args.mailto})"
    results = [audit_doi(d, claims.get(d.lower()), ua, mock_map=mock_map) for d in all_dois]

    if args.as_json:
        print(json.dumps({"total": len(results), "results": results}, indent=2))
    else:
        for r in results:
            issue_str = f" ({'; '.join(r['issues'])})" if r["issues"] else ""
            print(f"[{r['status']}] {r['doi']}{issue_str}")

    if any(r["status"] == "NETWORK_ERROR" for r in results):
        return 2
    if any(r["status"] in ("NOT_FOUND", "RETRACTED") for r in results):
        return 1
    if args.strict_drift and any(r["status"] == "METADATA_MISMATCH" for r in results):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
