"""Tests for the offline protocols.io Markdown renderer."""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import skill_contract

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILL_ROOT = REPO_ROOT / "skills" / "protocolsio-integration"
FIXTURE = REPO_ROOT / "tests" / "protocolsio-integration" / "fixtures" / "protocol_response.json"
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from scripts import render_protocol_markdown as renderer  # noqa: E402
from scripts._common import SafetyError  # noqa: E402

CliHelpTests = skill_contract.cli.help_test_case(SKILL_ROOT)

GUID_A = "A" * 32
GUID_B = "B" * 32
GUID_C = "C" * 32


def make_payload(**protocol_overrides):
    protocol = {
        "id": 12345,
        "guid": GUID_A,
        "type_id": 1,
        "uri": "example-protocol-abcd1234",
        "version_uri": "example-protocol-abcd1234/v2",
        "doi": "10.17504/protocols.io.abcd1234/v2",
        "version_id": 2,
        "public": True,
        "title": "Example protocol",
        "creator": {"name": "Example Creator"},
        "authors": [{"name": "Ada Lovelace"}, {"name": "Grace Hopper"}],
        "materials": [{"name": "Buffer A"}],
        "steps": [
            {"guid": GUID_A, "previous_guid": None, "step": "First step"},
            {"guid": GUID_B, "previous_guid": GUID_A, "step": "Second step"},
        ],
    }
    protocol.update(protocol_overrides)
    for key in [key for key, value in protocol.items() if value is _REMOVE]:
        del protocol[key]
    return {"status_code": 0, "protocol": protocol}


_REMOVE = object()


class RenderContentTests(unittest.TestCase):
    def test_existing_fixture_renders_provenance_steps_and_materials(self):
        payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
        text, stats = renderer.render_protocol(payload)

        self.assertTrue(text.startswith("---\n"))
        self.assertIn('title: "Example protocol"', text)
        self.assertIn("protocol_id: 12345", text)
        self.assertIn('guid: "0123456789ABCDEF0123456789ABCDEF"', text)
        self.assertIn('doi: "10.17504/protocols.io.abcd1234/v2"', text)
        self.assertIn('version_uri: "example-protocol-abcd1234/v2"', text)
        self.assertIn("version_id: 2", text)
        self.assertIn("version_specific: true", text)
        self.assertIn("public: true", text)
        self.assertIn('creator: "Example Creator"', text)
        self.assertIn('  - "Example Author"', text)
        self.assertIn('rendered_by: "protocolsio-integration/render_protocol_markdown.py"', text)

        self.assertIn("# Example protocol", text)
        self.assertIn("- Authors: Example Author", text)
        self.assertIn("- Creator: Example Creator", text)
        self.assertIn("- DOI: 10.17504/protocols.io.abcd1234/v2", text)
        self.assertIn("- Version-specific snapshot: yes", text)
        self.assertIn("1. First step", text)
        self.assertIn("2. Second step", text)
        self.assertIn("## Materials", text)
        self.assertIn("- Example material", text)
        self.assertTrue(text.endswith("\n"))
        self.assertNotIn("## Snapshot warnings", text)

        self.assertEqual(stats["steps_rendered"], 2)
        self.assertEqual(stats["materials_rendered"], 1)
        self.assertTrue(stats["linked_step_order"])
        self.assertFalse(stats["network_accessed"])
        self.assertEqual(stats["warnings"], [])
        self.assertEqual(stats["output_bytes"], len(text.encode("utf-8")))
        self.assertEqual(stats["schema"], "protocolsio-protocol-snapshot/1.0")

    def test_linked_steps_are_rendered_in_guid_chain_order(self):
        payload = make_payload(
            steps=[
                {"guid": GUID_B, "previous_guid": GUID_A, "step": "Second step"},
                {"guid": GUID_A, "previous_guid": None, "step": "First step"},
            ]
        )
        text, stats = renderer.render_protocol(payload)
        self.assertLess(text.index("1. First step"), text.index("2. Second step"))
        self.assertTrue(stats["linked_step_order"])

    def test_unlinked_steps_keep_their_input_order(self):
        payload = make_payload(
            steps=[{"step": "zeta"}, {"step": "alpha"}, {"step": "middle"}]
        )
        text, stats = renderer.render_protocol(payload)
        self.assertLess(text.index("1. zeta"), text.index("2. alpha"))
        self.assertLess(text.index("2. alpha"), text.index("3. middle"))
        self.assertFalse(stats["linked_step_order"])

    def test_sections_and_substeps_produce_headings_and_nested_items(self):
        payload = make_payload(
            steps=[
                {"guid": GUID_A, "previous_guid": None, "step": "Prep", "section": "Day 1"},
                {
                    "guid": GUID_B,
                    "previous_guid": GUID_A,
                    "step": "Label tubes",
                    "section": "Day 1",
                    "is_substep": True,
                },
                {
                    "guid": GUID_C,
                    "previous_guid": GUID_B,
                    "step": "Run plate",
                    "section": "Day 2",
                },
            ]
        )
        text, stats = renderer.render_protocol(payload)
        self.assertIn("### Day 1\n\n1. Prep", text)
        self.assertIn("   - Label tubes", text)
        self.assertIn("### Day 2\n\n2. Run plate", text)
        self.assertEqual(stats["steps_rendered"], 3)

    def test_steps_without_sections_have_no_section_headings(self):
        text, _ = renderer.render_protocol(make_payload())
        steps_part = text.split("## Steps", 1)[1].split("## Materials", 1)[0]
        self.assertNotIn("### ", steps_part)

    def test_missing_sections_between_named_sections_are_labelled(self):
        payload = make_payload(
            steps=[
                {"guid": GUID_A, "previous_guid": None, "step": "A", "section": "Day 1"},
                {"guid": GUID_B, "previous_guid": GUID_A, "step": "B"},
            ]
        )
        text, _ = renderer.render_protocol(payload)
        self.assertIn("### Day 1", text)
        self.assertIn("### (no section)", text)

    def test_multiline_step_text_is_escaped_and_indented_under_its_marker(self):
        payload = make_payload(
            steps=[
                {
                    "step": "Line one.\r\n\r\nLine two.\n\n\n  Line three.  ",
                }
            ]
        )
        text, _ = renderer.render_protocol(payload)
        self.assertIn("1. Line one.\n\n   Line two.\n\n   Line three.\n", text)

    def test_empty_step_text_and_unnamed_materials_use_honest_placeholders(self):
        payload = make_payload(
            steps=[{"step": ""}],
            materials=[
                {"description": "no name field"},
                "Buffer C",
                {"name": ""},
                {"name": "Buffer D"},
            ],
        )
        text, stats = renderer.render_protocol(payload)
        self.assertIn("1. No step text is present in this snapshot.", text)
        self.assertIn("- Buffer C", text)
        self.assertIn("- Buffer D", text)
        self.assertNotIn("no name field", text)
        self.assertEqual(stats["materials_rendered"], 2)

        empty = make_payload(steps=[], materials=[])
        empty_text, empty_stats = renderer.render_protocol(empty)
        self.assertIn("No steps are included in this snapshot.", empty_text)
        self.assertIn("No named materials are present in this snapshot.", empty_text)
        self.assertEqual(empty_stats["steps_rendered"], 0)
        self.assertEqual(empty_stats["materials_rendered"], 0)

    def test_missing_title_creator_and_authors_are_not_invented(self):
        payload = make_payload(
            title=_REMOVE, creator=_REMOVE, authors=_REMOVE, public=_REMOVE
        )
        text, _ = renderer.render_protocol(payload)
        self.assertIn("# Untitled protocols.io protocol", text)
        self.assertIn('title: "Untitled protocols.io protocol"', text)
        self.assertIn("authors: []", text)
        self.assertNotIn("creator:", text)
        self.assertNotIn("public:", text)
        self.assertNotIn("- Authors:", text)
        self.assertNotIn("None", text)

    def test_warnings_are_rendered_and_require_version_is_enforced(self):
        payload = make_payload(
            doi=_REMOVE,
            version_uri="example-protocol-abcd1234/latest",
            uri="example-protocol-abcd1234",
        )
        text, stats = renderer.render_protocol(payload)
        self.assertIn("## Snapshot warnings", text)
        self.assertIn("No DOI is present in this saved response.", text)
        self.assertIn("not pinned to an explicit /vN identifier", text)
        self.assertEqual(len(stats["warnings"]), 2)
        with self.assertRaisesRegex(SafetyError, "version-specific"):
            renderer.render_protocol(payload, require_version=True)

    def test_deterministic_output_and_yaml_safe_title(self):
        payload = make_payload(title='Say "hi": [1]\nnext line')
        first, _ = renderer.render_protocol(payload)
        second, _ = renderer.render_protocol(json.loads(json.dumps(payload)))
        self.assertEqual(first, second)
        self.assertIn('# Say "hi": \\[1\\] next line', first)
        frontmatter = first.split("---\n", 2)[1]
        title_line = next(line for line in frontmatter.splitlines() if line.startswith("title: "))
        self.assertEqual(json.loads(title_line.split(": ", 1)[1]), 'Say "hi": [1] next line')


class RenderEscapingTests(unittest.TestCase):
    def test_html_links_autolinks_and_block_syntax_are_neutralized(self):
        malicious_title = '<script>alert("x")</script> & Friends'
        step_text = (
            "[click](https://evil.example/path) <img src=x onerror=alert(1)>\n"
            "https://evil.example/x www.evil.example user@evil.example\n"
            "# Heading\n"
            "1. fake list\n"
            "- fake bullet\n"
            "---\n"
            "**bold** `code` snake_case | pipe ~tilde"
        )
        payload = make_payload(
            title=malicious_title,
            steps=[
                {
                    "guid": GUID_A,
                    "previous_guid": None,
                    "step": step_text,
                    "section": "## Injected section",
                }
            ],
            materials=[{"name": '<b onmouseover="x">Buffer</b>'}],
        )
        text, _ = renderer.render_protocol(payload)

        self.assertNotIn("<script", text)
        self.assertNotIn("<img", text)
        self.assertNotIn("<b onmouseover", text)
        self.assertIn("&lt;script&gt;", text)
        self.assertIn("&lt;img src=x onerror=alert(1)&gt;", text)
        self.assertIn("&lt;b onmouseover=\"x\"&gt;Buffer&lt;/b&gt;", text)

        # Autolink literals cannot remain clickable in GFM output.
        self.assertNotIn("https://", text)
        self.assertIn(r"\[click\](https&#58;//evil.example/path)", text)
        self.assertNotIn("www.evil.example", text)
        self.assertIn("www&#46;evil.example", text)
        self.assertNotIn("user@evil.example", text)
        self.assertIn("user&#64;evil.example", text)

        # Block syntax inside remote content stays literal.
        self.assertIn(r"\# Heading", text)
        self.assertIn(r"1\. fake list", text)
        self.assertIn(r"\- fake bullet", text)
        self.assertIn(r"\---", text)
        self.assertIn(r"\*\*bold\*\* \`code\` snake\_case \| pipe \~tilde", text)
        self.assertIn("### ## Injected section", text)
        lines = text.splitlines()
        self.assertNotIn("# Heading", lines)
        steps_lines = lines[lines.index("## Steps") + 1 : lines.index("## Materials")]
        self.assertNotIn("---", steps_lines)
        self.assertFalse(any(line.startswith(("# Heading", "1. fake list", "- fake bullet", "## Injected")) for line in lines))

    def test_section_and_material_areas_cannot_break_out_with_headings(self):
        payload = make_payload(
            steps=[
                {"guid": GUID_A, "previous_guid": None, "step": "Do work", "section": "Day 1\n# Fake"},
            ],
            materials=["Normal material\n## Fake heading"],
        )
        text, _ = renderer.render_protocol(payload)
        self.assertIn("### Day 1 # Fake", text)
        self.assertIn("- Normal material ## Fake heading", text)
        lines = text.splitlines()
        self.assertFalse(any(line.startswith(("## Fake heading", "# Fake")) for line in lines))


class RenderValidationTests(unittest.TestCase):
    def test_max_steps_and_field_caps_are_enforced(self):
        payload = make_payload()
        with self.assertRaisesRegex(SafetyError, "exceeds the local cap"):
            renderer.render_protocol(payload, max_steps=1)
        with self.assertRaises(SafetyError):
            renderer.render_protocol(payload, max_steps=0)
        with self.assertRaisesRegex(SafetyError, "step"):
            renderer.render_protocol(
                make_payload(steps=[{"step": "x" * (renderer.MAX_STEP_TEXT_CHARS + 1)}])
            )
        with self.assertRaisesRegex(SafetyError, "section"):
            renderer.render_protocol(
                make_payload(steps=[{"step": "ok", "section": "x" * (renderer.MAX_SECTION_CHARS + 1)}])
            )
        with self.assertRaisesRegex(SafetyError, "section must be a string"):
            renderer.render_protocol(make_payload(steps=[{"step": "ok", "section": 7}]))
        with self.assertRaisesRegex(SafetyError, "step must be a string"):
            renderer.render_protocol(make_payload(steps=[{"step": 7}]))
        with self.assertRaisesRegex(SafetyError, "materials\\[0\\].name must be a string"):
            renderer.render_protocol(make_payload(materials=[{"name": 5}]))
        with self.assertRaisesRegex(SafetyError, "materials\\[0\\].name exceeds"):
            renderer.render_protocol(
                make_payload(
                    materials=[{"name": "x" * (renderer.MAX_MATERIAL_NAME_CHARS + 1)}]
                )
            )

    def test_invalid_linked_step_chain_is_rejected(self):
        broken = make_payload(
            steps=[
                {"guid": GUID_A, "previous_guid": GUID_B, "step": "first?"},
                {"guid": GUID_B, "previous_guid": GUID_A, "step": "loop"},
            ]
        )
        with self.assertRaisesRegex(SafetyError, "linked steps"):
            renderer.render_protocol(broken)
        duplicate = make_payload(
            steps=[
                {"guid": GUID_A, "previous_guid": None, "step": "one"},
                {"guid": GUID_A, "previous_guid": GUID_A, "step": "two"},
            ]
        )
        with self.assertRaisesRegex(SafetyError, "duplicate step GUID"):
            renderer.render_protocol(duplicate)

    def test_non_object_payload_and_error_status_are_rejected(self):
        for payload in ([], "text", {"status_code": 1, "protocol": {}}):
            with self.subTest(payload=payload), self.assertRaises(SafetyError):
                renderer.render_protocol(payload)


class RenderCliTests(unittest.TestCase):
    def setUp(self):
        self.previous_cwd = Path.cwd()
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.temp = Path(self._temporary.name).resolve()
        os.chdir(self.temp)
        self.addCleanup(os.chdir, self.previous_cwd)

    def write_snapshot(self, name="snapshot.json", payload=None):
        payload = make_payload() if payload is None else payload
        path = self.temp / name
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = renderer.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_cli_prints_markdown_to_stdout(self):
        self.write_snapshot()
        code, out, err = self.run_cli(["--input", "snapshot.json"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertTrue(out.startswith("---\n"))
        self.assertIn("# Example protocol", out)
        self.assertIn("1. First step", out)

    def test_cli_writes_new_output_file_and_reports_json(self):
        self.write_snapshot()
        code, out, err = self.run_cli(
            ["--input", "snapshot.json", "--output", "rendered.md"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        report = json.loads(out)
        self.assertTrue(report["ok"])
        self.assertEqual(report["command"], "render-markdown")
        self.assertEqual(report["output"], "rendered.md")
        self.assertEqual(report["steps_rendered"], 2)
        self.assertEqual(report["materials_rendered"], 1)
        self.assertFalse(report["network_accessed"])
        written = (self.temp / "rendered.md").read_text(encoding="utf-8")
        self.assertEqual(report["output_bytes"], len(written.encode("utf-8")))
        self.assertEqual(written, renderer.render_protocol(make_payload())[0])

        before = (self.temp / "rendered.md").read_bytes()
        code, out, err = self.run_cli(
            ["--input", "snapshot.json", "--output", "rendered.md"]
        )
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        failure = json.loads(err)
        self.assertFalse(failure["ok"])
        self.assertIn("refusing to overwrite", failure["message"])
        self.assertEqual((self.temp / "rendered.md").read_bytes(), before)

    def test_cli_rejects_unsafe_paths_and_bad_extensions(self):
        self.write_snapshot()
        outside = str((REPO_ROOT / "tests" / "protocolsio-integration" / "fixtures" / "protocol_response.json").resolve())
        cases = (
            (["--input", "../outside.json"], "traversal is forbidden"),
            (["--input", outside], "inside the current working directory"),
            (["--input", "snapshot.json", "--output", "../out.md"], "traversal is forbidden"),
            (["--input", "snapshot.json", "--output", outside[:-5] + ".md"], "inside the current working directory"),
            (["--input", "snapshot.json", "--output", "out.txt"], "must have a .md suffix"),
            (["--input", "snapshot.json", "--output", "missing/out.md"], "output parent"),
        )
        for argv, message in cases:
            with self.subTest(argv=argv):
                code, out, err = self.run_cli(argv)
                self.assertEqual(code, 2)
                self.assertEqual(out, "")
                failure = json.loads(err)
                self.assertFalse(failure["ok"])
                self.assertIn(message, failure["message"])

    def test_cli_reports_invalid_json_missing_file_and_version_gate(self):
        (self.temp / "bad.json").write_text("{not json", encoding="utf-8")
        code, out, err = self.run_cli(["--input", "bad.json"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("invalid JSON", json.loads(err)["message"])

        code, _, err = self.run_cli(["--input", "missing.json"])
        self.assertEqual(code, 2)
        self.assertFalse(json.loads(err)["ok"])

        latest_only = make_payload(
            doi=_REMOVE,
            version_uri="example-protocol-abcd1234/latest",
            uri="example-protocol-abcd1234",
        )
        self.write_snapshot("latest.json", latest_only)
        code, out, err = self.run_cli(
            ["--input", "latest.json", "--require-version"]
        )
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("version-specific", json.loads(err)["message"])

    def test_cli_help_is_offline_and_does_not_require_output(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            with self.assertRaises(SystemExit) as raised:
                renderer.main(["--help"])
        self.assertEqual(raised.exception.code, 0)
        self.assertIn("usage:", out.getvalue().lower())
        self.assertEqual(err.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
