#!/usr/bin/env python3
"""Audit a realized randomization schedule for allocation and covariate balance.

``randomization.py`` generates schedules; this script checks an exported schedule
CSV after generation and before unblinding. It is standard-library only so it
can inspect the CSV that ``DataFrame.to_csv`` produced without recreating the
skill's numpy/pandas/pydoe environment.

What is checked:
  * **Overall arm balance** -- counts, observed proportions, and deviations
    from the target allocation (equal by default, or explicit ``arm=weight``
    pairs such as ``treatment=2,control=1``) against an absolute proportion
    tolerance.
  * **Permuted-block integrity** (optional ``--block-col``) -- each block of the
    nominal block size must match the target ratio; a smaller final block is
    accepted as ``partial`` only when no arm exceeds its full-block allowance.
    Larger or non-proportional blocks are flagged as unbalanced.
  * **Stratum balance** (optional ``--stratum-col``) -- each stratum's arm
    proportions are compared with the target ratio using the same tolerance.
  * **Numeric covariate balance** (optional ``--covariate``) -- pairwise
    standardized mean differences (SMD) using the pooled sample SD, flagged
    above ``--smd-threshold`` (default 0.10).

This audits the realized schedule, not whether the randomization sequence was
unpredictable or concealed. Missing covariate values are ignored pairwise and
counted; non-numeric or non-finite covariate values are errors. Exit codes:
0 = no flags, 1 = at least one balance flag, 2 = unreadable or invalid input.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

__all__ = [
    "audit_schedule",
    "format_text",
    "parse_ratio",
    "read_schedule",
]

_EPSILON = 1e-9


def read_schedule(
    path: Path | str, *, delimiter: str = ","
) -> tuple[list[str], list[dict[str, str]]]:
    """Read a schedule CSV into ``(fieldnames, rows)``.

    Headers are stripped of surrounding whitespace, duplicate or empty names
    are rejected, completely blank lines are skipped, and every nonblank data
    row must have exactly as many fields as the header.
    """
    path = Path(path)
    if delimiter in ("tab", "\\t"):
        delimiter = "\t"
    if len(delimiter) != 1:
        raise ValueError("delimiter must be a single character (or 'tab')")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, delimiter=delimiter)
        try:
            header = next(reader)
        except StopIteration as exc:
            raise ValueError("CSV is empty") from exc
        fieldnames = [name.strip() for name in header]
        if any(not name for name in fieldnames):
            raise ValueError("CSV header contains an empty column name")
        if len(set(fieldnames)) != len(fieldnames):
            raise ValueError("CSV header contains duplicate column names")
        rows: list[dict[str, str]] = []
        for line_number, values in enumerate(reader, start=2):
            if not values or all(not value.strip() for value in values):
                continue
            if len(values) != len(fieldnames):
                raise ValueError(
                    f"line {line_number}: expected {len(fieldnames)} fields, "
                    f"found {len(values)}"
                )
            rows.append(
                {fieldnames[index]: values[index] for index in range(len(fieldnames))}
            )
    if not rows:
        raise ValueError("CSV contains no data rows")
    return fieldnames, rows


def parse_ratio(text: str | None, arms: Sequence[str]) -> dict[str, float]:
    """Return target weights for ``arms`` from ``arm=weight`` pairs.

    ``None`` means equal weights. Every observed arm must appear exactly once
    and every weight must be finite and positive.
    """
    arm_list = list(arms)
    if text is None:
        return {arm: 1.0 for arm in arm_list}
    weights: dict[str, float] = {}
    entries = [entry.strip() for entry in text.split(",") if entry.strip()]
    if not entries:
        raise ValueError("ratio must name at least one arm=weight pair")
    for entry in entries:
        if "=" not in entry:
            raise ValueError(f"ratio entry {entry!r} must be arm=weight")
        arm, weight_text = entry.split("=", 1)
        arm = arm.strip()
        if not arm:
            raise ValueError(f"ratio entry {entry!r} has an empty arm name")
        if arm in weights:
            raise ValueError(f"ratio names arm {arm!r} more than once")
        try:
            weight = float(weight_text.strip())
        except ValueError as exc:
            raise ValueError(
                f"ratio weight for arm {arm!r} must be a number, got {weight_text!r}"
            ) from exc
        if not math.isfinite(weight) or weight <= 0:
            raise ValueError(f"ratio weight for arm {arm!r} must be finite and positive")
        weights[arm] = weight
    missing = sorted(set(arm_list) - set(weights))
    unknown = sorted(set(weights) - set(arm_list))
    if missing or unknown:
        parts = []
        if missing:
            parts.append("missing observed arm(s): " + ", ".join(missing))
        if unknown:
            parts.append("unknown arm(s): " + ", ".join(unknown))
        raise ValueError("ratio does not match the observed arms (" + "; ".join(parts) + ")")
    return {arm: weights[arm] for arm in arm_list}


def _require_column(fieldnames: Sequence[str], column: str, role: str) -> None:
    if column not in fieldnames:
        raise ValueError(f"{role} column not found: {column!r}")


def _text_cell(row: Mapping[str, str], column: str, index: int) -> str:
    value = row.get(column)
    if value is None:
        raise ValueError(f"row {index}: missing {column!r} field")
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"row {index}: empty {column!r} value")
    return stripped


def _proportions(counts: Mapping[str, int], total: int, arms: Sequence[str]) -> dict[str, float]:
    return {arm: counts[arm] / total for arm in arms}


def _max_deviation(
    counts: Mapping[str, int], total: int, target: Mapping[str, float], arms: Sequence[str]
) -> float:
    return max(abs(counts[arm] / total - target[arm]) for arm in arms)


def _block_audit(
    fieldnames: Sequence[str],
    rows: Sequence[Mapping[str, str]],
    *,
    block_col: str,
    arms: Sequence[str],
    arm_values: Sequence[str],
    target_proportions: Mapping[str, float],
    block_size: int | None,
) -> tuple[dict[str, Any], list[str]]:
    _require_column(fieldnames, block_col, "block")
    blocks: dict[str, list[str]] = defaultdict(list)
    for index, (row, arm) in enumerate(zip(rows, arm_values), start=1):
        block = _text_cell(row, block_col, index)
        blocks[block].append(arm)
    if not blocks:
        raise ValueError("no blocks found in the block column")

    sizes = {block: len(members) for block, members in blocks.items()}
    if block_size is not None:
        if isinstance(block_size, bool) or not isinstance(block_size, int) or block_size < 1:
            raise ValueError("block_size must be an integer >= 1")
        nominal = block_size
        source = "argument"
    else:
        size_counts = Counter(sizes.values())
        nominal = max(size_counts, key=lambda size: (size_counts[size], size))
        source = "inferred"

    flags: list[str] = []
    block_entries: list[dict[str, Any]] = []
    balanced_blocks: list[str] = []
    partial_blocks: list[str] = []
    unbalanced_blocks: list[dict[str, Any]] = []
    complete_max_deviation = 0.0

    for block in sorted(blocks):
        members = blocks[block]
        size = len(members)
        counts = {arm: members.count(arm) for arm in arms}
        proportions = _proportions(counts, size, arms)
        deviation = _max_deviation(counts, size, target_proportions, arms)
        expected_full = {arm: target_proportions[arm] * nominal for arm in arms}
        status = "balanced"
        reason = ""
        if size == nominal:
            complete_max_deviation = max(complete_max_deviation, deviation)
            if any(
                abs(counts[arm] - expected_full[arm]) > _EPSILON for arm in arms
            ):
                status = "unbalanced"
                reason = "complete block does not match the target ratio"
        elif size < nominal:
            over = [
                arm for arm in arms if counts[arm] > expected_full[arm] + _EPSILON
            ]
            if over:
                status = "unbalanced"
                reason = (
                    "partial block exceeds full-block allowance for: "
                    + ", ".join(over)
                )
            else:
                status = "partial"
        else:
            status = "unbalanced"
            reason = f"block size {size} exceeds nominal block size {nominal}"

        entry = {
            "block": block,
            "size": size,
            "counts": counts,
            "observed_proportions": proportions,
            "expected_full_block_counts": expected_full,
            "max_absolute_proportion_deviation": deviation,
            "status": status,
        }
        if reason:
            entry["reason"] = reason
        block_entries.append(entry)
        if status == "balanced":
            balanced_blocks.append(block)
        elif status == "partial":
            partial_blocks.append(block)
        else:
            unbalanced = {
                "block": block,
                "size": size,
                "counts": counts,
                "reason": reason,
            }
            unbalanced_blocks.append(unbalanced)
            flags.append(
                f"block {block!r} is unbalanced (size {size}, counts {counts}, {reason})"
            )

    audit = {
        "block_column": block_col,
        "nominal_block_size": nominal,
        "block_size_source": source,
        "block_count": len(blocks),
        "balanced_blocks": balanced_blocks,
        "partial_blocks": partial_blocks,
        "unbalanced_blocks": unbalanced_blocks,
        "complete_block_max_absolute_proportion_deviation": complete_max_deviation,
        "blocks": block_entries,
    }
    return audit, flags


def _stratum_audit(
    fieldnames: Sequence[str],
    rows: Sequence[Mapping[str, str]],
    *,
    stratum_col: str,
    arms: Sequence[str],
    arm_values: Sequence[str],
    target_proportions: Mapping[str, float],
    tolerance: float,
) -> tuple[dict[str, Any], list[str]]:
    _require_column(fieldnames, stratum_col, "stratum")
    strata: dict[str, list[str]] = defaultdict(list)
    for index, (row, arm) in enumerate(zip(rows, arm_values), start=1):
        stratum = _text_cell(row, stratum_col, index)
        strata[stratum].append(arm)
    if not strata:
        raise ValueError("no strata found in the stratum column")

    flags: list[str] = []
    entries: list[dict[str, Any]] = []
    all_within = True
    max_overall = 0.0
    for stratum in sorted(strata):
        members = strata[stratum]
        size = len(members)
        counts = {arm: members.count(arm) for arm in arms}
        proportions = _proportions(counts, size, arms)
        deviation = _max_deviation(counts, size, target_proportions, arms)
        max_overall = max(max_overall, deviation)
        within = deviation <= tolerance + _EPSILON
        if not within:
            all_within = False
            flags.append(
                f"stratum {stratum!r} exceeds proportion tolerance {tolerance:g} "
                f"(max deviation {deviation:.4f})"
            )
        entries.append(
            {
                "stratum": stratum,
                "rows": size,
                "counts": counts,
                "observed_proportions": proportions,
                "max_absolute_proportion_deviation": deviation,
                "within_tolerance": within,
            }
        )
    return (
        {
            "stratum_column": stratum_col,
            "proportion_tolerance": tolerance,
            "all_within_tolerance": all_within,
            "max_absolute_proportion_deviation": max_overall,
            "strata": entries,
        },
        flags,
    )


def _parse_covariates(
    fieldnames: Sequence[str],
    rows: Sequence[Mapping[str, str]],
    covariates: Sequence[str],
    *,
    grouping_columns: set[str],
) -> dict[str, list[float | None]]:
    names = list(dict.fromkeys(covariates))
    parsed: dict[str, list[float | None]] = {}
    for name in names:
        _require_column(fieldnames, name, "covariate")
        if name in grouping_columns:
            raise ValueError(
                f"covariate {name!r} cannot also be a grouping or identifier column"
            )
        values: list[float | None] = []
        for index, row in enumerate(rows, start=1):
            raw = row.get(name)
            if raw is None:
                raise ValueError(f"row {index}: missing {name!r} field")
            text = raw.strip()
            if not text:
                values.append(None)
                continue
            try:
                number = float(text)
            except ValueError as exc:
                raise ValueError(
                    f"row {index}: covariate {name!r} must be numeric, got {text!r}"
                ) from exc
            if not math.isfinite(number):
                raise ValueError(
                    f"row {index}: covariate {name!r} must be finite"
                )
            values.append(number)
        parsed[name] = values
    return parsed


def _mean_variance(values: Sequence[float]) -> tuple[float, float]:
    count = len(values)
    mean = sum(values) / count
    if not math.isfinite(mean):
        raise ValueError("covariate values produce a non-finite mean")
    if count < 2:
        return mean, 0.0
    variance = sum((value - mean) * (value - mean) for value in values) / (count - 1)
    if not math.isfinite(variance):
        raise ValueError("covariate values are too large to summarize with a finite variance")
    return mean, variance


def _covariate_audit(
    covariates: Sequence[str],
    values_by_covariate: Mapping[str, Sequence[float | None]],
    arm_values: Sequence[str],
    arms: Sequence[str],
    threshold: float,
) -> tuple[dict[str, Any], list[str]]:
    flags: list[str] = []
    entries: list[dict[str, Any]] = []
    for name in covariates:
        values = values_by_covariate[name]
        missing = sum(1 for value in values if value is None)
        by_arm: dict[str, list[float]] = {arm: [] for arm in arms}
        for arm, value in zip(arm_values, values):
            if value is not None:
                by_arm[arm].append(value)
        pairs: list[dict[str, Any]] = []
        for arm_a, arm_b in itertools.combinations(arms, 2):
            a = by_arm[arm_a]
            b = by_arm[arm_b]
            pair: dict[str, Any] = {
                "arm_a": arm_a,
                "arm_b": arm_b,
                "n_a": len(a),
                "n_b": len(b),
                "mean_a": None,
                "mean_b": None,
                "smd": None,
                "absolute_smd": None,
                "exceeds_threshold": False,
                "note": "",
            }
            if len(a) < 2 or len(b) < 2:
                pair["note"] = "need at least 2 non-missing values per arm"
                if a:
                    pair["mean_a"] = sum(a) / len(a)
                if b:
                    pair["mean_b"] = sum(b) / len(b)
                pairs.append(pair)
                continue
            mean_a, variance_a = _mean_variance(a)
            mean_b, variance_b = _mean_variance(b)
            pair["mean_a"] = mean_a
            pair["mean_b"] = mean_b
            pooled_sd = math.sqrt((variance_a + variance_b) / 2.0)
            if pooled_sd <= _EPSILON:
                if math.isclose(mean_a, mean_b, rel_tol=1e-12, abs_tol=1e-12):
                    pair["smd"] = 0.0
                    pair["absolute_smd"] = 0.0
                else:
                    pair["exceeds_threshold"] = True
                    pair["note"] = "zero pooled variance with different means"
                    flags.append(
                        f"covariate {name!r}: {arm_a} vs {arm_b} has zero pooled "
                        "variance with different means"
                    )
            else:
                smd = (mean_a - mean_b) / pooled_sd
                absolute = abs(smd)
                pair["smd"] = smd
                pair["absolute_smd"] = absolute
                if absolute > threshold:
                    pair["exceeds_threshold"] = True
                    flags.append(
                        f"covariate {name!r}: {arm_a} vs {arm_b} |SMD|={absolute:.3f} "
                        f"exceeds threshold {threshold:g}"
                    )
            pairs.append(pair)
        entries.append({"covariate": name, "missing": missing, "pairs": pairs})
    return {"smd_threshold": threshold, "covariates": entries}, flags


def audit_schedule(
    fieldnames: Sequence[str],
    rows: Sequence[Mapping[str, str]],
    *,
    arm_col: str = "arm",
    block_col: str | None = None,
    stratum_col: str | None = None,
    unit_col: str | None = None,
    covariates: Sequence[str] = (),
    ratio: str | None = None,
    proportion_tolerance: float = 0.05,
    block_size: int | None = None,
    smd_threshold: float = 0.10,
) -> dict[str, Any]:
    """Audit parsed schedule rows and return a JSON-serializable report.

    Raises ``ValueError`` for structural/input errors (missing columns, bad
    numeric values, duplicate unit IDs, invalid tolerances, or fewer than two
    arms). Balance problems are reported in ``flags`` instead of raising.
    """
    if not rows:
        raise ValueError("schedule contains no data rows")
    _require_column(fieldnames, arm_col, "arm")
    if not isinstance(proportion_tolerance, (int, float)) or isinstance(
        proportion_tolerance, bool
    ):
        raise ValueError("proportion_tolerance must be a number in [0, 1]")
    proportion_tolerance = float(proportion_tolerance)
    if not math.isfinite(proportion_tolerance) or not 0 <= proportion_tolerance <= 1:
        raise ValueError("proportion_tolerance must be a finite number in [0, 1]")
    if not isinstance(smd_threshold, (int, float)) or isinstance(smd_threshold, bool):
        raise ValueError("smd_threshold must be a finite non-negative number")
    smd_threshold = float(smd_threshold)
    if not math.isfinite(smd_threshold) or smd_threshold < 0:
        raise ValueError("smd_threshold must be a finite non-negative number")

    arm_values = [_text_cell(row, arm_col, index) for index, row in enumerate(rows, start=1)]
    arms = sorted(set(arm_values))
    if len(arms) < 2:
        raise ValueError("at least two arms are required for an allocation audit")
    weights = parse_ratio(ratio, arms)
    total_weight = sum(weights.values())
    target_proportions = {arm: weights[arm] / total_weight for arm in arms}

    if unit_col is not None:
        _require_column(fieldnames, unit_col, "unit")
        seen_units: dict[str, int] = {}
        for index, row in enumerate(rows, start=1):
            unit = _text_cell(row, unit_col, index)
            if unit in seen_units:
                raise ValueError(
                    f"row {index}: duplicate unit identifier {unit!r} "
                    f"(first seen at row {seen_units[unit]})"
                )
            seen_units[unit] = index

    total_rows = len(rows)
    counts = {arm: arm_values.count(arm) for arm in arms}
    observed = {arm: counts[arm] / total_rows for arm in arms}
    deviations = {arm: observed[arm] - target_proportions[arm] for arm in arms}
    max_deviation = max(abs(value) for value in deviations.values())
    overall_within = max_deviation <= proportion_tolerance + _EPSILON

    flags: list[str] = []
    if not overall_within:
        flags.append(
            f"overall arm proportions exceed tolerance {proportion_tolerance:g} "
            f"(max deviation {max_deviation:.4f})"
        )

    report: dict[str, Any] = {
        "rows": total_rows,
        "arm_column": arm_col,
        "arms": arms,
        "counts": counts,
        "observed_proportions": observed,
        "target_weights": weights,
        "target_proportions": target_proportions,
        "expected_counts": {arm: target_proportions[arm] * total_rows for arm in arms},
        "proportion_deviations": deviations,
        "max_absolute_proportion_deviation": max_deviation,
        "proportion_tolerance": proportion_tolerance,
        "overall_within_tolerance": overall_within,
        "block_audit": None,
        "stratum_audit": None,
        "covariate_audit": None,
    }

    grouping_columns = {arm_col}
    if block_col is not None:
        grouping_columns.add(block_col)
        block_report, block_flags = _block_audit(
            fieldnames,
            rows,
            block_col=block_col,
            arms=arms,
            arm_values=arm_values,
            target_proportions=target_proportions,
            block_size=block_size,
        )
        report["block_audit"] = block_report
        flags.extend(block_flags)
    elif block_size is not None:
        raise ValueError("block_size requires block_col")

    if stratum_col is not None:
        grouping_columns.add(stratum_col)
        stratum_report, stratum_flags = _stratum_audit(
            fieldnames,
            rows,
            stratum_col=stratum_col,
            arms=arms,
            arm_values=arm_values,
            target_proportions=target_proportions,
            tolerance=proportion_tolerance,
        )
        report["stratum_audit"] = stratum_report
        flags.extend(stratum_flags)

    if unit_col is not None:
        grouping_columns.add(unit_col)
    covariate_names = list(dict.fromkeys(covariates))
    if covariate_names:
        values_by_covariate = _parse_covariates(
            fieldnames,
            rows,
            covariate_names,
            grouping_columns=grouping_columns,
        )
        covariate_report, covariate_flags = _covariate_audit(
            covariate_names,
            values_by_covariate,
            arm_values,
            arms,
            smd_threshold,
        )
        report["covariate_audit"] = covariate_report
        flags.extend(covariate_flags)

    report["flags"] = flags
    report["audit_passed"] = not flags
    return report


def _format_percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def format_text(report: Mapping[str, Any]) -> str:
    """Render a concise ASCII audit summary for people and logs."""
    arms = report["arms"]
    ratio_text = ", ".join(
        f"{arm}={report['target_weights'][arm]:g}" for arm in arms
    )
    lines = [
        f"Allocation audit: {report['rows']} rows, {len(arms)} arms, ratio {ratio_text}",
        f"Overall max proportion deviation: "
        f"{report['max_absolute_proportion_deviation']:.4f} "
        f"(tolerance {report['proportion_tolerance']:g}) "
        f"[{'OK' if report['overall_within_tolerance'] else 'FLAG'}]",
    ]
    for arm in arms:
        lines.append(
            f"  {arm}: {report['counts'][arm]} rows "
            f"({_format_percent(report['observed_proportions'][arm])}; "
            f"target {_format_percent(report['target_proportions'][arm])})"
        )

    block_audit = report.get("block_audit")
    if block_audit is not None:
        lines.append(
            f"Blocks ({block_audit['block_column']}): nominal size "
            f"{block_audit['nominal_block_size']} ({block_audit['block_size_source']}); "
            f"{len(block_audit['balanced_blocks'])} balanced, "
            f"{len(block_audit['unbalanced_blocks'])} unbalanced, "
            f"{len(block_audit['partial_blocks'])} partial"
        )
        for entry in block_audit["blocks"]:
            counts_text = ", ".join(
                f"{arm}={entry['counts'][arm]}" for arm in arms
            )
            detail = f" -- {entry['reason']}" if entry.get("reason") else ""
            lines.append(
                f"  block {entry['block']}: size {entry['size']} ({counts_text}) "
                f"[{entry['status'].upper()}]{detail}"
            )

    stratum_audit = report.get("stratum_audit")
    if stratum_audit is not None:
        lines.append(
            f"Strata ({stratum_audit['stratum_column']}): "
            f"max deviation {stratum_audit['max_absolute_proportion_deviation']:.4f} "
            f"[{'OK' if stratum_audit['all_within_tolerance'] else 'FLAG'}]"
        )
        for entry in stratum_audit["strata"]:
            counts_text = ", ".join(
                f"{arm}={entry['counts'][arm]}" for arm in arms
            )
            lines.append(
                f"  stratum {entry['stratum']}: {entry['rows']} rows "
                f"({counts_text}) max deviation "
                f"{entry['max_absolute_proportion_deviation']:.4f} "
                f"[{'OK' if entry['within_tolerance'] else 'FLAG'}]"
            )

    covariate_audit = report.get("covariate_audit")
    if covariate_audit is not None:
        lines.append(
            f"Covariates: |SMD| threshold {covariate_audit['smd_threshold']:g}"
        )
        for entry in covariate_audit["covariates"]:
            lines.append(f"  {entry['covariate']} (missing {entry['missing']})")
            for pair in entry["pairs"]:
                if pair["smd"] is None:
                    smd_text = "undefined"
                else:
                    smd_text = f"{pair['smd']:.3f}"
                marker = "FLAG" if pair["exceeds_threshold"] else "OK"
                note = f" -- {pair['note']}" if pair["note"] else ""
                lines.append(
                    f"    {pair['arm_a']} vs {pair['arm_b']}: "
                    f"n={pair['n_a']}/{pair['n_b']} SMD={smd_text} [{marker}]{note}"
                )

    lines.append("Flags:" if report["flags"] else "Flags: none")
    lines.extend(f"  - {flag}" for flag in report["flags"])
    lines.append(
        "Result: " + ("PASS" if report["audit_passed"] else "FLAGGED IMBALANCE")
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Audit an exported randomization schedule CSV for arm, block, "
            "stratum, and covariate balance. Standard library only."
        ),
        epilog=(
            "Examples:\n"
            "  python audit_allocation.py schedule.csv --ratio treatment=2,control=1\n"
            "  python audit_allocation.py schedule.csv --block-col block "
            "--stratum-col stratum --covariate age --covariate weight\n"
            "Exit codes: 0 no flags, 1 balance flag(s), 2 invalid input."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input_csv", type=Path, help="Exported schedule CSV")
    parser.add_argument("--arm-col", default="arm", help="Arm column name (default: arm)")
    parser.add_argument("--block-col", help="Optional block column name (e.g. block)")
    parser.add_argument("--stratum-col", help="Optional stratum column name (e.g. stratum)")
    parser.add_argument("--unit-col", help="Optional unit identifier column; duplicates are an error")
    parser.add_argument(
        "--covariate",
        action="append",
        default=[],
        metavar="COLUMN",
        help="Numeric covariate column for pairwise SMD checks (repeatable)",
    )
    parser.add_argument(
        "--ratio",
        help="Target allocation as arm=weight pairs, e.g. 'treatment=2,control=1' (default: equal)",
    )
    parser.add_argument(
        "--proportion-tolerance",
        type=float,
        default=0.05,
        help="Absolute proportion deviation tolerance for overall and stratum checks (default: 0.05)",
    )
    parser.add_argument(
        "--block-size",
        type=int,
        help="Nominal permuted-block size (default: inferred as the most common block size)",
    )
    parser.add_argument(
        "--smd-threshold",
        type=float,
        default=0.10,
        help="Absolute standardized mean difference threshold for covariates (default: 0.10)",
    )
    parser.add_argument(
        "--delimiter",
        default=",",
        help="CSV delimiter: a single character or 'tab' (default: comma)",
    )
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Report format (default: text)")
    parser.add_argument("-o", "--output", type=Path, help="Write the report here instead of stdout")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        fieldnames, rows = read_schedule(args.input_csv, delimiter=args.delimiter)
        report = audit_schedule(
            fieldnames,
            rows,
            arm_col=args.arm_col,
            block_col=args.block_col,
            stratum_col=args.stratum_col,
            unit_col=args.unit_col,
            covariates=args.covariate,
            ratio=args.ratio,
            proportion_tolerance=args.proportion_tolerance,
            block_size=args.block_size,
            smd_threshold=args.smd_threshold,
        )
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        output = json.dumps(report, indent=2, sort_keys=True, allow_nan=False)
    else:
        output = format_text(report)
    output += "\n"
    if args.output is not None:
        try:
            args.output.write_text(output, encoding="utf-8", newline="\n")
        except OSError as exc:
            print(f"error: could not write {args.output}: {exc}", file=sys.stderr)
            return 2
    else:
        sys.stdout.write(output)
    return 0 if report["audit_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
