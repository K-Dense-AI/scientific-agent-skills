#!/usr/bin/env python3
"""Convert BibTeX entries to CSL-JSON for Pandoc, Quarto, Zotero, and citeproc.

This is a local, offline metadata mapping built on the skill's brace-aware
``_common.parse_bibtex`` parser. It is deliberately a converter, not a TeX
engine or a full BibTeX/BibLaTeX implementation:

  * entry types map to standard CSL types (unknown types fall back to
    ``document``);
  * ``author``, ``editor``, and ``translator`` names are parsed into CSL name
    objects (``family``/``given``/``suffix`` or ``literal`` for a fully
    brace-protected corporate name); ``von`` particles stay in ``family``;
    the BibTeX ``others`` marker is omitted because CSL has no et-al token;
  * common LaTeX accent commands and escaped punctuation are converted, case
    protection braces are removed, ``--``/``---`` become en/em dashes, and
    ``~`` becomes a space in prose fields;
  * ``year``/``month``/``day`` become ``issued.date-parts``;
  * ``doi`` prefixes, ``\\url{...}`` wrappers, and BibTeX page ranges are
    normalised.

Numeric/monospace fields such as ``url`` and ``doi`` are only unwrapped, never
dash- or tilde-converted. Duplicate citation keys are an error in JSON output
because CSL item ``id`` values are expected to be unique. The converter does
not access the network or validate bibliographic facts; verify metadata before
submission.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _common import format_pages, parse_bibtex  # noqa: E402

__all__ = [
    "TYPE_MAP",
    "clean_latex",
    "convert_entry",
    "convert_entries",
    "convert_file",
    "normalize_doi",
    "parse_names",
    "parse_issued",
]

TYPE_MAP = {
    "article": "article-journal",
    "inproceedings": "paper-conference",
    "conference": "paper-conference",
    "incollection": "chapter",
    "inbook": "chapter",
    "book": "book",
    "booklet": "pamphlet",
    "phdthesis": "thesis",
    "mastersthesis": "thesis",
    "thesis": "thesis",
    "techreport": "report",
    "report": "report",
    "unpublished": "manuscript",
    "online": "webpage",
    "electronic": "webpage",
    "webpage": "webpage",
    "www": "webpage",
    "misc": "document",
    "proceedings": "book",
    "manual": "book",
}

_ACCENTS = {
    "'": "\u0301",
    "`": "\u0300",
    "^": "\u0302",
    '"': "\u0308",
    "~": "\u0303",
    "=": "\u0304",
    ".": "\u0307",
    "c": "\u0327",
    "v": "\u030c",
    "u": "\u0306",
    "H": "\u030b",
    "k": "\u0328",
    "r": "\u030a",
    "b": "\u0331",
    "d": "\u0323",
}
_ACCENT_RE = re.compile(
    r"""\\(["'`^~=.]|[cvuHkrdb])\s*(?:\{\s*([A-Za-z])\s*\}|([A-Za-z]))"""
)
_SPECIAL_LATEX = {
    r"\ss": "\u00df",
    r"\aa": "\u00e5",
    r"\AA": "\u00c5",
    r"\ae": "\u00e6",
    r"\AE": "\u00c6",
    r"\oe": "\u0153",
    r"\OE": "\u0152",
    r"\o": "\u00f8",
    r"\O": "\u00d8",
    r"\l": "\u0142",
    r"\L": "\u0141",
    r"\textendash": "\u2013",
    r"\textemdash": "\u2014",
    r"\textasciitilde": "~",
    r"\textasciicircum": "^",
    r"\textbackslash": "\\",
}
_SPECIAL_LATEX_RE = re.compile(
    r"\\(" + "|".join(
        re.escape(key[1:]) for key in sorted(_SPECIAL_LATEX, key=len, reverse=True)
    ) + r")(?![A-Za-z])\s*"
)
_MONTHS = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}
_DOI_PREFIX_RE = re.compile(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", re.IGNORECASE)
_URL_WRAPPER_RE = re.compile(r"^\\url\s*\{(.*)\}$", re.DOTALL)


def _wrapped_in_braces(text: str) -> bool:
    if len(text) < 2 or text[0] != "{" or text[-1] != "}":
        return False
    depth = 0
    for index, char in enumerate(text):
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return index == len(text) - 1
    return False


def _unwrap_protected(text: str) -> str:
    text = text.strip()
    while _wrapped_in_braces(text):
        text = text[1:-1].strip()
    return text


def clean_latex(text: str) -> str:
    """Convert common LaTeX prose markup to plain Unicode text."""
    if not isinstance(text, str):
        raise ValueError("text to clean must be a string")
    text = text.replace("\\\\", " ")
    text = text.replace(r"\{", "\x01").replace(r"\}", "\x02")

    def replace_accent(match: re.Match[str]) -> str:
        base = match.group(2) or match.group(3)
        return unicodedata.normalize("NFC", base + _ACCENTS[match.group(1)])

    text = _ACCENT_RE.sub(replace_accent, text)
    # A bare ~ is a LaTeX tie (non-breaking space); do this before the special
    # command replacement, which may itself insert a literal tilde.
    text = text.replace("~", " ")
    special = {key[1:]: value for key, value in _SPECIAL_LATEX.items()}
    text = _SPECIAL_LATEX_RE.sub(lambda match: special[match.group(1)], text)
    text = re.sub(r"\\([&%$#_])", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = text.replace("\x01", "{").replace("\x02", "}")
    text = text.replace("---", "\u2014").replace("--", "\u2013")
    return " ".join(text.split())


def _clean_field(fields: Mapping[str, str], name: str) -> str | None:
    value = fields.get(name)
    if value is None:
        return None
    cleaned = clean_latex(str(value))
    return cleaned or None


def _unwrap_url_or_doi(raw: str) -> str:
    value = _unwrap_protected(raw.strip())
    match = _URL_WRAPPER_RE.match(value)
    if match:
        value = _unwrap_protected(match.group(1))
    return value.strip()


def normalize_doi(raw: str | None) -> str | None:
    """Strip common DOI resolvers/prefixes and surrounding protection braces."""
    if raw is None:
        return None
    value = _unwrap_url_or_doi(str(raw))
    value = _DOI_PREFIX_RE.sub("", value).strip()
    return value or None


def _normalize_url(raw: str | None) -> str | None:
    if raw is None:
        return None
    value = _unwrap_url_or_doi(str(raw))
    return value or None


def _split_top_level(text: str, separator: str) -> list[str]:
    parts: list[str] = []
    start = 0
    depth = 0
    index = 0
    length = len(text)
    while index < length:
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth = max(0, depth - 1)
        elif char == separator and depth == 0:
            parts.append(text[start:index])
            start = index + 1
        index += 1
    parts.append(text[start:])
    return parts


def _split_top_level_words(text: str) -> list[str]:
    words: list[str] = []
    buffer: list[str] = []
    depth = 0
    for char in text:
        if char == "{":
            depth += 1
            buffer.append(char)
        elif char == "}":
            depth = max(0, depth - 1)
            buffer.append(char)
        elif char.isspace() and depth == 0:
            if buffer:
                words.append("".join(buffer))
                buffer = []
        else:
            buffer.append(char)
    if buffer:
        words.append("".join(buffer))
    return words


def _split_bibtex_names(raw: str) -> list[str]:
    parts: list[str] = []
    start = 0
    depth = 0
    index = 0
    length = len(raw)
    and_re = re.compile(r"\s+and\s+", re.IGNORECASE)
    while index < length:
        char = raw[index]
        if char == "{":
            depth += 1
            index += 1
            continue
        if char == "}":
            depth = max(0, depth - 1)
            index += 1
            continue
        if depth == 0 and char.isspace():
            match = and_re.match(raw, index)
            if match:
                parts.append(raw[start:index])
                index = match.end()
                start = index
                continue
        index += 1
    parts.append(raw[start:])
    return [part.strip() for part in parts if part.strip()]


def _name_object(raw: str) -> dict[str, str] | None:
    token = raw.strip()
    if not token or token.lower() == "others":
        return None
    if _wrapped_in_braces(token):
        inner = clean_latex(token[1:-1])
        return {"literal": inner} if inner else None

    comma_parts = _split_top_level(token, ",")
    if len(comma_parts) >= 2:
        family = clean_latex(comma_parts[0])
        if len(comma_parts) == 2:
            given = clean_latex(comma_parts[1])
            suffix = ""
        else:
            suffix = clean_latex(comma_parts[1])
            given = clean_latex(", ".join(comma_parts[2:]))
        name: dict[str, str] = {}
        if family:
            name["family"] = family
        if given:
            name["given"] = given
        if suffix:
            name["suffix"] = suffix
        return name or None

    words = _split_top_level_words(token)
    if not words:
        return None
    if len(words) == 1:
        family = clean_latex(words[0])
        return {"family": family} if family else None
    von_start: int | None = None
    for index in range(1, len(words) - 1):
        if words[index][0].islower():
            von_start = index
            break
    if von_start is None:
        family_words = words[-1:]
        given_words = words[:-1]
    else:
        family_words = words[von_start:]
        given_words = words[:von_start]
    family = clean_latex(" ".join(family_words))
    given = clean_latex(" ".join(given_words))
    name = {}
    if family:
        name["family"] = family
    if given:
        name["given"] = given
    return name or None


def parse_names(raw: str) -> list[dict[str, str]]:
    """Parse a BibTeX name list into CSL name objects."""
    if not raw or not raw.strip():
        return []
    names: list[dict[str, str]] = []
    for token in _split_bibtex_names(raw):
        parsed = _name_object(token)
        if parsed:
            names.append(parsed)
    return names


def _parse_month(raw: str | None) -> int | None:
    if raw is None:
        return None
    value = _unwrap_protected(clean_latex(str(raw))).strip().lower().rstrip(".")
    if not value:
        return None
    if value.isdigit():
        number = int(value)
        return number if 1 <= number <= 12 else None
    return _MONTHS.get(value)


def parse_issued(
    year: str | None, month: str | None = None, day: str | None = None
) -> dict[str, list[list[int]]] | None:
    """Return a CSL ``issued`` date from BibTeX year/month/day fields."""
    if year is None:
        return None
    match = re.search(r"\d{4}", str(year))
    if not match:
        return None
    parts = [int(match.group(0))]
    parsed_month = _parse_month(month)
    if parsed_month is not None:
        parts.append(parsed_month)
        if day is not None:
            day_match = re.search(r"\d{1,2}", str(day))
            if day_match:
                parsed_day = int(day_match.group(0))
                if 1 <= parsed_day <= 31:
                    parts.append(parsed_day)
    return {"date-parts": [parts]}


def _first_field(fields: Mapping[str, str], *names: str) -> str | None:
    for name in names:
        value = fields.get(name)
        if value is not None and str(value).strip():
            return str(value)
    return None


def convert_entry(entry: Mapping[str, Any]) -> dict[str, Any]:
    """Convert one parsed BibTeX entry dict into a CSL-JSON item.

    Raises ``ValueError`` when the entry has no citation key.
    """
    key = str(entry.get("key", "")).strip()
    if not key:
        raise ValueError("BibTeX entry has an empty citation key")
    entry_type = str(entry.get("type", "")).strip().lower()
    fields = entry.get("fields") or {}
    if not isinstance(fields, Mapping):
        raise ValueError(f"entry {key!r} has invalid fields")
    fields = {str(name).lower(): str(value) for name, value in fields.items()}

    csl: dict[str, Any] = {
        "id": key,
        "type": TYPE_MAP.get(entry_type, "document"),
    }

    title = _clean_field(fields, "title")
    if title:
        csl["title"] = title

    for role in ("author", "editor", "translator"):
        raw_names = fields.get(role)
        if raw_names:
            names = parse_names(raw_names)
            if names:
                csl[role] = names

    if csl["type"] == "article-journal":
        container = _first_field(fields, "journal", "booktitle")
    elif csl["type"] in ("paper-conference", "chapter"):
        container = _first_field(fields, "booktitle", "journal")
    else:
        container = _first_field(fields, "journal", "booktitle")
    if container:
        cleaned = clean_latex(container)
        if cleaned:
            csl["container-title"] = cleaned

    series = _clean_field(fields, "series")
    if series:
        csl["collection-title"] = series

    publisher_raw = _first_field(fields, "publisher")
    if publisher_raw is None and entry_type in ("phdthesis", "mastersthesis", "thesis"):
        publisher_raw = _first_field(fields, "school")
    if publisher_raw is None and entry_type in ("techreport", "report"):
        publisher_raw = _first_field(fields, "institution")
    if publisher_raw is None:
        publisher_raw = _first_field(fields, "organization")
    if publisher_raw:
        publisher = clean_latex(publisher_raw)
        if publisher:
            csl["publisher"] = publisher

    address = _clean_field(fields, "address")
    if address:
        csl["publisher-place"] = address

    volume = _clean_field(fields, "volume")
    if volume:
        csl["volume"] = volume

    number = _clean_field(fields, "number")
    if number:
        if csl["type"] == "article-journal":
            csl["issue"] = number
        elif csl["type"] in ("chapter", "book") and "series" in fields:
            csl["collection-number"] = number
        elif csl["type"] in ("chapter", "book", "report", "thesis"):
            csl["number"] = number
        else:
            csl["issue"] = number

    pages = fields.get("pages")
    if pages:
        page = format_pages(_unwrap_protected(str(pages))).replace("--", "-")
        page = page.strip()
        if page:
            csl["page"] = page

    edition = _clean_field(fields, "edition")
    if edition:
        csl["edition"] = edition

    if entry_type in ("phdthesis", "mastersthesis", "thesis", "techreport", "report"):
        genre = _clean_field(fields, "type")
        if genre:
            csl["genre"] = genre

    doi = normalize_doi(fields.get("doi"))
    if doi:
        csl["DOI"] = doi

    url_raw = _first_field(fields, "url")
    if url_raw is None:
        howpublished = _first_field(fields, "howpublished")
        if howpublished and re.match(r"https?://", _unwrap_protected(howpublished)):
            url_raw = howpublished
    url = _normalize_url(url_raw)
    if url:
        csl["URL"] = url

    for bib_field, csl_field in (
        ("isbn", "ISBN"),
        ("issn", "ISSN"),
        ("abstract", "abstract"),
        ("keywords", "keyword"),
        ("note", "note"),
        ("language", "language"),
    ):
        value = _clean_field(fields, bib_field)
        if value:
            csl[csl_field] = value

    note_present = "note" in csl
    howpublished_raw = _first_field(fields, "howpublished")
    if howpublished_raw and not note_present and "URL" not in csl:
        howpublished = clean_latex(howpublished_raw)
        if howpublished:
            csl["note"] = howpublished

    issued = parse_issued(
        fields.get("year"), fields.get("month"), fields.get("day")
    )
    if issued is not None:
        csl["issued"] = issued

    return csl


def convert_entries(entries: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Convert parsed BibTeX entries, rejecting duplicate citation keys."""
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for entry in entries:
        item = convert_entry(entry)
        if item["id"] in seen:
            raise ValueError(f"duplicate citation key: {item['id']}")
        seen.add(item["id"])
        items.append(item)
    return items


def convert_file(path: Path | str) -> list[dict[str, Any]]:
    """Read a UTF-8 BibTeX file and convert its entries to CSL-JSON."""
    text = Path(path).read_text(encoding="utf-8-sig")
    entries = parse_bibtex(text)
    if not entries:
        raise ValueError(f"no BibTeX entries found in {path}")
    return convert_entries(entries)


def _write_stdout(text: str) -> None:
    data = text.encode("utf-8")
    buffer = getattr(sys.stdout, "buffer", None)
    if buffer is not None:
        sys.stdout.flush()
        buffer.write(data)
        buffer.flush()
    else:
        sys.stdout.write(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Convert a local BibTeX file to CSL-JSON (offline; no network access). "
            "Duplicate citation keys are rejected."
        )
    )
    parser.add_argument("bibtex_file", type=Path, help="BibTeX file to convert (UTF-8)")
    parser.add_argument("-o", "--output", type=Path, help="Write CSL-JSON here instead of stdout")
    parser.add_argument(
        "--indent",
        type=int,
        default=2,
        help="JSON indentation 1..16, or 0 for compact output (default: 2)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not 0 <= args.indent <= 16:
        parser.error("--indent must be between 0 and 16")
    try:
        items = convert_file(args.bibtex_file)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.indent == 0:
        text = json.dumps(items, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    else:
        text = json.dumps(items, indent=args.indent, ensure_ascii=False, allow_nan=False)
    text += "\n"
    if args.output is not None:
        try:
            args.output.write_text(text, encoding="utf-8", newline="\n")
        except OSError as exc:
            print(f"error: could not write {args.output}: {exc}", file=sys.stderr)
            return 1
    else:
        _write_stdout(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
