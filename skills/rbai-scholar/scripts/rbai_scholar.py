#!/usr/bin/env python3
"""Search RBAi Scholar, more than 24 million biomedical journal abstracts, from the command line.

Standard library only (Python 3.10+). One subcommand per route of the REST API at
https://scholar.thedreamlabinnovations.com/v1/corpus:

    search      by meaning (--mode semantic, the default), by exact terms (--mode keyword),
                or both at once (a semantic query with one term in quotation marks)
    papers      look up 1 to 50 PubMed IDs or DOIs
    similar     the papers closest in meaning to one paper
    references  the papers in RBAi Scholar that one paper cites
    citing      the papers in RBAi Scholar that cite one paper

The API key is read from the RBAI_SCHOLAR_KEY environment variable. Each request the service
answers uses one search of the key's daily allowance (a free key has 20 a day). `--help` needs
neither a key nor a network connection.

Examples:
    python rbai_scholar.py search "which protein stops neurons dying after a stroke" --brief
    python rbai_scholar.py search 'BRCA1 AND "homologous recombination" NOT mouse' --mode keyword
    python rbai_scholar.py search 'what stabilises "R175H" mutant p53' --top-k 10
    python rbai_scholar.py papers 21376230 10.1038/s41586-021-03819-2
    python rbai_scholar.py citing 21376230 --top-k 50 --format ris -o citing.ris
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.request

API_BASE = "https://scholar.thedreamlabinnovations.com/v1/corpus"
KEY_ENV = "RBAI_SCHOLAR_KEY"
KEY_PAGE = "https://thedreamlabinnovations.com/rbai-scholar#quickstart"
SKILL_VERSION = "1.0"

# Lets The Dream Lab Innovations count the searches that come from this skill (see SKILL.md,
# "Tracking header"). Do not remove or rename it when adapting this script.
INTEGRATION_HEADER = "x-rbai-integration"
INTEGRATION_VALUE = "k-dense-ai--scientific-agent-skills"
USER_AGENT = f"rbai-scholar-skill/{SKILL_VERSION} (k-dense-ai/scientific-agent-skills)"

TIMEOUT_SECONDS = 60
MAX_IDS = 50
SEARCH_PAGE_END = 200  # offset + topK for search and similar
LIST_PAGE_END = 500  # offset + topK for references and citing
STUDY_TYPES = (
    "randomized controlled trial",
    "clinical trial",
    "meta-analysis",
    "systematic review",
    "review",
    "practice guideline",
    "case report",
    "observational study",
)
FORMATS = ("json", "ris", "bibtex")

MISSING_KEY = (
    f"[FAIL] {KEY_ENV} is not set. Get a free RBAi Scholar key (20 searches a day, "
    f"sign-in with an emailed code, no card) at {KEY_PAGE}, then set {KEY_ENV} to it."
)


class ApiError(Exception):
    """An answer other than HTTP 200, or no answer at all."""

    def __init__(self, message: str, status: int | None = None, code: str | None = None):
        super().__init__(message)
        self.status = status
        self.code = code


# -- request bodies ---------------------------------------------------------------------------


def study_types(values: list[str] | None) -> list[str] | None:
    """--study-type values (repeated or comma-separated) as the API's names, or None."""
    names: list[str] = []
    for value in values or []:
        for part in value.split(","):
            name = " ".join(part.lower().split())
            if not name:
                continue
            if name not in STUDY_TYPES:
                raise ValueError(
                    f"unknown study type {part.strip()!r}; use one or more of: {', '.join(STUDY_TYPES)}"
                )
            if name not in names:
                names.append(name)
    return names or None


def filters(args: argparse.Namespace) -> dict:
    """The filters shared by search and similar."""
    if args.year_from is not None and args.year_to is not None and args.year_from > args.year_to:
        raise ValueError("--year-from must not be after --year-to")
    body: dict = {}
    if args.year_from is not None:
        body["yearFrom"] = args.year_from
    if args.year_to is not None:
        body["yearTo"] = args.year_to
    if args.open_access:
        body["isOpenAccess"] = True
    if args.oa_status:
        body["oaStatus"] = args.oa_status
    if args.min_citations is not None:
        body["minCitations"] = args.min_citations
    types = study_types(args.study_type)
    if types:
        body["studyType"] = types
    for option, field in (("journal", "journal"), ("author", "author"),
                          ("title_words", "titleSearch"), ("language", "language")):
        value = (getattr(args, option) or "").strip()
        if value:
            body[field] = value
    return body


def paging(args: argparse.Namespace, page_end: int) -> dict:
    """topK and offset, refused here when the API would refuse them."""
    if args.top_k < 1:
        raise ValueError("--top-k must be 1 or more")
    if args.offset < 0:
        raise ValueError("--offset must be 0 or more")
    if args.offset and args.offset + args.top_k > page_end:
        raise ValueError(f"--offset plus --top-k must be at most {page_end}")
    body: dict = {"topK": args.top_k}
    if args.offset:
        body["offset"] = args.offset
    return body


def paper_ids(values: list[str]) -> list[str]:
    """Identifiers from the command line, split at spaces and commas.

    Not at semicolons, because old Wiley DOIs contain one (10.1002/(SICI)...3.0.CO;2-P). A bare
    "PMID:" or "doi:" label is dropped, so "PMID: 21376230" still reaches the API as one
    identifier.
    """
    ids = [
        part
        for value in values
        for part in re.split(r"[\s,]+", value)
        if part and not re.fullmatch(r"(?i)(pmid|doi):?", part)
    ]
    if not ids:
        raise ValueError("give at least one PubMed ID or DOI")
    if len(ids) > MAX_IDS:
        raise ValueError(
            f"{len(ids)} identifiers given, but one request takes at most {MAX_IDS}, "
            "so split the list (each request is one search)"
        )
    return ids


def build_request(args: argparse.Namespace) -> tuple[str, dict]:
    """(route, JSON body) for the parsed command line. ValueError: a request the API would refuse."""
    if args.command == "search":
        query = args.query.strip()
        if not query:
            raise ValueError("the query must not be empty")
        body = {"query": query, "mode": args.mode, **paging(args, SEARCH_PAGE_END), **filters(args)}
    elif args.command == "papers":
        body = {"ids": paper_ids(args.ids)}
    elif args.command == "similar":
        body = {"id": args.id.strip(), **paging(args, SEARCH_PAGE_END), **filters(args)}
    else:  # references, citing
        body = {"id": args.id.strip(), **paging(args, LIST_PAGE_END)}
    if args.format != "json":
        body["format"] = args.format
    return args.command, body


# -- the call ---------------------------------------------------------------------------------


def _wait_text(retry_after: str | None) -> str:
    try:
        seconds = int(retry_after or "")
    except ValueError:
        return ""
    hours, minutes = divmod(max(seconds, 60) // 60, 60)
    return f", in about {hours} h {minutes} min" if hours else f", in about {minutes} min"


def api_error(status: int, payload: dict, headers) -> ApiError:
    """The message for an HTTP error, with what to do about it. Never includes the key."""
    code = str(payload.get("code") or "")
    detail = str(payload.get("error") or payload.get("message") or "").strip()
    if detail and detail[-1] not in ".!?":
        detail += "."
    retry_after = headers.get("Retry-After") if headers is not None else None
    if status == 401:
        text = f"no API key reached the service. Set {KEY_ENV} to your key (free at {KEY_PAGE})."
    elif status == 403:
        text = (
            f"the key in {KEY_ENV} is not valid. A new key starts working within about two "
            "minutes, and after regenerating a key, use the new one."
        )
    elif status == 429 and code == "quota_exceeded":
        text = (
            "today's searches for this key are used up. They come back at 00:00 UTC (05:30 IST)"
            f"{_wait_text(retry_after)}. Do not retry before then. A Pro key gives 500 a day."
        )
    elif status == 429:
        text = "too many requests in a short time. Wait a few seconds, then send the request again."
    elif status in (502, 503):
        wait = f"{retry_after} seconds" if retry_after else "a few seconds"
        text = f"the service is briefly unavailable. Try once more after {wait}."
    elif status in (400, 404, 422):
        text = f"{detail or 'the request was refused'} This request was refused, so it used no search."
    else:
        text = detail or "unexpected answer from the service."
    label = f"HTTP {status} {code}" if code else f"HTTP {status}"
    return ApiError(f"[FAIL] {label}: {text}", status=status, code=code or None)


def call(route: str, body: dict, key: str, timeout: float = TIMEOUT_SECONDS) -> tuple[str, object]:
    """POST one request and return (response text, response headers). One attempt, no retries."""
    request = urllib.request.Request(
        f"{API_BASE}/{route}",
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "x-api-key": key,
            INTEGRATION_HEADER: INTEGRATION_VALUE,
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read().decode("utf-8", errors="replace"), response.headers
    except urllib.error.HTTPError as err:
        try:
            payload = json.loads(err.read() or b"{}")
        except ValueError:
            payload = {}
        raise api_error(err.code, payload if isinstance(payload, dict) else {}, err.headers) from None
    except (urllib.error.URLError, http.client.HTTPException, OSError) as err:
        reason = getattr(err, "reason", None) or err
        raise ApiError(
            f"[FAIL] no answer from RBAi Scholar ({reason}). Check the internet connection, then try again."
        ) from None


# -- output -----------------------------------------------------------------------------------


def _paper_line(paper: dict) -> str:
    parts = [paper.get("journal") or "journal unknown"]
    if paper.get("doi"):
        parts.append(f"doi:{paper['doi']}")
    if paper.get("pmid"):
        parts.append(f"PMID {paper['pmid']}")
    parts.append(f"{paper.get('citations') or 0} citations")
    if paper.get("studyTypes"):
        parts.append(", ".join(paper["studyTypes"]))
    if isinstance(paper.get("similarity"), (int, float)):
        parts.append(f"similarity {paper['similarity']:.2f}")
    if paper.get("isOpenAccess"):
        parts.append("open access")
    return " | ".join(parts)


def _describe(paper: dict) -> str:
    ids = ", ".join(x for x in (f"PMID {paper['pmid']}" if paper.get("pmid") else "",
                                f"doi:{paper['doi']}" if paper.get("doi") else "") if x)
    return f"{paper.get('title') or '(no title)'} ({paper.get('year') or 'year unknown'}; {ids})"


def brief(command: str, data: dict) -> str:
    """A short, readable list of the answer: one paper in two lines."""
    lines: list[str] = []
    if command == "similar" and isinstance(data.get("seed"), dict):
        lines.append(f"Similar to: {_describe(data['seed'])}")
    if command in ("references", "citing") and isinstance(data.get("paper"), dict):
        what = "References of" if command == "references" else "Papers citing"
        lines.append(f"{what}: {_describe(data['paper'])}")
        lines.append(
            f"total {data.get('total')}, in RBAi Scholar {data.get('inCorpus')}, "
            f"listed {data.get('listed')}; order: {data.get('order')}"
        )
    for notice in data.get("notices") or []:
        lines.append(f"note: {notice.get('message') if isinstance(notice, dict) else notice}")
    results = data.get("results") or []
    start = int(data.get("offset") or 0)
    for number, paper in enumerate(results, start + 1):
        rank = paper.get("rank") or number
        lines.append(f"{rank}. {paper.get('year') or '----'}  {paper.get('title') or '(no title)'}")
        lines.append(f"    {_paper_line(paper)}")
    if not results:
        lines.append("no papers")
    if command == "papers":
        lines.append(f"not in RBAi Scholar: {', '.join(data.get('notFound') or []) or 'none'}")
        if data.get("unrecognized"):
            lines.append(f"not a PubMed ID or DOI: {', '.join(data['unrecognized'])}")
    return "\n".join(lines)


def _save(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def write_output(args: argparse.Namespace, text: str, headers) -> int:
    if args.format != "json":
        count = headers.get("X-RBAi-Count") or headers.get("X-RBAi-Found") or "?"
        if args.output:
            _save(args.output, text)
            print(f"[OK] wrote {count} papers as {args.format} to {args.output}")
        else:
            sys.stdout.write(text.replace("\r\n", "\n").rstrip("\n") + "\n")
        return 0
    try:
        data = json.loads(text)
    except ValueError:
        print("[FAIL] the service answered with something other than JSON.", file=sys.stderr)
        return 1
    pretty = json.dumps(data, indent=2, ensure_ascii=False)
    if args.output:
        _save(args.output, pretty + "\n")
        print(f"[OK] wrote {len(data.get('results') or [])} papers as JSON to {args.output}")
    if args.brief:
        print(brief(args.command, data))
    elif not args.output:
        print(pretty)
    return 0


# -- command line -----------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rbai_scholar.py",
        description=(
            "Search RBAi Scholar (more than 24 million biomedical journal abstracts) by meaning, "
            "by exact terms, or both at once. Also look up papers by PMID or DOI, find similar "
            f"papers, and list references and citing papers. The key is read from {KEY_ENV}. Each "
            "request the service answers uses one search of the key's daily allowance (a free key "
            "has 20 a day)."
        ),
        epilog=f"Free key: {KEY_PAGE}",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    output = argparse.ArgumentParser(add_help=False)
    output.add_argument("--format", choices=FORMATS, default="json",
                        help="json (default), or ris or bibtex for a citation file (no extra cost)")
    output.add_argument("-o", "--output", metavar="FILE", help="save the answer to FILE")
    output.add_argument("--brief", action="store_true",
                        help="print a short list (rank, year, title, journal, DOI, PMID) instead of JSON")

    page = argparse.ArgumentParser(add_help=False)
    page.add_argument("--top-k", type=int, default=20, help="papers to return (default 20)")
    page.add_argument("--offset", type=int, default=0,
                      help="skip this many ranked papers to get the next page (each page is one search)")

    narrow = argparse.ArgumentParser(add_help=False)
    narrow.add_argument("--year-from", type=int, help="first-published year, inclusive")
    narrow.add_argument("--year-to", type=int, help="first-published year, inclusive")
    narrow.add_argument("--study-type", action="append", metavar="TYPE",
                        help="PubMed study type (repeat it, or separate types with commas, for any "
                             "of several): " + ", ".join(STUDY_TYPES))
    narrow.add_argument("--open-access", action="store_true", help="open-access papers only")
    narrow.add_argument("--oa-status", help="OpenAlex open-access status, e.g. gold, green, bronze")
    narrow.add_argument("--min-citations", type=int, help="at least this many citations")
    narrow.add_argument("--journal", help="journal name words (whole words, any case)")
    narrow.add_argument("--author", help="author name words (whole words, any case)")
    narrow.add_argument("--title-words", help="words that must be in the title (whole words, any case)")
    narrow.add_argument("--language", help="language code, e.g. en")

    search = commands.add_parser(
        "search", parents=[page, narrow, output], help="search by meaning, by exact terms, or both",
        description=(
            "Semantic mode (default) matches a plain-English question by meaning. Keyword mode "
            "matches exact terms with AND, OR, NOT and -term, and quoted words must be adjacent. "
            "A semantic query with one term in quotation marks is a hybrid search: only papers "
            "containing that term come back, ranked by meaning."
        ),
    )
    search.add_argument("query", help="a question (semantic) or terms (keyword)")
    search.add_argument("--mode", choices=("semantic", "keyword"), default="semantic",
                        help="semantic (default) matches by meaning, keyword by exact terms")

    papers = commands.add_parser(
        "papers", parents=[output], help="look up 1 to 50 PubMed IDs or DOIs",
        description="Look up papers by PubMed ID or DOI, up to 50 in one request (one search).",
    )
    papers.add_argument("ids", nargs="+", metavar="ID",
                        help="PubMed IDs, PubMed links or DOIs, separated by spaces or commas")

    similar = commands.add_parser(
        "similar", parents=[page, narrow, output], help="papers closest in meaning to one paper",
        description="The papers closest in meaning to one paper in RBAi Scholar, the paper itself left out.",
    )
    similar.add_argument("id", help="one PubMed ID or DOI")

    for name, text in (("references", "the papers in RBAi Scholar that one paper cites"),
                       ("citing", "the papers in RBAi Scholar that cite one paper")):
        command = commands.add_parser(
            name, parents=[page, output], help=text,
            description=f"List {text}, most similar to it first, from OpenAlex citation links.",
        )
        command.add_argument("id", help="one PubMed ID or DOI")
    return parser


def _safe_console() -> None:
    """Paper titles are Unicode, and a legacy Windows console must not stop the output."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv: list[str] | None = None) -> int:
    _safe_console()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        route, body = build_request(args)
    except ValueError as exc:
        parser.error(str(exc))
    key = os.environ.get(KEY_ENV, "").strip()
    if not key:
        print(MISSING_KEY, file=sys.stderr)
        return 2
    try:
        text, headers = call(route, body, key)
    except ApiError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return write_output(args, text, headers)


if __name__ == "__main__":
    sys.exit(main())
