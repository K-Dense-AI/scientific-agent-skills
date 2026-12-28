"""Check exact binary rate changes against reported and assigned denominators."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Any

from _common import (
    ValidationError,
    error_exit,
    read_json,
    require_enum,
    require_exact_keys,
    require_identifier,
    require_list,
    require_object,
    require_unique,
    write_json_report,
)
from validate_claim_evidence import load_matrix, validate_matrix


@dataclass(frozen=True)
class Counts:
    successes: int
    reported: int
    omitted_failures: int
    unknown: int
    assigned: int

    @classmethod
    def parse(cls, raw: Any, context: str) -> Counts:
        fields = require_object(raw, context)
        require_exact_keys(fields, required=cls.__annotations__, context=context)
        if any(type(n) is not int or not 0 <= n <= 10**12 for n in fields.values()):
            raise ValidationError(f"{context} needs integer counts from 0 to 10^12")
        group = cls(**fields)
        if not group.assigned or group.successes > group.reported:
            raise ValidationError(
                f"{context} needs positive assigned and successes <= reported"
            )
        if group.reported + group.omitted_failures + group.unknown != group.assigned:
            raise ValidationError(f"{context} counts do not reconcile with assigned")
        return group

    @property
    def maximum(self) -> int:
        return self.successes + self.unknown


def attainable(base: Counts, candidate: Counts, change: int, relative: bool) -> bool:
    """Check whole successes in both groups without enumerating missing outcomes."""
    # For baseline successes x and candidate successes y, solve a*x + b = d*y.
    # Called only for changes within bounds, so the slope is nonnegative.
    a = candidate.assigned * (100 + change if relative else 100)
    b = 0 if relative else change * base.assigned * candidate.assigned
    d = 100 * base.assigned
    if a == 0:  # A relative change of -100% requires zero candidate successes.
        return candidate.successes == 0

    # Clip x to the interval allowed by the candidate counts, rounding inward.
    lower = max(base.successes, (d * candidate.successes - b + a - 1) // a)
    upper = min(base.maximum, (d * candidate.maximum - b) // a)
    # Integer y requires a*x = -b modulo d. Find the first such x >= lower.
    divisor = gcd(a, d)
    if b % divisor:
        return False
    step = d // divisor
    residue = (-b // divisor) * pow(a // divisor, -1, step)
    return lower + (residue - lower) % step <= upper


def check_change(base: Counts, candidate: Counts, change: int, relative: bool) -> dict:
    def delta(x: Fraction, y: Fraction) -> Fraction:
        return 100 * (y / x - 1 if relative else y - x)

    reported = None
    if base.reported and candidate.reported and (not relative or base.successes):
        reported = str(
            delta(
                Fraction(base.successes, base.reported),
                Fraction(candidate.successes, candidate.reported),
            )
        )
    result = {"reported_change": reported, "assigned_bounds": None}
    if relative and not base.successes:
        return dict(result, status="UNRESOLVED", reason="BASELINE_CAN_BE_ZERO")

    low = delta(
        Fraction(base.maximum, base.assigned),
        Fraction(candidate.successes, candidate.assigned),
    )
    high = delta(
        Fraction(base.successes, base.assigned),
        Fraction(candidate.maximum, candidate.assigned),
    )
    result["assigned_bounds"] = [str(low), str(high)]
    if not low <= change <= high:
        return dict(result, status="MISMATCH", reason="OUTSIDE_BOUNDS")
    if low == high:
        return dict(result, status="MATCH")
    if not attainable(base, candidate, change, relative):
        return dict(result, status="MISMATCH", reason="NO_INTEGER_COMPLETION")
    return dict(result, status="UNRESOLVED", reason="MISSING_OUTCOMES")


def audit(matrix: list[dict], raw: Any) -> dict:
    if not validate_matrix(matrix)["valid"]:
        raise ValidationError("resolve matrix errors before checking outcomes")
    ids = {row["claim_id"] for row in matrix}
    results = []
    for index, item in enumerate(require_list(raw, "outcomes", minimum=1)):
        context = f"outcomes[{index}]"
        row = require_object(item, context)
        require_exact_keys(
            row,
            required=("claim_id", "unit", "change", "baseline", "candidate"),
            context=context,
        )
        claim_id = require_identifier(row["claim_id"], f"{context}.claim_id")
        if claim_id not in ids:
            raise ValidationError(f"{context}.claim_id missing from matrix")
        unit = require_enum(
            row["unit"], {"percentage_points", "relative_percent"}, f"{context}.unit"
        )
        change = row["change"]
        if type(change) is not int or abs(change) > 10**14:
            raise ValidationError(
                f"{context}.change needs an exact integer within +/-10^14"
            )
        base = Counts.parse(row["baseline"], f"{context}.baseline")
        candidate = Counts.parse(row["candidate"], f"{context}.candidate")
        results.append(
            {
                "claim_id": claim_id,
                "unit": unit,
                "change": change,
                "baseline": asdict(base),
                "candidate": asdict(candidate),
                **check_change(base, candidate, change, unit == "relative_percent"),
            }
        )
    require_unique([row["claim_id"] for row in results], "outcomes")
    return {
        "schema_version": "1.0",
        "results": results,
        "notice": "Arithmetic on declared counts only. Verify the population, scoring rule and sources.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matrix", help="Local claim-evidence CSV")
    parser.add_argument("outcomes", help="Local JSON array of binary outcome counts")
    parser.add_argument("-o", "--output", help="Optional local JSON report")
    parser.add_argument(
        "--force", action="store_true", help="Replace an existing report"
    )
    args = parser.parse_args()
    try:
        if args.output and Path(args.output).expanduser().resolve() == Path(
            args.outcomes
        ).expanduser().resolve():
            raise ValidationError("report must be separate from the counts file")
        report = audit(load_matrix(args.matrix), read_json(args.outcomes))
        write_json_report(report, args.output, force=args.force)
        return int(any(row["status"] == "MISMATCH" for row in report["results"]))
    except ValidationError as exc:
        return error_exit(exc)
    except (ValueError, RecursionError, OSError):
        return error_exit(ValidationError("cannot process input or write report"))


if __name__ == "__main__":
    raise SystemExit(main())
