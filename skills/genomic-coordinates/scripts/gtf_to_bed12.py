#!/usr/bin/env python3
"""Convert GTF or GFF3 transcript models to BED12.

BED12 is the standard exchange format for exon/intron and CDS models (UCSC
browsers, bedtools, deepTools, IGV), yet its block fields are error-prone to
write by hand: blocks must be in ascending genomic order on both strands,
``blockStarts`` are offsets relative to ``chromStart`` rather than absolute
coordinates, and the thick interval is a half-open genomic span even on the
minus strand. This converter derives every field from one validated transcript
model and refuses ambiguous or malformed annotations instead of guessing.

Rules implemented (see references/format-conventions.md):
  * GTF/GFF3 are 1-based inclusive; BED12 is 0-based half-open.
  * Exons must be non-overlapping and are emitted in ascending genomic order on
    both strands (BED12 does not reverse blocks for minus-strand transcripts).
  * ``chromStart`` is the first exon start minus 1; ``chromEnd`` is the last
    exon end; ``blockSizes`` are exon lengths; ``blockStarts`` are exon starts
    minus the first exon start (so the first offset is 0).
  * ``thickStart``/``thickEnd`` cover the CDS span (``min(CDS start) - 1`` to
    ``max(CDS end)``). A transcript with no CDS rows is written as non-coding
    with ``thickStart = chromStart`` and ``thickEnd = chromEnd``.
  * Every CDS row must be contained within one exon row; a CDS-only transcript
    without exons is rejected rather than silently fabricated.
  * Strand is preserved (``+``, ``-``, or ``.``); score and itemRgb are ``0``.
  * Every exon/CDS row must name a transcript (GTF ``transcript_id`` or GFF3
    ``Parent``); GFF3 ``Parent`` lists may name several transcripts. Rows
    without a transcript identifier are counted and skipped with a warning.

Only ``exon`` and ``CDS`` feature rows are used; other feature types are
ignored. Uncompressed UTF-8/ASCII files only. BED12 carries no genotype,
phase, or attribute columns; use a native annotation converter when you need
to round-trip the original file verbatim.
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.parse
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

__all__ = [
    "Exon",
    "Transcript",
    "convert",
    "parse_annotation",
    "parse_attributes",
    "to_bed12",
]

BED12_COLUMNS = 12
_GTF_ATTR_RE = re.compile(
    r'([A-Za-z0-9_.:-]+)\s+(?:"((?:[^"\\]|\\.)*)"|([^;\s]+))'
)
_GFF3_ATTR_START_RE = re.compile(r"^[A-Za-z0-9_.:-]+\s*=")
_UNESCAPE_RE = re.compile(r'\\(["\\])')


@dataclass(frozen=True)
class Exon:
    """One 1-based inclusive exon or CDS interval with its source line."""

    start: int
    end: int
    line: int


@dataclass
class Transcript:
    """Validated exon/CDS model for one transcript."""

    transcript_id: str
    chrom: str
    strand: str
    exons: list[Exon] = field(default_factory=list)
    cds: list[Exon] = field(default_factory=list)


def parse_attributes(text: str, flavor: str) -> dict[str, str]:
    """Parse a GTF or GFF3 attribute column into a mapping.

    ``flavor`` is ``"gtf"`` (``key "value";``) or ``"gff3"`` (``key=value;``
    with percent-decoding). Raises ``ValueError`` on malformed GFF3 fields.
    """
    if flavor not in ("gtf", "gff3"):
        raise ValueError(f"unknown attribute flavor {flavor!r}")
    attributes: dict[str, str] = {}
    if not text or text == ".":
        return attributes
    if flavor == "gtf":
        for match in _GTF_ATTR_RE.finditer(text):
            key = match.group(1)
            if match.group(2) is not None:
                value = _UNESCAPE_RE.sub(r"\1", match.group(2))
            else:
                value = match.group(3)
            attributes[key] = value
        return attributes

    for part in text.split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError(f"malformed GFF3 attribute {part!r}; expected key=value")
        key, value = part.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"malformed GFF3 attribute {part!r}: empty key")
        attributes[key] = urllib.parse.unquote(value.strip())
    return attributes


def _detect_flavor(attribute_text: str) -> str | None:
    stripped = attribute_text.strip()
    if not stripped or stripped == ".":
        return None
    return "gff3" if _GFF3_ATTR_START_RE.match(stripped) else "gtf"


def _validate_identifier(identifier: str, *, line: int) -> str:
    if not identifier or any(char.isspace() for char in identifier):
        raise ValueError(
            f"line {line}: transcript identifier {identifier!r} must be nonempty "
            "and contain no whitespace"
        )
    return identifier


def parse_annotation(text: str) -> tuple[list[Transcript], int]:
    """Parse GTF or GFF3 text into transcript models.

    Returns ``(transcripts sorted by transcript_id, skipped_feature_count)``.
    ``skipped_feature_count`` counts exon/CDS rows that carry no transcript
    identifier (GTF ``transcript_id`` / GFF3 ``Parent``).
    """
    transcripts: dict[str, Transcript] = {}
    skipped = 0
    flavor: str | None = None

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.rstrip("\r\n")
        if line.startswith("##FASTA"):
            break
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.split("\t")
        if len(fields) != 9:
            raise ValueError(
                f"line {line_number}: expected 9 tab-separated columns, "
                f"found {len(fields)}"
            )
        chrom, _source, feature, start_text, end_text, _score, strand, _phase, attrs_text = fields
        if feature not in ("exon", "CDS"):
            continue
        if not chrom or any(char.isspace() for char in chrom):
            raise ValueError(f"line {line_number}: invalid seqid {chrom!r}")
        if strand not in ("+", "-", "."):
            raise ValueError(
                f"line {line_number}: strand must be '+', '-', or '.', got {strand!r}"
            )
        try:
            start = int(start_text)
            end = int(end_text)
        except ValueError as exc:
            raise ValueError(
                f"line {line_number}: start and end must be integers"
            ) from exc
        if start < 1 or end < start:
            raise ValueError(
                f"line {line_number}: invalid interval {start}-{end}; "
                "require 1 <= start <= end"
            )

        if flavor is None:
            flavor = _detect_flavor(attrs_text)
        current_flavor = flavor or "gtf"
        try:
            attributes = parse_attributes(attrs_text, current_flavor)
        except ValueError as exc:
            raise ValueError(f"line {line_number}: {exc}") from exc

        if current_flavor == "gff3":
            raw_parents = attributes.get("Parent", "")
            transcript_ids = [
                parent.strip() for parent in raw_parents.split(",") if parent.strip()
            ]
        else:
            transcript_id = attributes.get("transcript_id", "").strip()
            transcript_ids = [transcript_id] if transcript_id else []

        if not transcript_ids:
            skipped += 1
            continue

        exon = Exon(start=start, end=end, line=line_number)
        for transcript_id in transcript_ids:
            transcript_id = _validate_identifier(transcript_id, line=line_number)
            model = transcripts.get(transcript_id)
            if model is None:
                model = Transcript(
                    transcript_id=transcript_id, chrom=chrom, strand=strand
                )
                transcripts[transcript_id] = model
            else:
                if model.chrom != chrom:
                    raise ValueError(
                        f"line {line_number}: transcript {transcript_id!r} occurs on "
                        f"multiple contigs ({model.chrom!r} and {chrom!r})"
                    )
                if model.strand != strand:
                    raise ValueError(
                        f"line {line_number}: transcript {transcript_id!r} has "
                        f"inconsistent strand ({model.strand!r} and {strand!r})"
                    )
            if feature == "exon":
                model.exons.append(exon)
            else:
                model.cds.append(exon)

    return [transcripts[key] for key in sorted(transcripts)], skipped


def to_bed12(model: Transcript) -> list[str]:
    """Return the 12 BED12 fields for one transcript model.

    Raises ``ValueError`` when exons overlap or a CDS segment is not contained
    in an exon.
    """
    if not model.exons:
        raise ValueError(
            f"transcript {model.transcript_id!r} has CDS features but no exon "
            "features; BED12 requires an exon model"
        )
    exons = sorted(model.exons, key=lambda exon: (exon.start, exon.end, exon.line))
    for previous, current in zip(exons, exons[1:]):
        if current.start <= previous.end:
            raise ValueError(
                f"transcript {model.transcript_id!r}: overlapping or duplicate exons "
                f"at lines {previous.line} and {current.line} "
                f"({previous.start}-{previous.end}, {current.start}-{current.end})"
            )

    for cds in sorted(model.cds, key=lambda exon: (exon.start, exon.end, exon.line)):
        if not any(
            exon.start <= cds.start and cds.end <= exon.end for exon in exons
        ):
            raise ValueError(
                f"transcript {model.transcript_id!r}: CDS segment "
                f"{cds.start}-{cds.end} at line {cds.line} is not contained "
                "within an exon"
            )

    chrom_start = exons[0].start - 1
    chrom_end = exons[-1].end
    block_sizes = [exon.end - exon.start + 1 for exon in exons]
    block_starts = [exon.start - exons[0].start for exon in exons]

    if model.cds:
        thick_start = min(cds.start for cds in model.cds) - 1
        thick_end = max(cds.end for cds in model.cds)
    else:
        thick_start = chrom_start
        thick_end = chrom_end

    fields = [
        model.chrom,
        str(chrom_start),
        str(chrom_end),
        model.transcript_id,
        "0",
        model.strand,
        str(thick_start),
        str(thick_end),
        "0",
        str(len(exons)),
        ",".join(str(size) for size in block_sizes),
        ",".join(str(offset) for offset in block_starts),
    ]
    assert len(fields) == BED12_COLUMNS
    return fields


def convert(
    text: str,
    *,
    transcript_ids: Sequence[str] | None = None,
    exclude_noncoding: bool = False,
) -> tuple[list[str], int]:
    """Convert GTF/GFF3 text into sorted BED12 lines.

    Returns ``(bed12_lines, skipped_feature_count)``. When ``transcript_ids``
    is supplied, every requested identifier must exist in the annotation or a
    ``ValueError`` is raised. With ``exclude_noncoding``, transcripts without
    CDS rows are omitted after validation (their exon model is still checked).
    """
    models, skipped = parse_annotation(text)
    if not models:
        raise ValueError(
            "no exon/CDS features with transcript identifiers were found; "
            "supply a GTF or GFF3 annotation"
        )
    available = {model.transcript_id: model for model in models}
    requested = list(dict.fromkeys(transcript_ids or []))
    if requested:
        missing = [identifier for identifier in requested if identifier not in available]
        if missing:
            raise ValueError(
                "requested transcript(s) not found: " + ", ".join(missing)
            )
        selected = [available[identifier] for identifier in requested]
    else:
        selected = models

    rows: list[tuple[str, int, int, str, list[str]]] = []
    for model in selected:
        fields = to_bed12(model)
        if exclude_noncoding and not model.cds:
            continue
        rows.append((model.chrom, int(fields[1]), int(fields[2]), model.transcript_id, fields))
    rows.sort(key=lambda row: (row[0], row[1], row[2], row[3]))
    return ["\t".join(row[4]) for row in rows], skipped


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Convert GTF or GFF3 transcript models to BED12 with strict "
            "coordinate and consistency checks. Uncompressed input only."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", type=Path, help="GTF or GFF3 annotation file")
    parser.add_argument("-o", "--output", type=Path, help="Write BED12 here instead of stdout")
    parser.add_argument(
        "--transcript",
        action="append",
        default=[],
        metavar="ID",
        help="Emit only this transcript ID (repeatable); unknown IDs are an error",
    )
    parser.add_argument(
        "--exclude-noncoding",
        action="store_true",
        help="Omit transcripts that have no CDS rows (thickStart would equal chromStart)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        text = args.input.read_text(encoding="utf-8-sig")
        lines, skipped = convert(
            text,
            transcript_ids=args.transcript or None,
            exclude_noncoding=args.exclude_noncoding,
        )
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if skipped:
        print(
            f"warning: skipped {skipped} exon/CDS feature(s) without a "
            "transcript_id or Parent",
            file=sys.stderr,
        )
    output_text = ("\n".join(lines) + "\n") if lines else ""
    if args.output:
        try:
            args.output.write_text(output_text, encoding="utf-8", newline="\n")
        except OSError as exc:
            print(f"error: could not write {args.output}: {exc}", file=sys.stderr)
            return 2
    else:
        sys.stdout.write(output_text)
    if args.exclude_noncoding and not lines:
        print("warning: no coding transcripts matched the selected filters", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
