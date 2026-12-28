"""Synthetic, offline regression tests for declared evidence overlap."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "peer-review"
ASSETS = SKILL_ROOT / "assets"
MATRIX = ASSETS / "claim_evidence_matrix_template.csv"
SCRIPT = SKILL_ROOT / "scripts" / "audit_evidence_overlap.py"
sys.path.insert(0, str(SCRIPT.parent))

from _common import ValidationError, read_json
from audit_evidence_overlap import audit
from validate_claim_evidence import load_matrix


class EvidenceOverlapTests(unittest.TestCase):
    def setUp(self):
        self.matrix = load_matrix(MATRIX)
        self.pair = read_json(ASSETS / "evidence_overlap_template.json")
        self.left, self.right = self.pair

    def test_shared_exporter_with_distinct_logs_and_unknown_scorer(self):
        report = audit(self.matrix, self.pair)
        roles = report["sources"]
        self.assertEqual(roles["exporters"]["shared_ids"], ["COMPLETED-ONLY-V1"])
        self.assertEqual(roles["execution_logs"]["status"], "NO_DECLARED_MATCH")
        self.assertEqual(roles["scorers"]["status"], "UNKNOWN")
        self.assertEqual(roles["scorers"]["unknown_for"], ["CHECK-B"])
        self.assertFalse(report["same_evidence_id"])
        self.assertNotIn("Synthetic primary", json.dumps(report))
        self.assertNotIn("LOG-A", json.dumps(report))

    def test_partial_declarations_keep_known_matches_and_unknowns(self):
        self.left["datasets"] = ["Z", "A", None]
        self.right["datasets"] = ["A", "Z", None]
        data = audit(self.matrix, self.pair)["sources"]["datasets"]
        self.assertEqual(data["status"], "SHARED")
        self.assertEqual(data["shared_ids"], ["A", "Z"])
        self.assertEqual(data["unknown_for"], ["CHECK-A", "CHECK-B"])

    def test_two_readers_can_share_evidence_and_a_log(self):
        self.right["evidence_id"] = self.left["evidence_id"]
        self.right["execution_logs"] = ["LOG-A"]
        report = audit(self.matrix, self.pair)
        self.assertTrue(report["same_evidence_id"])
        self.assertEqual(report["sources"]["execution_logs"]["shared_ids"], ["LOG-A"])

    def test_role_scoping_and_no_independence_verdict(self):
        self.right.update(exporters=["SET-A"], scorers=[])
        report = audit(self.matrix, self.pair)
        for role in report["sources"].values():
            self.assertEqual(role["status"], "NO_DECLARED_MATCH")
        self.assertNotIn("independent", report)
        self.assertNotIn("score", report)
        self.assertIn("unverified", report["notice"])

    def test_pair_must_match_one_claim_and_revision(self):
        for change in (
            {"check_id": "CHECK-A"},
            {"claim_id": "CLAIM-SYN-002"},
            {"revision_id": "REV-2"},
            {"evidence_id": "TAB-SYN-001"},
        ):
            with self.subTest(change=change), self.assertRaises(ValidationError):
                audit(self.matrix, [self.left, dict(self.right, **change)])
        self.left["claim_id"] = self.right["claim_id"] = "ABSENT"
        with self.assertRaises(ValidationError):
            audit(self.matrix, self.pair)

    def test_invalid_matrix_blocks_comparison(self):
        self.matrix[0]["alignment_issue"] = "scope"
        with self.assertRaises(ValidationError):
            audit(self.matrix, self.pair)

    def test_exact_pair_and_strict_fields(self):
        for pair in (
            [self.left],
            self.pair + [self.left],
            [self.left, dict(self.right, extra=1)],
        ):
            with self.assertRaises(ValidationError):
                audit(self.matrix, pair)
        del self.right["scorers"]
        with self.assertRaises(ValidationError):
            audit(self.matrix, self.pair)

    def test_source_list_validation(self):
        for invalid in (
            None,
            "A",
            [None, None],
            ["A", "A"],
            ["a/b"],
            [False],
            [f"D{i}" for i in range(101)],
        ):
            with self.subTest(value=invalid), self.assertRaises(ValidationError):
                audit(self.matrix, [self.left, dict(self.right, datasets=invalid)])

    def test_cli_keeps_inputs_and_existing_reports_intact(self):
        with tempfile.TemporaryDirectory() as directory:
            checks = Path(directory) / "checks.json"
            report = Path(directory) / "report.json"
            checks.write_text(json.dumps(self.pair), encoding="utf-8")
            cmd = [sys.executable, str(SCRIPT), str(MATRIX), str(checks), "-o"]
            for target, flags, code in (
                (report, [], 0),
                (report, [], 2),
                (checks, ["--force"], 2),
            ):
                run = subprocess.run(
                    [*cmd, str(target), *flags],
                    capture_output=True,
                    check=False,
                    timeout=10,
                )
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertEqual(run.stdout, b"")
            self.assertEqual(read_json(checks), self.pair)
            self.assertEqual(read_json(report), audit(self.matrix, self.pair))
