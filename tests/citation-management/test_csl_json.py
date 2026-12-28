"""Tests for the BibTeX to CSL-JSON converter (offline, standard library only)."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "citation-management"
SCRIPTS = SKILL_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import bibtex_to_csl_json as csl  # noqa: E402
from _common import parse_bibtex  # noqa: E402

BIBLIOGRAPHY = r'''
@article{jumper2021,
  author = {Jumper, John and Evans, Richard and {World Health Organization}},
  title = {Highly accurate prediction with {AlphaFold} and M{\"u}ller},
  journal = {Nature},
  year = {2021},
  month = aug,
  day = {15},
  volume = {596},
  number = {7873},
  pages = {583-589},
  doi = {https://doi.org/10.1038/s41586-021-03819-2},
  url = {\url{https://example.org/a~b}},
  keywords = {protein folding; {AlphaFold}},
  abstract = {An {abstract} with 50\% gain.}
}

@inproceedings{vaswani2017,
  author = {Vaswani, Ashish and Shazeer, Noam and others},
  title = {Attention Is All You Need},
  booktitle = {NeurIPS},
  year = {2017},
  pages = {pp. 5998--6008},
  publisher = {Curran Associates},
  address = {Red Hook, NY}
}

@book{knuth1997,
  author = {Knuth, Donald E.},
  editor = {Smith, Jane},
  translator = {Doe, John},
  title = {The Art of Computer Programming},
  publisher = {Addison-Wesley},
  year = {1997},
  edition = {3},
  series = {Computer Science},
  number = {1},
  isbn = {978-0-201-89683-1},
  issn = {1234-5678}
}

@phdthesis{doe2020,
  author = {Doe, Jane},
  title = {A Thesis},
  school = {MIT},
  year = {2020},
  type = {PhD dissertation},
  doi = {doi:10.1000/xyz}
}

@techreport{lee2019,
  author = {Lee, Ann},
  title = {A Report},
  institution = {NIST},
  number = {1234},
  year = {2019}
}

@misc{web2024,
  author = {{Example \& Co}},
  title = {A Web Page},
  howpublished = {https://example.org/page},
  year = {2024},
  note = {Accessed 2024}
}

@unpublished{draft2025,
  author = {van der Waals, Johannes},
  title = {Unpublished {Manuscript}},
  year = {in press},
  note = {In preparation}
}

@misc{minimal,
  title = {Only a title}
}
'''


class CleanLatexTests(unittest.TestCase):
    def test_accents_specials_escaped_punctuation_braces_and_dashes(self):
        self.assertEqual(
            csl.clean_latex(r"Strae \& M{\"u}ller --- 50\% -- test~case"),
            "Strae & Müller — 50% – test case",
        )
        self.assertEqual(csl.clean_latex(r"Stra\ss e \& M{\"o}ller"), "Straße & Möller")
        self.assertEqual(
            csl.clean_latex(r"M\'emoire na\c{c}ao \v{s}ek \~n \^u \r{a} \H{o} \u{g} \k{a} \=a \.z"),
            "Mémoire naçao šek ñ û å ő ğ ą ā ż",
        )
        self.assertEqual(csl.clean_latex(r"\ae\AE\oe\OE\o\O\l\L\aa\AA"), "æÆœŒøØłŁåÅ")
        self.assertEqual(csl.clean_latex(r"literal \{braces\} stay"), "literal {braces} stay")
        self.assertEqual(
            csl.clean_latex(r"a \textendash{} b \textemdash{} c \textasciitilde{} d"),
            "a – b — c ~ d",
        )
        self.assertEqual(csl.clean_latex("  many \n  spaces\t and  braces {here}  "), "many spaces and braces here")
        self.assertEqual(csl.clean_latex(""), "")

    def test_clean_latex_rejects_non_strings(self):
        with self.assertRaises(ValueError):
            csl.clean_latex(None)  # type: ignore[arg-type]


class NameParsingTests(unittest.TestCase):
    def test_comma_and_natural_order_names(self):
        self.assertEqual(csl.parse_names("Jumper, John"), [{"family": "Jumper", "given": "John"}])
        self.assertEqual(
            csl.parse_names("Jumper, Jr., John"),
            [{"family": "Jumper", "given": "John", "suffix": "Jr."}],
        )
        self.assertEqual(csl.parse_names("John Jumper"), [{"family": "Jumper", "given": "John"}])
        self.assertEqual(csl.parse_names("Jean-Luc Picard"), [{"family": "Picard", "given": "Jean-Luc"}])
        self.assertEqual(csl.parse_names("Plato"), [{"family": "Plato"}])
        self.assertEqual(csl.parse_names("  de Gaulle, Charles  "), [{"family": "de Gaulle", "given": "Charles"}])

    def test_von_particles_stay_with_family_name(self):
        self.assertEqual(
            csl.parse_names("Ludwig van Beethoven"),
            [{"family": "van Beethoven", "given": "Ludwig"}],
        )
        self.assertEqual(
            csl.parse_names("John van der Waals"),
            [{"family": "van der Waals", "given": "John"}],
        )
        self.assertEqual(
            csl.parse_names("van der Waals, Johannes"),
            [{"family": "van der Waals", "given": "Johannes"}],
        )
        self.assertEqual(
            csl.parse_names("Charles Louis Xavier Joseph de la Vallée Poussin"),
            [{"family": "de la Vallée Poussin", "given": "Charles Louis Xavier Joseph"}],
        )

    def test_corporate_names_braces_and_others_marker(self):
        self.assertEqual(
            csl.parse_names("Vaswani, Ashish and Shazeer, Noam and others"),
            [{"family": "Vaswani", "given": "Ashish"}, {"family": "Shazeer", "given": "Noam"}],
        )
        self.assertEqual(csl.parse_names("others"), [])
        self.assertEqual(
            csl.parse_names("{World Health Organization} and {Barnes and Noble}"),
            [{"literal": "World Health Organization"}, {"literal": "Barnes and Noble"}],
        )
        self.assertEqual(csl.parse_names("{Foo, Bar}"), [{"literal": "Foo, Bar"}])
        self.assertEqual(
            csl.parse_names(r"M{\"u}ller, J{\"o}rg and {Research and Development Team}"),
            [{"family": "Müller", "given": "Jörg"}, {"literal": "Research and Development Team"}],
        )
        self.assertEqual(csl.parse_names("   "), [])
        self.assertEqual(csl.parse_names(""), [])


class DateAndIdentifierTests(unittest.TestCase):
    def test_parse_issued_handles_month_names_numbers_days_and_invalid_values(self):
        self.assertEqual(csl.parse_issued("2021"), {"date-parts": [[2021]]})
        self.assertEqual(csl.parse_issued("2021", "aug", "15"), {"date-parts": [[2021, 8, 15]]})
        self.assertEqual(csl.parse_issued("2021", "August"), {"date-parts": [[2021, 8]]})
        self.assertEqual(csl.parse_issued("2021", "Sept"), {"date-parts": [[2021, 9]]})
        self.assertEqual(csl.parse_issued("2021", "12"), {"date-parts": [[2021, 12]]})
        self.assertEqual(csl.parse_issued("2021", "jan."), {"date-parts": [[2021, 1]]})
        self.assertEqual(csl.parse_issued("2021", "summer", "15"), {"date-parts": [[2021]]})
        self.assertEqual(csl.parse_issued("2021", "mar", "32"), {"date-parts": [[2021, 3]]})
        self.assertEqual(csl.parse_issued("2021", "13"), {"date-parts": [[2021]]})
        self.assertEqual(csl.parse_issued("2021a"), {"date-parts": [[2021]]})
        self.assertEqual(csl.parse_issued("in press", "jan", "1"), None)
        self.assertIsNone(csl.parse_issued(None))
        self.assertEqual(csl.parse_issued("1999", "feb", "0"), {"date-parts": [[1999, 2]]})

    def test_normalize_doi_strips_resolvers_prefixes_and_wrappers(self):
        self.assertEqual(csl.normalize_doi("https://doi.org/10.1038/abc"), "10.1038/abc")
        self.assertEqual(csl.normalize_doi("http://dx.doi.org/10.1038/abc"), "10.1038/abc")
        self.assertEqual(csl.normalize_doi("doi:10.1038/abc"), "10.1038/abc")
        self.assertEqual(csl.normalize_doi("DOI: 10.1038/abc"), "10.1038/abc")
        self.assertEqual(csl.normalize_doi(r"\url{https://doi.org/10.1038/abc}"), "10.1038/abc")
        self.assertEqual(csl.normalize_doi("{10.1038/abc}"), "10.1038/abc")
        self.assertIsNone(csl.normalize_doi(""))
        self.assertIsNone(csl.normalize_doi("  "))
        self.assertIsNone(csl.normalize_doi(None))


class EntryConversionTests(unittest.TestCase):
    def setUp(self):
        self.items = {
            item["id"]: item for item in csl.convert_entries(parse_bibtex(BIBLIOGRAPHY))
        }

    def test_all_entries_and_duplicate_key_rejection(self):
        entries = parse_bibtex(BIBLIOGRAPHY)
        self.assertEqual(len(entries), 8)
        items = csl.convert_entries(entries)
        self.assertEqual([item["id"] for item in items], [entry["key"] for entry in entries])
        with self.assertRaisesRegex(ValueError, "duplicate citation key: jumper2021"):
            csl.convert_entries(entries[:1] + entries[:1])

    def test_article_maps_to_article_journal_with_names_date_and_identifiers(self):
        self.assertEqual(
            self.items["jumper2021"],
            {
                "id": "jumper2021",
                "type": "article-journal",
                "title": "Highly accurate prediction with AlphaFold and Müller",
                "author": [
                    {"family": "Jumper", "given": "John"},
                    {"family": "Evans", "given": "Richard"},
                    {"literal": "World Health Organization"},
                ],
                "container-title": "Nature",
                "volume": "596",
                "issue": "7873",
                "page": "583-589",
                "DOI": "10.1038/s41586-021-03819-2",
                "URL": "https://example.org/a~b",
                "keyword": "protein folding; AlphaFold",
                "abstract": "An abstract with 50% gain.",
                "issued": {"date-parts": [[2021, 8, 15]]},
            },
        )

    def test_inproceedings_drops_others_and_normalizes_page_range(self):
        self.assertEqual(
            self.items["vaswani2017"],
            {
                "id": "vaswani2017",
                "type": "paper-conference",
                "title": "Attention Is All You Need",
                "author": [
                    {"family": "Vaswani", "given": "Ashish"},
                    {"family": "Shazeer", "given": "Noam"},
                ],
                "container-title": "NeurIPS",
                "page": "5998-6008",
                "publisher": "Curran Associates",
                "publisher-place": "Red Hook, NY",
                "issued": {"date-parts": [[2017]]},
            },
        )

    def test_book_roles_series_number_and_identifiers(self):
        self.assertEqual(
            self.items["knuth1997"],
            {
                "id": "knuth1997",
                "type": "book",
                "title": "The Art of Computer Programming",
                "author": [{"family": "Knuth", "given": "Donald E."}],
                "editor": [{"family": "Smith", "given": "Jane"}],
                "translator": [{"family": "Doe", "given": "John"}],
                "publisher": "Addison-Wesley",
                "edition": "3",
                "collection-title": "Computer Science",
                "collection-number": "1",
                "ISBN": "978-0-201-89683-1",
                "ISSN": "1234-5678",
                "issued": {"date-parts": [[1997]]},
            },
        )

    def test_thesis_and_report_use_school_or_institution(self):
        self.assertEqual(
            self.items["doe2020"],
            {
                "id": "doe2020",
                "type": "thesis",
                "title": "A Thesis",
                "author": [{"family": "Doe", "given": "Jane"}],
                "publisher": "MIT",
                "genre": "PhD dissertation",
                "DOI": "10.1000/xyz",
                "issued": {"date-parts": [[2020]]},
            },
        )
        self.assertEqual(
            self.items["lee2019"],
            {
                "id": "lee2019",
                "type": "report",
                "title": "A Report",
                "author": [{"family": "Lee", "given": "Ann"}],
                "publisher": "NIST",
                "number": "1234",
                "issued": {"date-parts": [[2019]]},
            },
        )

    def test_misc_url_howpublished_and_unpublished_year(self):
        self.assertEqual(
            self.items["web2024"],
            {
                "id": "web2024",
                "type": "document",
                "title": "A Web Page",
                "author": [{"literal": "Example & Co"}],
                "URL": "https://example.org/page",
                "note": "Accessed 2024",
                "issued": {"date-parts": [[2024]]},
            },
        )
        self.assertEqual(
            self.items["draft2025"],
            {
                "id": "draft2025",
                "type": "manuscript",
                "title": "Unpublished Manuscript",
                "author": [{"family": "van der Waals", "given": "Johannes"}],
                "note": "In preparation",
            },
        )
        self.assertEqual(
            self.items["minimal"],
            {"id": "minimal", "type": "document", "title": "Only a title"},
        )

    def test_type_map_and_unknown_type_fallback(self):
        expected_types = {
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
            "software": "document",
        }
        for bib_type, expected in expected_types.items():
            with self.subTest(bib_type=bib_type):
                entry = parse_bibtex(f"@{bib_type}{{k, title = {{T}}}}")[0]
                self.assertEqual(csl.convert_entry(entry)["type"], expected)

    def test_book_with_series_uses_collection_number_and_report_organization_fallback(self):
        entries = parse_bibtex(
            r"""
            @book{series_only,
              title = {No Series Number},
              series = {Lecture Notes},
              number = {7},
              publisher = {Press}
            }
            @inproceedings{org_only,
              title = {Org Paper},
              booktitle = {Proceedings},
              organization = {ACM},
              year = {2020}
            }
            @misc{non_url_howpublished,
              title = {How Published Note},
              howpublished = {Available from the author},
              year = {2024},
              month = {mar}
            }
            """
        )
        items = {item["id"]: item for item in csl.convert_entries(entries)}
        self.assertEqual(items["series_only"]["collection-title"], "Lecture Notes")
        self.assertEqual(items["series_only"]["collection-number"], "7")
        self.assertNotIn("number", items["series_only"])
        self.assertEqual(items["org_only"]["publisher"], "ACM")
        self.assertEqual(items["org_only"]["type"], "paper-conference")
        self.assertEqual(items["non_url_howpublished"]["note"], "Available from the author")
        self.assertEqual(items["non_url_howpublished"]["issued"], {"date-parts": [[2024, 3]]})

    def test_missing_key_and_empty_fields_are_handled(self):
        with self.assertRaisesRegex(ValueError, "empty citation key"):
            csl.convert_entry({"type": "article", "key": "  ", "fields": {}})
        entry = parse_bibtex("@article{noyear, title = {A}, year = {n.d.}}")[0]
        item = csl.convert_entry(entry)
        self.assertNotIn("issued", item)
        self.assertEqual(item["title"], "A")


class CliTests(unittest.TestCase):
    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.temp = Path(self._temporary.name)

    def write_bib(self, content=BIBLIOGRAPHY, name="refs.bib"):
        path = self.temp / name
        path.write_text(content, encoding="utf-8", newline="\n")
        return path

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = csl.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_cli_prints_csl_json_to_stdout(self):
        path = self.write_bib()
        code, out, err = self.run_cli([str(path)])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        parsed = json.loads(out)
        self.assertEqual([item["id"] for item in parsed], [
            "jumper2021", "vaswani2017", "knuth1997", "doe2020",
            "lee2019", "web2024", "draft2025", "minimal",
        ])
        self.assertEqual(parsed[0]["title"], "Highly accurate prediction with AlphaFold and Müller")
        self.assertTrue(out.endswith("\n"))

    def test_cli_writes_indented_and_compact_files(self):
        path = self.write_bib()
        target = self.temp / "refs.json"
        code, out, err = self.run_cli([str(path), "-o", str(target), "--indent", "4"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "")
        self.assertEqual(err, "")
        data = target.read_bytes()
        self.assertNotIn(b"\r\n", data)
        self.assertIn(b'\n        "id": "jumper2021"', data)
        self.assertEqual(json.loads(data.decode("utf-8"))[0]["id"], "jumper2021")
        decoded = json.loads(target.read_text(encoding="utf-8"))
        expected = csl.convert_entries(parse_bibtex(BIBLIOGRAPHY))
        self.assertEqual(decoded, expected)

        compact = self.temp / "compact.json"
        code, out, err = self.run_cli([str(path), "-o", str(compact), "--indent", "0"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "")
        self.assertEqual(err, "")
        text = compact.read_text(encoding="utf-8")
        self.assertEqual(len(text.splitlines()), 1)
        self.assertNotIn(": ", text)
        self.assertEqual(json.loads(text), expected)

    def test_cli_errors_exit_nonzero(self):
        empty = self.write_bib("% just a comment\n", "empty.bib")
        code, out, err = self.run_cli([str(empty)])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("error: no BibTeX entries found", err)

        duplicate = self.write_bib(
            "@misc{a, title = {One}}\n@misc{a, title = {Two}}\n", "dupes.bib"
        )
        code, out, err = self.run_cli([str(duplicate)])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("error: duplicate citation key: a", err)

        code, out, err = self.run_cli([str(self.temp / "missing.bib")])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("error: ", err)

        good = self.write_bib()
        code, out, err = self.run_cli(
            [str(good), "-o", str(self.temp / "no_dir" / "out.json")]
        )
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("error: could not write", err)

    def test_cli_rejects_bad_indent_through_argparse(self):
        path = self.write_bib()
        for indent in ("-1", "17"):
            with self.subTest(indent=indent):
                out, err = io.StringIO(), io.StringIO()
                with redirect_stdout(out), redirect_stderr(err):
                    with self.assertRaises(SystemExit) as raised:
                        csl.main([str(path), "--indent", indent])
                self.assertEqual(raised.exception.code, 2)
                self.assertIn("--indent must be between 0 and 16", err.getvalue())
                self.assertEqual(out.getvalue(), "")

    def test_subprocess_stdout_is_utf8_json(self):
        path = self.write_bib()
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "bibtex_to_csl_json.py"), str(path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            cwd=self.temp,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        parsed = json.loads(result.stdout)
        self.assertEqual(
            parsed[0]["title"], "Highly accurate prediction with AlphaFold and Müller"
        )
        self.assertIn("Müller", result.stdout)


if __name__ == "__main__":
    unittest.main()
