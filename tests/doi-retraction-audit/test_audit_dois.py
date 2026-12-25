"""Offline unit tests for the doi-retraction-audit skill script."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = (
    Path(__file__).resolve().parents[2]
    / "skills"
    / "doi-retraction-audit"
    / "scripts"
    / "audit_dois.py"
)

SPEC = importlib.util.spec_from_file_location("audit_dois", SCRIPT_PATH)
assert SPEC and SPEC.loader
audit_dois = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_dois)


class AuditDoisTests(unittest.TestCase):
    def test_extract_skips_code_fences_and_ignore_lines(self) -> None:
        md = (
            "Real citation: https://doi.org/10.1038/nature12373.\n"
            "Ignored: 10.1000/ignored-demo <!-- verify-citations: ignore -->\n"
            "```bibtex\n"
            "doi = {10.1000/in-code-fence}\n"
            "```\n"
        )
        self.assertEqual(audit_dois.extract_dois(md), ["10.1038/nature12373"])

    def test_retraction_and_drift_verdicts(self) -> None:
        mock = {
            "10.1000/valid": {
                "crossref": {
                    "message": {
                        "title": ["Valid Study"],
                        "issued": {"date-parts": [[2024]]},
                        "author": [{"family": "Smith"}],
                    }
                },
                "openalex": {"is_retracted": False, "publication_year": 2024},
            },
            "10.1000/retracted": {
                "crossref": {
                    "message": {
                        "title": ["Retracted Study"],
                        "relation": {"is-retracted-by": [{"id": "10.1000/notice"}]},
                    }
                },
                "openalex": {"is_retracted": True},
            },
            "10.1000/drift": {
                "crossref": {
                    "message": {
                        "title": ["Drifted Study"],
                        "issued": {"date-parts": [[2020]]},
                        "author": [{"family": "Jones"}],
                    }
                },
                "openalex": {"is_retracted": False},
            },
        }
        r_ok = audit_dois.audit_doi("10.1000/valid", {"year": 2024, "first_author": "Smith"}, "test", mock)
        self.assertEqual(r_ok["status"], "VERIFIED")

        r_ret = audit_dois.audit_doi("10.1000/retracted", None, "test", mock)
        self.assertEqual(r_ret["status"], "RETRACTED")

        r_drift = audit_dois.audit_doi("10.1000/drift", {"year": 2025, "first_author": "Doe"}, "test", mock)
        self.assertEqual(r_drift["status"], "METADATA_MISMATCH")
        self.assertEqual(len(r_drift["issues"]), 2)

        r_404 = audit_dois.audit_doi("10.1000/missing", None, "test", mock)
        self.assertEqual(r_404["status"], "NOT_FOUND")

    def test_cli_exit_codes_with_mock_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bib = tmp_path / "refs.bib"
            bib.write_text(
                "@article{ok2024,\n  author = {Smith, Alice},\n  year = {2024},\n  doi = {10.1000/valid}\n}\n",
                encoding="utf-8",
            )
            mock_file = tmp_path / "mock.json"
            mock_file.write_text(
                json.dumps(
                    {
                        "10.1000/valid": {
                            "crossref": {
                                "message": {
                                    "title": ["Valid Study"],
                                    "issued": {"date-parts": [[2024]]},
                                    "author": [{"family": "Smith"}],
                                }
                            },
                            "openalex": {"is_retracted": False},
                        }
                    }
                ),
                encoding="utf-8",
            )
            rc = audit_dois.main([str(bib), "--mock-file", str(mock_file), "--json"])
            self.assertEqual(rc, 0)


    def test_mixed_fences_partial_outage_and_compound_surnames(self) -> None:
        md = (
            "```markdown\n"
            "~~~\n"
            "10.1000/inside-backtick-with-tildes\n"
            "```\n"
            "Real prose citation: 10.1038/nature12373\n"
            "~~~\n"
            "10.1000/inside-tilde-fence\n"
            "~~~\n"
            "> ```\n"
            "> 10.1000/inside-blockquoted-fence\n"
            "> ```\n"
        )
        self.assertEqual(audit_dois.extract_dois(md), ["10.1038/nature12373"])

        mock = {
            "10.1000/partial": {
                "crossref_status": 200,
                "crossref": {"message": {"title": ["Partial"], "issued": {"date-parts": [[2024]]}}},
                "openalex_status": 429,
                "openalex": None,
            },
            "10.1000/compound": {
                "crossref_status": 404,
                "crossref": None,
                "openalex_status": 200,
                "openalex": {
                    "is_retracted": False,
                    "publication_year": 2023,
                    "authorships": [{"author": {"display_name": "P. De Santis"}}],
                },
            },
            "10.1000/substring": {
                "crossref_status": 404,
                "crossref": None,
                "openalex_status": 200,
                "openalex": {
                    "is_retracted": False,
                    "publication_year": 2023,
                    "authorships": [{"author": {"display_name": "Xin Liu"}}],
                },
            },
        }
        r_partial = audit_dois.audit_doi("10.1000/partial", None, "test", mock)
        self.assertEqual(r_partial["status"], "NETWORK_ERROR")

        r_compound = audit_dois.audit_doi(
            "10.1000/compound", {"year": 2023, "first_author": "De Santis"}, "test", mock
        )
        self.assertEqual(r_compound["status"], "VERIFIED")

        r_sub = audit_dois.audit_doi(
            "10.1000/substring", {"year": 2023, "first_author": "Li"}, "test", mock
        )
        self.assertEqual(r_sub["status"], "METADATA_MISMATCH")


if __name__ == "__main__":
    unittest.main()
