"""Tests for the GTF/GFF3 to BED12 converter."""

from __future__ import annotations

import importlib.util
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "genomic-coordinates"
SCRIPTS_DIR = SKILL_ROOT / "scripts"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _load_script(name: str):
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


gtf_to_bed12 = _load_script("gtf_to_bed12")

GTF_LINES = [
    "chr1\t1000\t1500\ttx_plus\t0\t+\t1050\t1460\t0\t3\t100,100,100\t0,200,400",
    "chr2\t2000\t3200\ttx_minus\t0\t-\t2020\t3180\t0\t2\t100,200\t0,1000",
    "chr3\t499\t600\ttx_nc\t0\t+\t499\t600\t0\t1\t101\t0",
]
GFF3_LINES = [
    "chr1\t1000\t1300\ttxA\t0\t+\t1050\t1300\t0\t2\t100,100\t0,200",
    "chr1\t1000\t1500\ttxB\t0\t+\t1050\t1100\t0\t2\t100,100\t0,400",
]


def exon_line(
    chrom="chr1",
    feature="exon",
    start=1,
    end=10,
    strand="+",
    attributes='gene_id "g"; transcript_id "t";',
):
    return f"{chrom}\tsrc\t{feature}\t{start}\t{end}\t.\t{strand}\t.\t{attributes}"


class AttributeParsingTests(unittest.TestCase):
    def test_gtf_attributes_handle_quotes_escapes_and_equals(self):
        parsed = gtf_to_bed12.parse_attributes(
            'gene_id "G1"; transcript_id "tx1"; note "a=b \\"quoted\\" \\\\ end";',
            "gtf",
        )
        self.assertEqual(parsed["gene_id"], "G1")
        self.assertEqual(parsed["transcript_id"], "tx1")
        self.assertEqual(parsed["note"], 'a=b "quoted" \\ end')

    def test_gff3_attributes_percent_decode_and_split_on_first_equals(self):
        parsed = gtf_to_bed12.parse_attributes(
            "ID=tx%2D1;Parent=txA,txB;Note=hello%20world%3D1;", "gff3"
        )
        self.assertEqual(parsed["ID"], "tx-1")
        self.assertEqual(parsed["Parent"], "txA,txB")
        self.assertEqual(parsed["Note"], "hello world=1")

    def test_empty_and_dot_attribute_columns_return_empty_mapping(self):
        for flavor in ("gtf", "gff3"):
            self.assertEqual(gtf_to_bed12.parse_attributes(".", flavor), {})
            self.assertEqual(gtf_to_bed12.parse_attributes("", flavor), {})

    def test_malformed_gff3_or_unknown_flavor_is_rejected(self):
        for text in ("ID=tx1;broken", "=value", "ID=tx1;"):
            if text == "ID=tx1;":
                self.assertEqual(
                    gtf_to_bed12.parse_attributes(text, "gff3"), {"ID": "tx1"}
                )
                continue
            with self.subTest(text=text), self.assertRaises(ValueError):
                gtf_to_bed12.parse_attributes(text, "gff3")
        with self.assertRaises(ValueError):
            gtf_to_bed12.parse_attributes("ID=tx1", "genbank")


class GtfConversionTests(unittest.TestCase):
    def setUp(self):
        self.text = (FIXTURES / "models.gtf").read_text(encoding="utf-8")

    def test_gtf_fixture_parses_transcripts_in_sorted_id_order(self):
        models, skipped = gtf_to_bed12.parse_annotation(self.text)
        self.assertEqual(skipped, 0)
        self.assertEqual(
            [model.transcript_id for model in models],
            ["tx_minus", "tx_nc", "tx_plus"],
        )
        by_id = {model.transcript_id: model for model in models}
        self.assertEqual(len(by_id["tx_plus"].exons), 3)
        self.assertEqual(len(by_id["tx_plus"].cds), 3)
        self.assertEqual(by_id["tx_nc"].cds, [])
        self.assertEqual(by_id["tx_minus"].strand, "-")

    def test_gtf_fixture_converts_to_expected_bed12_rows(self):
        lines, skipped = gtf_to_bed12.convert(self.text)
        self.assertEqual(skipped, 0)
        self.assertEqual(lines, GTF_LINES)
        for line in lines:
            self.assertEqual(len(line.split("\t")), 12)

    def test_bed12_fields_match_the_explicit_coordinate_rules(self):
        models, _ = gtf_to_bed12.parse_annotation(self.text)
        by_id = {model.transcript_id: model for model in models}

        plus = gtf_to_bed12.to_bed12(by_id["tx_plus"])
        self.assertEqual(
            plus,
            [
                "chr1", "1000", "1500", "tx_plus", "0", "+",
                "1050", "1460", "0", "3", "100,100,100", "0,200,400",
            ],
        )

        # Minus-strand blocks stay in ascending genomic order; the thick span is
        # still the genomic min/max of the CDS rows.
        minus = gtf_to_bed12.to_bed12(by_id["tx_minus"])
        self.assertEqual(
            minus,
            [
                "chr2", "2000", "3200", "tx_minus", "0", "-",
                "2020", "3180", "0", "2", "100,200", "0,1000",
            ],
        )
        block_starts = [int(value) for value in minus[11].split(",")]
        block_sizes = [int(value) for value in minus[10].split(",")]
        self.assertEqual(block_starts[0], 0)
        self.assertEqual(
            [(int(minus[1]) + start, int(minus[1]) + start + size)
             for start, size in zip(block_starts, block_sizes)],
            [(2000, 2100), (3000, 3200)],
        )

        noncoding = gtf_to_bed12.to_bed12(by_id["tx_nc"])
        self.assertEqual(noncoding[6], noncoding[1])
        self.assertEqual(noncoding[7], noncoding[2])

    def test_transcript_filter_is_exclusive_and_reports_missing_ids(self):
        lines, _ = gtf_to_bed12.convert(self.text, transcript_ids=["tx_nc"])
        self.assertEqual(lines, [GTF_LINES[2]])
        lines, _ = gtf_to_bed12.convert(
            self.text, transcript_ids=["tx_nc", "tx_plus", "tx_nc"]
        )
        self.assertEqual(lines, [GTF_LINES[0], GTF_LINES[2]])
        with self.assertRaisesRegex(ValueError, "nope, absent"):
            gtf_to_bed12.convert(self.text, transcript_ids=["nope", "absent"])

    def test_exclude_noncoding_drops_non_coding_models_after_validation(self):
        lines, _ = gtf_to_bed12.convert(self.text, exclude_noncoding=True)
        self.assertEqual(lines, GTF_LINES[:2])
        with self.assertRaisesRegex(ValueError, "nope"):
            gtf_to_bed12.convert(
                self.text, transcript_ids=["nope"], exclude_noncoding=True
            )

    def test_exclude_noncoding_can_leave_an_empty_result(self):
        lines, _ = gtf_to_bed12.convert(
            self.text, transcript_ids=["tx_nc"], exclude_noncoding=True
        )
        self.assertEqual(lines, [])

    def test_unsorted_input_exons_and_dotted_strand_are_handled(self):
        text = "\n".join(
            [
                exon_line(start=101, end=150, strand=".", attributes='transcript_id "tx";'),
                exon_line(start=11, end=30, strand=".", attributes='transcript_id "tx";'),
            ]
        )
        lines, _ = gtf_to_bed12.convert(text)
        self.assertEqual(
            lines,
            ["chr1\t10\t150\ttx\t0\t.\t10\t150\t0\t2\t20,50\t0,90"],
        )

    def test_fasta_directive_stops_annotation_parsing(self):
        text = "\n".join(
            [
                exon_line(start=11, end=20, attributes='transcript_id "tx";'),
                "##FASTA",
                exon_line(start=101, end=150, attributes='transcript_id "tx";'),
            ]
        )
        lines, _ = gtf_to_bed12.convert(text)
        self.assertEqual(lines, ["chr1\t10\t20\ttx\t0\t+\t10\t20\t0\t1\t10\t0"])


class Gff3ConversionTests(unittest.TestCase):
    def setUp(self):
        self.text = (FIXTURES / "models.gff3").read_text(encoding="utf-8")

    def test_gff3_fixture_converts_shared_exon_to_both_transcripts(self):
        models, skipped = gtf_to_bed12.parse_annotation(self.text)
        self.assertEqual(skipped, 0)
        self.assertEqual([model.transcript_id for model in models], ["txA", "txB"])
        lines, skipped = gtf_to_bed12.convert(self.text)
        self.assertEqual(skipped, 0)
        self.assertEqual(lines, GFF3_LINES)

    def test_percent_encoded_parent_ids_are_decoded(self):
        attributes = "Parent=tx%2D1"
        text = "\n".join(
            [
                exon_line(start=1, end=10, attributes=attributes),
                exon_line(feature="CDS", start=4, end=10, attributes=attributes),
            ]
        )
        lines, _ = gtf_to_bed12.convert(text)
        self.assertEqual(
            lines, ["chr1\t0\t10\ttx-1\t0\t+\t3\t10\t0\t1\t10\t0"]
        )

    def test_rows_without_parent_are_counted_and_skipped(self):
        text = "\n".join(
            [
                exon_line(attributes="ID=orphan"),
                exon_line(start=21, end=30, attributes="Parent=tx1"),
            ]
        )
        lines, skipped = gtf_to_bed12.convert(text)
        self.assertEqual(skipped, 1)
        self.assertEqual(lines, ["chr1\t20\t30\ttx1\t0\t+\t20\t30\t0\t1\t10\t0"])

    def test_gtf_rows_without_transcript_id_are_counted_and_skipped(self):
        text = "\n".join(
            [
                exon_line(attributes='gene_id "g";'),
                exon_line(start=21, end=30, attributes='gene_id "g"; transcript_id "tx1";'),
            ]
        )
        lines, skipped = gtf_to_bed12.convert(text)
        self.assertEqual(skipped, 1)
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0].split("\t")[3], "tx1")


class ValidationTests(unittest.TestCase):
    def test_cds_only_transcript_without_exons_is_rejected(self):
        text = exon_line(feature="CDS", start=11, end=20, attributes='transcript_id "t";')
        with self.assertRaisesRegex(ValueError, "no exon features"):
            gtf_to_bed12.convert(text)

    def test_overlapping_or_duplicate_exons_are_rejected(self):
        overlapping = "\n".join(
            [
                exon_line(start=11, end=30, attributes='transcript_id "t";'),
                exon_line(start=30, end=40, attributes='transcript_id "t";'),
            ]
        )
        with self.assertRaisesRegex(ValueError, "overlapping or duplicate exons"):
            gtf_to_bed12.convert(overlapping)
        duplicate = "\n".join(
            [
                exon_line(start=11, end=30, attributes='transcript_id "t";'),
                exon_line(start=11, end=30, attributes='transcript_id "t";'),
            ]
        )
        with self.assertRaisesRegex(ValueError, "overlapping or duplicate exons"):
            gtf_to_bed12.convert(duplicate)

    def test_cds_must_be_contained_within_one_exon(self):
        outside = "\n".join(
            [
                exon_line(start=11, end=30, attributes='transcript_id "t";'),
                exon_line(feature="CDS", start=25, end=40, attributes='transcript_id "t";'),
            ]
        )
        with self.assertRaisesRegex(ValueError, "not contained within an exon"):
            gtf_to_bed12.convert(outside)
        across_intron = "\n".join(
            [
                exon_line(start=1, end=10, attributes='transcript_id "t";'),
                exon_line(start=31, end=40, attributes='transcript_id "t";'),
                exon_line(feature="CDS", start=5, end=35, attributes='transcript_id "t";'),
            ]
        )
        with self.assertRaisesRegex(ValueError, "not contained within an exon"):
            gtf_to_bed12.convert(across_intron)

    def test_inconsistent_contig_or_strand_for_one_transcript_is_rejected(self):
        contigs = "\n".join(
            [
                exon_line(chrom="chr1", start=1, end=10, attributes='transcript_id "t";'),
                exon_line(chrom="chr2", start=21, end=30, attributes='transcript_id "t";'),
            ]
        )
        with self.assertRaisesRegex(ValueError, "multiple contigs"):
            gtf_to_bed12.convert(contigs)
        strands = "\n".join(
            [
                exon_line(start=1, end=10, strand="+", attributes='transcript_id "t";'),
                exon_line(start=21, end=30, strand="-", attributes='transcript_id "t";'),
            ]
        )
        with self.assertRaisesRegex(ValueError, "inconsistent strand"):
            gtf_to_bed12.convert(strands)

    def test_malformed_rows_report_the_line_number(self):
        cases = (
            (exon_line(start=0, end=10), "invalid interval"),
            (exon_line(start=20, end=10), "invalid interval"),
            (exon_line(start="x", end=10), "must be integers"),
            (exon_line(strand="?"), "strand must be"),
            ("chr1\tsrc\texon\t1\t10\t.\t+\t.", "expected 9 tab-separated columns"),
            (exon_line(chrom="chr 1"), "invalid seqid"),
            (
                exon_line(attributes='transcript_id "bad id";'),
                "must be nonempty and contain no whitespace",
            ),
        )
        for line, message in cases:
            with self.subTest(line=line):
                with self.assertRaisesRegex(ValueError, message):
                    gtf_to_bed12.convert(line)

    def test_empty_or_identifierless_input_is_rejected(self):
        for text in ("", "# only a comment\n", exon_line(attributes='gene_id "g";')):
            with self.subTest(text=text), self.assertRaisesRegex(
                ValueError, "no exon/CDS features"
            ):
                gtf_to_bed12.convert(text)

    def test_malformed_gff3_attribute_reports_line_number(self):
        text = "\n".join(
            [
                exon_line(start=1, end=10, attributes="Parent=tx1"),
                exon_line(feature="CDS", start=2, end=5, attributes="Parent"),
            ]
        )
        with self.assertRaisesRegex(ValueError, "line 2: malformed GFF3 attribute"):
            gtf_to_bed12.convert(text)


class CliTests(unittest.TestCase):
    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.temp = Path(self._temporary.name)

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = gtf_to_bed12.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_cli_prints_bed12_to_stdout(self):
        code, out, err = self.run_cli([str(FIXTURES / "models.gtf")])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out.splitlines(), GTF_LINES)
        self.assertTrue(out.endswith("\n"))

    def test_cli_converts_gff3_and_writes_output_file(self):
        target = self.temp / "models.bed"
        code, out, err = self.run_cli(
            [str(FIXTURES / "models.gff3"), "-o", str(target)]
        )
        self.assertEqual(code, 0)
        self.assertEqual(out, "")
        self.assertEqual(err, "")
        data = target.read_bytes()
        self.assertNotIn(b"\r\n", data)
        self.assertEqual(data.decode("utf-8").splitlines(), GFF3_LINES)

    def test_cli_filters_and_exclude_noncoding(self):
        code, out, err = self.run_cli(
            [str(FIXTURES / "models.gtf"), "--transcript", "tx_plus", "--exclude-noncoding"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out.splitlines(), [GTF_LINES[0]])

        code, out, err = self.run_cli(
            [str(FIXTURES / "models.gtf"), "--transcript", "tx_nc", "--exclude-noncoding"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(out, "")
        self.assertIn("no coding transcripts matched", err)

    def test_cli_reports_unknown_transcript_missing_file_and_skips(self):
        code, out, err = self.run_cli(
            [str(FIXTURES / "models.gtf"), "--transcript", "nope"]
        )
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("error: requested transcript(s) not found: nope", err)

        code, out, err = self.run_cli([str(self.temp / "missing.gtf")])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("error: "))

        gtf = self.temp / "partial.gtf"
        gtf.write_text(
            "\n".join(
                [
                    exon_line(attributes='gene_id "g";'),
                    exon_line(start=11, end=20, attributes='transcript_id "tx";'),
                ]
            ),
            encoding="utf-8",
        )
        code, out, err = self.run_cli([str(gtf)])
        self.assertEqual(code, 0)
        self.assertEqual(
            out.splitlines(), ["chr1\t10\t20\ttx\t0\t+\t10\t20\t0\t1\t10\t0"]
        )
        self.assertIn("warning: skipped 1 exon/CDS feature(s)", err)

    def test_cli_refuses_unwritable_output_and_bad_input(self):
        bad = self.temp / "bad.gtf"
        bad.write_text(exon_line(start=10, end=5), encoding="utf-8")
        target = self.temp / "out.bed"
        code, out, err = self.run_cli([str(bad), "-o", str(target)])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("error: line 1: invalid interval", err)
        self.assertFalse(target.exists())

        code, out, err = self.run_cli([str(FIXTURES / "models.gtf"), "-o", str(self.temp / "no_dir" / "out.bed")])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("error: could not write", err)

    def test_cli_help_exits_cleanly(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            with self.assertRaises(SystemExit) as raised:
                gtf_to_bed12.main(["--help"])
        self.assertEqual(raised.exception.code, 0)
        self.assertIn("usage:", out.getvalue().lower())
        self.assertEqual(err.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
