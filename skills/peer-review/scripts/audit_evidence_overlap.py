"""Compare declared sources for two checks of one claim and revision, offline."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from _common import (
    ValidationError,
    error_exit,
    read_json,
    require_exact_keys,
    require_identifier,
    require_identifier_list,
    require_list,
    require_object,
    require_unique,
    write_json_report,
)
from validate_claim_evidence import load_matrix, validate_matrix

ROLES = ("datasets", "exporters", "scorers", "execution_logs")
KEYS = ("check_id", "claim_id", "revision_id", "evidence_id")


def parse_check(raw: Any, context: str) -> dict:
    row = require_object(raw, context)
    require_exact_keys(row, required=KEYS + ROLES, context=context)
    check = {key: require_identifier(row[key], f"{context}.{key}") for key in KEYS}
    sources = {}
    incomplete = set()
    for role in ROLES:
        field = f"{context}.{role}"
        items = require_list(row[role], field, maximum=100)
        # A null entry preserves uncertainty alongside any known source IDs.
        known = [item for item in items if item is not None]
        if len(items) - len(known) > 1:
            raise ValidationError(f"{field} accepts at most one null marker")
        if None in items:
            incomplete.add(role)
        sources[role] = set(require_identifier_list(known, field))
    return dict(check, sources=sources, incomplete=incomplete)


def audit(matrix: list[dict], raw: Any) -> dict:
    if not validate_matrix(matrix)["valid"]:
        raise ValidationError("resolve matrix errors before comparing sources")
    pair = require_list(raw, "checks", minimum=2, maximum=2)
    left, right = [parse_check(row, f"checks[{i}]") for i, row in enumerate(pair)]
    check_ids = [left["check_id"], right["check_id"]]
    require_unique(check_ids, "checks")
    if any(left[key] != right[key] for key in ("claim_id", "revision_id")):
        raise ValidationError("checks must address the same claim and revision")

    evidence = {row["claim_id"]: row["evidence_ids"] for row in matrix}
    claim_id = left["claim_id"]
    if claim_id not in evidence:
        raise ValidationError("claim_id missing from matrix")
    evidence_ids = [left["evidence_id"], right["evidence_id"]]
    if not set(evidence_ids).issubset(evidence[claim_id]):
        raise ValidationError("each evidence_id must be mapped to this claim")

    comparison = {}
    for role in ROLES:
        shared = sorted(left["sources"][role] & right["sources"][role])
        unknown = [
            check["check_id"] for check in (left, right) if role in check["incomplete"]
        ]
        status = "UNKNOWN" if unknown else "NO_DECLARED_MATCH"
        comparison[role] = {
            "shared_ids": shared,
            "unknown_for": unknown,
            "status": "SHARED" if shared else status,
        }
    return {
        "schema_version": "1.0",
        "claim_id": claim_id,
        "revision_id": left["revision_id"],
        "check_ids": check_ids,
        "same_evidence_id": evidence_ids[0] == evidence_ids[1],
        "sources": comparison,
        "notice": "Declared IDs only. Independence, execution and correctness remain unverified.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matrix", help="Local claim-evidence CSV")
    parser.add_argument("checks", help="Local JSON pair of source declarations")
    parser.add_argument("-o", "--output", help="Optional private JSON report")
    parser.add_argument(
        "--force", action="store_true", help="Replace an existing report"
    )
    args = parser.parse_args()
    try:
        if (
            args.output
            and Path(args.output).expanduser().resolve()
            == Path(args.checks).expanduser().resolve()
        ):
            raise ValidationError("choose a report path separate from the declarations")
        report = audit(load_matrix(args.matrix), read_json(args.checks))
        write_json_report(report, args.output, force=args.force)
        return 0
    except ValidationError as exc:
        return error_exit(exc)
    except (ValueError, RecursionError, OSError):
        return error_exit(ValidationError("cannot process input or write report"))


if __name__ == "__main__":
    raise SystemExit(main())
