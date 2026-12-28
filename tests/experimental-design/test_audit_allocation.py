"""Tests for the allocation-balance audit CLI (standard library only)."""

from __future__ import annotations

import io
import json
import math
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import skill_contract

sys.dont_write_bytecode = True

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "experimental-design"
SCRIPTS = SKILL_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import audit_allocation  # noqa: E402

CliHelpTests = skill_contract.cli.help_test_case(SKILL_ROOT)


def make_rows(arms, *, blocks=None, strata=None, units=None, covariates=None):
    rows = []
    for index, arm in enumerate(arms):
        row = {"arm": arm}
        if units is not False:
            row["unit_id"] = str(units[index]) if units is not None else str(index + 1)
        if blocks is not None:
            row["block"] = blocks[index]
        if strata is not None:
            row["stratum"] = strata[index]
        for name, values in (covariates or {}).items():
            row[name] = str(values[index])
        rows.append(row)
    return rows


def make_fields(*, blocks=False, strata=False, units=True, covariates=()):
    fields = (["unit_id"] if units else []) + ["arm"]
    if blocks:
        fields.append("block")
    if strata:
        fields.append("stratum")
    fields.extend(covariates)
    return fields


class RatioTests(unittest.TestCase):
    def test_default_ratio_is_equal_across_arms(self):
        self.assertEqual(
            audit_allocation.parse_ratio(None, ["A", "B", "C"]),
            {"A": 1.0, "B": 1.0, "C": 1.0},
        )

    def test_explicit_pairs_allow_integers_and_decimals(self):
        self.assertEqual(
            audit_allocation.parse_ratio(" treatment = 2 , control=1 ", ["treatment", "control"]),
            {"treatment": 2.0, "control": 1.0},
        )
        self.assertEqual(
            audit_allocation.parse_ratio("A=0.5,B=1.5", ["A", "B"]),
            {"A": 0.5, "B": 1.5},
        )

    def test_invalid_ratios_are_rejected(self):
        cases = (
            ("", ["A", "B"]),
            ("A", ["A", "B"]),
            ("=1,B=1", ["A", "B"]),
            ("A=0,B=1", ["A", "B"]),
            ("A=-1,B=1", ["A", "B"]),
            ("A=nan,B=1", ["A", "B"]),
            ("A=inf,B=1", ["A", "B"]),
            ("A=x,B=1", ["A", "B"]),
            ("A=1,A=2,B=1", ["A", "B"]),
            ("A=1", ["A", "B"]),
            ("A=1,B=1,C=1", ["A", "B"]),
        )
        for text, arms in cases:
            with self.subTest(text=text), self.assertRaises(ValueError):
                audit_allocation.parse_ratio(text, arms)


class ReadScheduleTests(unittest.TestCase):
    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.temp = Path(self._temporary.name)

    def write(self, name, content, encoding="utf-8", newline=""):
        path = self.temp / name
        path.write_text(content, encoding=encoding, newline=newline)
        return path

    def test_reads_bom_whitespace_headers_blank_lines_and_crlf(self):
        path = self.write(
            "schedule.csv",
            " unit_id , arm , block \r\n1,A,B1\r\n\r\n2,B,B1\r\n",
        )
        fields, rows = audit_allocation.read_schedule(path)
        self.assertEqual(fields, ["unit_id", "arm", "block"])
        self.assertEqual(
            rows,
            [
                {"unit_id": "1", "arm": "A", "block": "B1"},
                {"unit_id": "2", "arm": "B", "block": "B1"},
            ],
        )

    def test_supports_tab_delimiter_and_quoted_commas(self):
        path = self.write("schedule.tsv", "arm\tage\nA\t10\nB\t20\n")
        fields, rows = audit_allocation.read_schedule(path, delimiter="tab")
        self.assertEqual(fields, ["arm", "age"])
        self.assertEqual(rows[1], {"arm": "B", "age": "20"})
        self.assertEqual(
            audit_allocation.read_schedule(path, delimiter="\\t")[0],
            ["arm", "age"],
        )
        quoted = self.write("quoted.csv", 'arm,age\n"drug, low",10\ncontrol,20\n')
        _, rows = audit_allocation.read_schedule(quoted)
        self.assertEqual(rows[0]["arm"], "drug, low")

    def test_malformed_csv_structure_is_rejected(self):
        cases = {
            "empty.csv": ("", "CSV is empty"),
            "header_only.csv": ("arm,age\n", "no data rows"),
            "duplicate.csv": ("arm,arm\nA,B\n", "duplicate column names"),
            "blank_header.csv": ("arm, ,age\nA,x,1\n", "empty column name"),
            "short_row.csv": ("arm,age\nA\n", "line 2: expected 2 fields, found 1"),
            "long_row.csv": ("arm,age\nA,1,extra\n", "line 2: expected 2 fields, found 3"),
        }
        for name, (content, message) in cases.items():
            with self.subTest(name=name):
                path = self.write(name, content)
                with self.assertRaisesRegex(ValueError, message):
                    audit_allocation.read_schedule(path)

    def test_bad_delimiter_and_missing_file_are_rejected(self):
        path = self.write("schedule.csv", "arm\nA\nB\n")
        with self.assertRaisesRegex(ValueError, "delimiter"):
            audit_allocation.read_schedule(path, delimiter="::")
        with self.assertRaises(FileNotFoundError):
            audit_allocation.read_schedule(self.temp / "missing.csv")


class OverallBalanceTests(unittest.TestCase):
    def test_balanced_two_to_one_schedule_passes(self):
        arms = ["treatment"] * 8 + ["control"] * 4
        rows = make_rows(arms, units=False)
        report = audit_allocation.audit_schedule(
            make_fields(units=False), rows, ratio="treatment=2,control=1"
        )
        self.assertEqual(report["rows"], 12)
        self.assertEqual(report["arms"], ["control", "treatment"])
        self.assertEqual(report["counts"], {"control": 4, "treatment": 8})
        self.assertEqual(report["target_weights"], {"control": 1.0, "treatment": 2.0})
        self.assertAlmostEqual(report["target_proportions"]["control"], 1 / 3)
        self.assertAlmostEqual(report["target_proportions"]["treatment"], 2 / 3)
        self.assertAlmostEqual(report["max_absolute_proportion_deviation"], 0.0)
        self.assertTrue(report["overall_within_tolerance"])
        self.assertTrue(report["audit_passed"])
        self.assertEqual(report["flags"], [])
        self.assertIsNone(report["block_audit"])
        self.assertIsNone(report["stratum_audit"])
        self.assertIsNone(report["covariate_audit"])
        json.dumps(report, allow_nan=False)

    def test_default_equal_ratio_and_tolerance_control_flags(self):
        rows = make_rows(["A"] * 7 + ["B"] * 5, units=False)
        report = audit_allocation.audit_schedule(make_fields(units=False), rows)
        self.assertEqual(report["arms"], ["A", "B"])
        self.assertEqual(report["target_weights"], {"A": 1.0, "B": 1.0})
        self.assertAlmostEqual(
            report["max_absolute_proportion_deviation"], 1 / 12, places=12
        )
        self.assertFalse(report["overall_within_tolerance"])
        self.assertFalse(report["audit_passed"])
        self.assertEqual(len(report["flags"]), 1)
        self.assertIn("overall arm proportions exceed tolerance 0.05", report["flags"][0])

        relaxed = audit_allocation.audit_schedule(
            make_fields(units=False), rows, proportion_tolerance=0.1
        )
        self.assertTrue(relaxed["overall_within_tolerance"])
        self.assertTrue(relaxed["audit_passed"])

    def test_equal_split_of_odd_n_passes_default_tolerance(self):
        rows = make_rows(["A"] * 6 + ["B"] * 5, units=False)
        report = audit_allocation.audit_schedule(make_fields(units=False), rows)
        self.assertAlmostEqual(report["max_absolute_proportion_deviation"], 1 / 22)
        self.assertTrue(report["audit_passed"])

    def test_imbalanced_two_to_one_schedule_is_flagged(self):
        rows = make_rows(["treatment"] * 6 + ["control"] * 6, units=False)
        report = audit_allocation.audit_schedule(
            make_fields(units=False), rows, ratio="treatment=2,control=1"
        )
        self.assertAlmostEqual(
            report["max_absolute_proportion_deviation"], 1 / 6, places=12
        )
        self.assertFalse(report["audit_passed"])
        self.assertIn("max deviation 0.1667", report["flags"][0])

    def test_allocation_report_is_deterministic_and_json_safe(self):
        rows = make_rows(["B", "A", "B", "A"], units=False)
        first = audit_allocation.audit_schedule(make_fields(units=False), rows)
        second = audit_allocation.audit_schedule(make_fields(units=False), list(rows))
        self.assertEqual(
            json.dumps(first, sort_keys=True),
            json.dumps(second, sort_keys=True),
        )
        json.dumps(first, allow_nan=False)

    def test_structural_errors_are_rejected(self):
        rows = make_rows(["A", "B"], units=False)
        cases = (
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), []), "no data rows"),
            (lambda: audit_allocation.audit_schedule(["arm"], rows, arm_col="treatment"), "arm column not found"),
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), make_rows(["A", "A"], units=False)), "at least two arms"),
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), make_rows(["A", " "], units=False)), "empty 'arm'"),
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), rows, proportion_tolerance=-0.1), "proportion_tolerance"),
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), rows, proportion_tolerance=1.1), "proportion_tolerance"),
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), rows, proportion_tolerance=math.nan), "proportion_tolerance"),
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), rows, proportion_tolerance=True), "proportion_tolerance"),
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), rows, smd_threshold=-1), "smd_threshold"),
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), rows, smd_threshold=math.inf), "smd_threshold"),
            (lambda: audit_allocation.audit_schedule(make_fields(units=False), rows, block_size=4), "block_size requires block_col"),
        )
        for call, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                call()

    def test_unit_column_duplicates_and_empties_are_rejected(self):
        rows = make_rows(["A", "B", "A", "B"], units=["u1", "u2", "u3", "u3"])
        with self.assertRaisesRegex(ValueError, "row 4: duplicate unit identifier 'u3' \\(first seen at row 3\\)"):
            audit_allocation.audit_schedule(
                make_fields(), rows, unit_col="unit_id"
            )
        empty = make_rows(["A", "B"], units=["u1", ""])
        with self.assertRaisesRegex(ValueError, "row 2: empty 'unit_id'"):
            audit_allocation.audit_schedule(make_fields(), empty, unit_col="unit_id")
        with self.assertRaisesRegex(ValueError, "unit column not found"):
            audit_allocation.audit_schedule(make_fields(units=False), make_rows(["A", "B"], units=False), unit_col="unit_id")

    def test_unit_column_accepts_unique_ids(self):
        rows = make_rows(["A", "B"], units=["u1", "u2"])
        report = audit_allocation.audit_schedule(make_fields(), rows, unit_col="unit_id")
        self.assertTrue(report["audit_passed"])


class BlockAuditTests(unittest.TestCase):
    def test_balanced_fixed_blocks_pass_with_inferred_size(self):
        arms = (["treatment"] * 4 + ["control"] * 2) * 3
        blocks = ["B1"] * 6 + ["B2"] * 6 + ["B3"] * 6
        rows = make_rows(arms, blocks=blocks)
        report = audit_allocation.audit_schedule(
            make_fields(blocks=True),
            rows,
            ratio="treatment=2,control=1",
            block_col="block",
        )
        audit = report["block_audit"]
        self.assertEqual(audit["nominal_block_size"], 6)
        self.assertEqual(audit["block_size_source"], "inferred")
        self.assertEqual(audit["block_count"], 3)
        self.assertEqual(audit["balanced_blocks"], ["B1", "B2", "B3"])
        self.assertEqual(audit["unbalanced_blocks"], [])
        self.assertEqual(audit["partial_blocks"], [])
        self.assertEqual(audit["complete_block_max_absolute_proportion_deviation"], 0.0)
        self.assertTrue(all(b["status"] == "balanced" for b in audit["blocks"]))
        self.assertEqual(report["flags"], [])
        self.assertTrue(report["audit_passed"])

    def test_smaller_plausible_final_block_is_partial_not_flagged(self):
        arms = ["treatment"] * 4 + ["control"] * 2 + ["treatment"] * 4 + ["control"] * 2 + ["treatment"] * 2 + ["control"]
        blocks = ["B1"] * 6 + ["B2"] * 6 + ["B3"] * 3
        rows = make_rows(arms, blocks=blocks)
        report = audit_allocation.audit_schedule(
            make_fields(blocks=True),
            rows,
            ratio="treatment=2,control=1",
            block_col="block",
        )
        audit = report["block_audit"]
        self.assertEqual(audit["nominal_block_size"], 6)
        self.assertEqual(audit["balanced_blocks"], ["B1", "B2"])
        self.assertEqual(audit["partial_blocks"], ["B3"])
        self.assertEqual(audit["unbalanced_blocks"], [])
        partial = next(b for b in audit["blocks"] if b["block"] == "B3")
        self.assertEqual(partial["status"], "partial")
        self.assertEqual(partial["counts"], {"control": 1, "treatment": 2})
        self.assertEqual(partial["expected_full_block_counts"], {"control": 2.0, "treatment": 4.0})
        self.assertTrue(report["audit_passed"])
        self.assertEqual(report["flags"], [])

    def test_partial_block_exceeding_full_block_allowance_is_unbalanced(self):
        arms = ["treatment"] * 4 + ["control"] * 2 + ["treatment"] * 4 + ["control"] * 2 + ["control"] * 4
        blocks = ["B1"] * 6 + ["B2"] * 6 + ["B3"] * 4
        rows = make_rows(arms, blocks=blocks)
        report = audit_allocation.audit_schedule(
            make_fields(blocks=True),
            rows,
            ratio="treatment=2,control=1",
            block_col="block",
        )
        audit = report["block_audit"]
        self.assertEqual(audit["nominal_block_size"], 6)
        self.assertEqual(audit["partial_blocks"], [])
        self.assertEqual(len(audit["unbalanced_blocks"]), 1)
        bad = audit["unbalanced_blocks"][0]
        self.assertEqual(bad["block"], "B3")
        self.assertEqual(bad["size"], 4)
        self.assertIn("exceeds full-block allowance for: control", bad["reason"])
        self.assertFalse(report["audit_passed"])
        self.assertTrue(any("block 'B3' is unbalanced" in flag for flag in report["flags"]))

    def test_complete_block_not_matching_ratio_is_unbalanced(self):
        arms = ["treatment"] * 4 + ["control"] * 2 + ["treatment"] * 3 + ["control"] * 3
        blocks = ["B1"] * 6 + ["B2"] * 6
        rows = make_rows(arms, blocks=blocks)
        report = audit_allocation.audit_schedule(
            make_fields(blocks=True),
            rows,
            ratio="treatment=2,control=1",
            block_col="block",
        )
        audit = report["block_audit"]
        self.assertEqual(audit["balanced_blocks"], ["B1"])
        self.assertEqual(
            [entry["block"] for entry in audit["unbalanced_blocks"]], ["B2"]
        )
        self.assertIn(
            "complete block does not match the target ratio",
            audit["unbalanced_blocks"][0]["reason"],
        )
        self.assertFalse(report["audit_passed"])

    def test_explicit_block_size_controls_allowance_and_rejects_oversized_block(self):
        arms = ["A"] * 2 + ["B"] * 2 + ["A"] + ["B"] * 3 + ["A", "B", "A", "B"]
        blocks = ["B1"] * 4 + ["B2"] * 4 + ["B3"] * 4
        rows = make_rows(arms, blocks=blocks)
        report = audit_allocation.audit_schedule(
            make_fields(blocks=True), rows, block_col="block", block_size=4
        )
        audit = report["block_audit"]
        self.assertEqual(audit["nominal_block_size"], 4)
        self.assertEqual(audit["block_size_source"], "argument")
        self.assertEqual(audit["balanced_blocks"], ["B1", "B3"])
        self.assertEqual(audit["unbalanced_blocks"][0]["block"], "B2")
        self.assertEqual(audit["unbalanced_blocks"][0]["reason"], "complete block does not match the target ratio")

        arms = ["A"] * 2 + ["B"] * 2 + ["A"] * 4 + ["B"] * 3
        blocks = ["B1"] * 4 + ["B2"] * 7
        rows = make_rows(arms, blocks=blocks)
        oversized = audit_allocation.audit_schedule(
            make_fields(blocks=True), rows, block_col="block", block_size=4
        )["block_audit"]
        bad = next(item for item in oversized["unbalanced_blocks"] if item["block"] == "B2")
        self.assertEqual(bad["reason"], "block size 7 exceeds nominal block size 4")

    def test_all_smaller_blocks_can_be_partial_when_block_size_is_larger(self):
        arms = ["A"] * 2 + ["B"] * 2 + ["A"] + ["B"]
        blocks = ["B1"] * 4 + ["B2"] * 2
        rows = make_rows(arms, blocks=blocks)
        report = audit_allocation.audit_schedule(
            make_fields(blocks=True), rows, block_col="block", block_size=6
        )
        audit = report["block_audit"]
        self.assertEqual(audit["balanced_blocks"], [])
        self.assertEqual(audit["partial_blocks"], ["B1", "B2"])
        self.assertEqual(audit["unbalanced_blocks"], [])
        self.assertTrue(report["audit_passed"])

    def test_block_column_errors(self):
        rows = make_rows(["A", "B"], blocks=["B1", "B1"])
        with self.assertRaisesRegex(ValueError, "block column not found"):
            audit_allocation.audit_schedule(make_fields(), rows, block_col="block")
        with self.assertRaisesRegex(ValueError, "block_size must be an integer >= 1"):
            audit_allocation.audit_schedule(
                make_fields(blocks=True), rows, block_col="block", block_size=0
            )
        bad = make_rows(["A", "B"], blocks=["B1", " "])
        with self.assertRaisesRegex(ValueError, "row 2: empty 'block'"):
            audit_allocation.audit_schedule(make_fields(blocks=True), bad, block_col="block")


class StratumAuditTests(unittest.TestCase):
    def test_stratum_proportions_are_checked_against_tolerance(self):
        arms = ["A"] * 3 + ["B"] * 3 + ["A"] * 4 + ["B"] * 2
        strata = ["siteA"] * 6 + ["siteB"] * 6
        rows = make_rows(arms, strata=strata)
        report = audit_allocation.audit_schedule(
            make_fields(strata=True),
            rows,
            stratum_col="stratum",
            proportion_tolerance=0.1,
        )
        overall = report["overall_within_tolerance"]
        self.assertTrue(overall)
        audit = report["stratum_audit"]
        self.assertEqual(audit["stratum_column"], "stratum")
        self.assertFalse(audit["all_within_tolerance"])
        self.assertAlmostEqual(audit["max_absolute_proportion_deviation"], 1 / 6, places=12)
        by_name = {entry["stratum"]: entry for entry in audit["strata"]}
        self.assertTrue(by_name["siteA"]["within_tolerance"])
        self.assertFalse(by_name["siteB"]["within_tolerance"])
        self.assertEqual(by_name["siteB"]["counts"], {"A": 4, "B": 2})
        self.assertEqual(len(report["flags"]), 1)
        self.assertIn("stratum 'siteB' exceeds proportion tolerance 0.1", report["flags"][0])
        self.assertFalse(report["audit_passed"])

    def test_strata_all_within_tolerance_pass_and_errors_are_reported(self):
        arms = ["A"] * 3 + ["B"] * 3 + ["A"] * 3 + ["B"] * 3
        strata = ["siteA"] * 6 + ["siteB"] * 6
        rows = make_rows(arms, strata=strata)
        report = audit_allocation.audit_schedule(
            make_fields(strata=True), rows, stratum_col="stratum"
        )
        self.assertTrue(report["stratum_audit"]["all_within_tolerance"])
        self.assertTrue(report["audit_passed"])
        with self.assertRaisesRegex(ValueError, "stratum column not found"):
            audit_allocation.audit_schedule(make_fields(), rows, stratum_col="stratum")
        bad = make_rows(["A", "B"], strata=["siteA", ""])
        with self.assertRaisesRegex(ValueError, "row 2: empty 'stratum'"):
            audit_allocation.audit_schedule(make_fields(strata=True), bad, stratum_col="stratum")


class CovariateAuditTests(unittest.TestCase):
    def test_imbalanced_covariate_is_flagged_with_pairwise_smd(self):
        arms = ["A"] * 4 + ["B"] * 4
        values = [1, 2, 3, 4, 5, 6, 7, 8]
        rows = make_rows(arms, covariates={"age": values})
        report = audit_allocation.audit_schedule(
            make_fields(covariates=("age",)), rows, covariates=["age"]
        )
        audit = report["covariate_audit"]
        self.assertEqual(audit["smd_threshold"], 0.10)
        self.assertEqual(len(audit["covariates"]), 1)
        entry = audit["covariates"][0]
        self.assertEqual(entry["covariate"], "age")
        self.assertEqual(entry["missing"], 0)
        pair = entry["pairs"][0]
        self.assertEqual((pair["arm_a"], pair["arm_b"]), ("A", "B"))
        self.assertEqual((pair["n_a"], pair["n_b"]), (4, 4))
        self.assertAlmostEqual(pair["mean_a"], 2.5)
        self.assertAlmostEqual(pair["mean_b"], 6.5)
        expected_smd = -4.0 / math.sqrt(5 / 3)
        self.assertAlmostEqual(pair["smd"], expected_smd, places=12)
        self.assertAlmostEqual(pair["absolute_smd"], abs(expected_smd), places=12)
        self.assertTrue(pair["exceeds_threshold"])
        self.assertFalse(report["audit_passed"])
        self.assertTrue(report["overall_within_tolerance"])
        self.assertEqual(len(report["flags"]), 1)
        self.assertIn("covariate 'age': A vs B |SMD|=3.098 exceeds threshold 0.1", report["flags"][0])
        json.dumps(report, allow_nan=False)

    def test_balanced_covariate_passes_and_custom_threshold_applies(self):
        arms = ["A"] * 4 + ["B"] * 4
        values = [1, 2, 3, 4, 1.1, 2.1, 3.1, 4.1]
        rows = make_rows(arms, covariates={"age": values})
        report = audit_allocation.audit_schedule(
            make_fields(covariates=("age",)),
            rows,
            covariates=["age"],
            smd_threshold=0.1,
        )
        pair = report["covariate_audit"]["covariates"][0]["pairs"][0]
        self.assertAlmostEqual(pair["smd"], -0.1 / math.sqrt(5 / 3), places=12)
        self.assertFalse(pair["exceeds_threshold"])
        self.assertTrue(report["audit_passed"])

        strict = audit_allocation.audit_schedule(
            make_fields(covariates=("age",)),
            rows,
            covariates=["age"],
            smd_threshold=0.05,
        )
        self.assertTrue(strict["covariate_audit"]["covariates"][0]["pairs"][0]["exceeds_threshold"])
        self.assertFalse(strict["audit_passed"])

    def test_missing_values_are_ignored_pairwise_and_counted(self):
        arms = ["A"] * 4 + ["B"] * 4
        values = [1, 2, 3, "", 4, 5, 6, 7]
        rows = make_rows(arms, covariates={"age": values})
        report = audit_allocation.audit_schedule(
            make_fields(covariates=("age",)), rows, covariates=["age"]
        )
        entry = report["covariate_audit"]["covariates"][0]
        self.assertEqual(entry["missing"], 1)
        pair = entry["pairs"][0]
        self.assertEqual((pair["n_a"], pair["n_b"]), (3, 4))
        self.assertAlmostEqual(pair["mean_a"], 2.0)
        self.assertAlmostEqual(pair["mean_b"], 5.5)
        self.assertIsNotNone(pair["smd"])
        json.dumps(report, allow_nan=False)

    def test_insufficient_data_and_zero_variance_cases(self):
        arms = ["A"] * 4 + ["B"] * 4
        insufficient = make_rows(
            arms, covariates={"age": [1, "", "", "", 2, 3, 4, 5]}
        )
        report = audit_allocation.audit_schedule(
            make_fields(covariates=("age",)),
            insufficient,
            covariates=["age"],
        )
        pair = report["covariate_audit"]["covariates"][0]["pairs"][0]
        self.assertEqual(pair["n_a"], 1)
        self.assertIsNone(pair["smd"])
        self.assertIsNone(pair["absolute_smd"])
        self.assertFalse(pair["exceeds_threshold"])
        self.assertIn("need at least 2", pair["note"])
        self.assertTrue(report["audit_passed"])

        same_constant = make_rows(
            arms, covariates={"age": [2, 2, 2, 2, 2, 2, 2, 2]}
        )
        pair = audit_allocation.audit_schedule(
            make_fields(covariates=("age",)),
            same_constant,
            covariates=["age"],
        )["covariate_audit"]["covariates"][0]["pairs"][0]
        self.assertEqual(pair["smd"], 0.0)
        self.assertEqual(pair["absolute_smd"], 0.0)
        self.assertFalse(pair["exceeds_threshold"])
        self.assertEqual(pair["note"], "")

        different_constant = make_rows(
            arms, covariates={"age": [1, 1, 1, 1, 2, 2, 2, 2]}
        )
        report = audit_allocation.audit_schedule(
            make_fields(covariates=("age",)),
            different_constant,
            covariates=["age"],
        )
        pair = report["covariate_audit"]["covariates"][0]["pairs"][0]
        self.assertIsNone(pair["smd"])
        self.assertTrue(pair["exceeds_threshold"])
        self.assertIn("zero pooled variance with different means", pair["note"])
        self.assertFalse(report["audit_passed"])
        self.assertIn("zero pooled variance with different means", report["flags"][0])

    def test_three_arms_produce_all_pairwise_comparisons(self):
        arms = ["A"] * 4 + ["B"] * 4 + ["C"] * 4
        values = [1, 2, 3, 4, 2, 3, 4, 5, 3, 4, 5, 6]
        rows = make_rows(arms, covariates={"age": values})
        report = audit_allocation.audit_schedule(
            make_fields(covariates=("age",)), rows, covariates=["age"]
        )
        pairs = report["covariate_audit"]["covariates"][0]["pairs"]
        self.assertEqual(
            [(pair["arm_a"], pair["arm_b"]) for pair in pairs],
            [("A", "B"), ("A", "C"), ("B", "C")],
        )
        self.assertTrue(all(pair["smd"] is not None for pair in pairs))

    def test_covariate_validation_errors(self):
        arms = ["A"] * 4 + ["B"] * 4
        rows = make_rows(arms, covariates={"age": [1, 2, 3, 4, 5, 6, 7, 8]})
        fields = make_fields(covariates=("age",))
        with self.assertRaisesRegex(ValueError, "row 1: covariate 'age' must be numeric"):
            audit_allocation.audit_schedule(
                fields,
                make_rows(arms, covariates={"age": ["x", 2, 3, 4, 5, 6, 7, 8]}),
                covariates=["age"],
            )
        for bad_value in ("nan", "inf", "-inf"):
            with self.subTest(bad_value=bad_value), self.assertRaisesRegex(ValueError, "must be finite"):
                audit_allocation.audit_schedule(
                    fields,
                    make_rows(arms, covariates={"age": [bad_value, 2, 3, 4, 5, 6, 7, 8]}),
                    covariates=["age"],
                )
        with self.assertRaisesRegex(ValueError, "covariate column not found"):
            audit_allocation.audit_schedule(fields, rows, covariates=["missing"])
        with self.assertRaisesRegex(ValueError, "cannot also be a grouping"):
            audit_allocation.audit_schedule(fields, rows, covariates=["arm"])
        with self.assertRaisesRegex(ValueError, "too large"):
            audit_allocation.audit_schedule(
                fields,
                make_rows(arms, covariates={"age": [1e308, -1e308, 1e308, -1e308, 0, 0, 0, 0]}),
                covariates=["age"],
            )


class CombinedAndCliTests(unittest.TestCase):
    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.temp = Path(self._temporary.name)

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = audit_allocation.main(argv)
        return code, out.getvalue(), err.getvalue()

    def write_balanced_csv(self, name="schedule.csv", delimiter=","):
        arms = ["treatment"] * 4 + ["control"] * 2 + ["treatment"] * 4 + ["control"] * 2
        blocks = ["B1"] * 6 + ["B2"] * 6
        strata = ["siteA"] * 6 + ["siteB"] * 6
        # Treatment ages: 40..54 step 2 (mean 47). Control ages: 44,46,48,50 (mean 47).
        age = [40, 42, 44, 46, 44, 46, 48, 50, 52, 54, 48, 50]
        rows = make_rows(arms, blocks=blocks, strata=strata, covariates={"age": age})
        fields = make_fields(blocks=True, strata=True, covariates=("age",))
        lines = [delimiter.join(fields)]
        lines.extend(delimiter.join(str(row[field]) for field in fields) for row in rows)
        path = self.temp / name
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="")
        return path

    def write_imbalanced_csv(self, name="imbalanced.csv"):
        fields = ["unit_id", "arm", "age"]
        rows = make_rows(
            ["A"] * 5 + ["B"] * 3,
            covariates={"age": [10, 11, 12, 13, 14, 20, 21, 22]},
        )
        lines = [",".join(fields)]
        lines.extend(f"{row['unit_id']},{row['arm']},{row['age']}" for row in rows)
        path = self.temp / name
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="")
        return path

    def test_cli_text_report_passes_on_balanced_schedule(self):
        path = self.write_balanced_csv()
        code, out, err = self.run_cli(
            [
                str(path),
                "--block-col", "block",
                "--stratum-col", "stratum",
                "--unit-col", "unit_id",
                "--covariate", "age",
                "--ratio", "treatment=2,control=1",
            ]
        )
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Allocation audit: 12 rows, 2 arms, ratio control=1, treatment=2", out)
        self.assertIn("Blocks (block): nominal size 6 (inferred); 2 balanced, 0 unbalanced, 0 partial", out)
        self.assertIn("Strata (stratum): max deviation 0.0000 [OK]", out)
        self.assertIn("SMD=0.000 [OK]", out)
        self.assertIn("Flags: none", out)
        self.assertIn("Result: PASS", out)
        out.encode("cp1252")  # console diagnostics must stay legacy-Windows safe

    def test_cli_flags_imbalance_and_writes_json_report(self):
        path = self.write_imbalanced_csv()
        code, out, err = self.run_cli([str(path), "--covariate", "age"])
        self.assertEqual(code, 1)
        self.assertEqual(err, "")
        self.assertIn("[FLAG]", out)
        self.assertIn("Result: FLAGGED IMBALANCE", out)
        self.assertIn("overall arm proportions exceed tolerance", out)
        out.encode("cp1252")

        json_path = self.temp / "report.json"
        code, out, err = self.run_cli(
            [str(path), "--covariate", "age", "--format", "json", "-o", str(json_path)]
        )
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(err, "")
        data = json_path.read_bytes()
        self.assertNotIn(b"\r\n", data)
        self.assertTrue(data.endswith(b"\n"))
        report = json.loads(data.decode("utf-8"))
        self.assertFalse(report["audit_passed"])
        self.assertEqual(report["counts"], {"A": 5, "B": 3})
        self.assertTrue(any("overall arm proportions" in flag for flag in report["flags"]))
        self.assertTrue(any("covariate 'age'" in flag for flag in report["flags"]))
        self.assertTrue(report["covariate_audit"]["covariates"][0]["pairs"][0]["exceeds_threshold"])
        json.dumps(report, allow_nan=False)

    def test_cli_supports_tab_delimiter_and_explicit_ratio(self):
        path = self.write_balanced_csv("schedule.tsv", delimiter="\t")
        code, out, err = self.run_cli(
            [str(path), "--delimiter", "tab", "--ratio", "treatment=2,control=1"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("ratio control=1, treatment=2", out)
        self.assertIn("Result: PASS", out)

    def test_cli_input_errors_exit_two(self):
        balanced = self.write_balanced_csv()
        imbalanced = self.write_imbalanced_csv()
        cases = (
            ([str(self.temp / "missing.csv")], "error: "),
            ([str(balanced), "--ratio", "treatment=0,control=1"], "error: ratio weight"),
            ([str(balanced), "--ratio", "treatment=2"], "error: ratio does not match"),
            ([str(imbalanced), "--block-col", "block"], "error: block column not found"),
            ([str(imbalanced), "--covariate", "missing"], "error: covariate column not found"),
            ([str(balanced), "--proportion-tolerance", "1.5"], "error: proportion_tolerance"),
            ([str(balanced), "--smd-threshold", "-1"], "error: smd_threshold"),
            ([str(imbalanced), "--covariate", "age", "-o", str(self.temp / "no_dir" / "r.json")], "error: could not write"),
        )
        for argv, message in cases:
            with self.subTest(argv=argv):
                code, out, err = self.run_cli(argv)
                self.assertEqual(code, 2)
                self.assertEqual(out, "")
                self.assertIn(message, err)

    def test_cli_reports_non_numeric_covariate_with_row_number(self):
        fields = ["unit_id", "arm", "age"]
        rows = [
            ("1", "A", "10"),
            ("2", "A", "11"),
            ("3", "B", "twelve"),
            ("4", "B", "13"),
        ]
        path = self.temp / "bad_cov.csv"
        path.write_text(
            ",".join(fields) + "\n" + "\n".join(",".join(row) for row in rows) + "\n",
            encoding="utf-8",
            newline="",
        )
        code, out, err = self.run_cli([str(path), "--covariate", "age"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("error: row 3: covariate 'age' must be numeric, got 'twelve'", err)

    def test_cli_help_is_clean(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            with self.assertRaises(SystemExit) as raised:
                audit_allocation.main(["--help"])
        self.assertEqual(raised.exception.code, 0)
        self.assertIn("usage:", out.getvalue().lower())
        self.assertEqual(err.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
