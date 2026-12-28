#!/usr/bin/env python3
"""Render a validated saved protocols.io protocol snapshot as escaped Markdown.

The renderer is deliberately offline and deterministic: it reads a local JSON
snapshot, applies the same structural validation as ``validate_protocol_json.py``
(including linked-step GUID order, version pinning, and size caps), and emits a
readable Markdown document with provenance front matter.

Remote protocol content is untrusted data. Titles, author names, step text,
section names, and material names are escaped as literal text so they cannot
inject raw HTML, Markdown links, images, headings, or lists into the rendered
document. Unknown or unnamed material entries are omitted rather than guessed.
No network access is performed.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

try:
    from ._common import (
        SafetyError,
        clean_text,
        emit_error,
        emit_json,
        load_local_json,
        safe_output_path,
        write_private_bytes,
    )
    from .validate_protocol_json import (
        LOCAL_SCHEMA_ID,
        MAX_STEPS,
        _protocol_object,
        validate_and_summarize,
    )
except ImportError:
    from _common import (  # type: ignore
        SafetyError,
        clean_text,
        emit_error,
        emit_json,
        load_local_json,
        safe_output_path,
        write_private_bytes,
    )
    from validate_protocol_json import (  # type: ignore
        LOCAL_SCHEMA_ID,
        MAX_STEPS,
        _protocol_object,
        validate_and_summarize,
    )


MAX_STEP_TEXT_CHARS = 20_000
MAX_SECTION_CHARS = 256
MAX_MATERIAL_NAME_CHARS = 1_000
MAX_OUTPUT_BYTES = 4_000_000

# Break autolink literals without changing what the rendered document shows:
# `https://...`, `www....`, and `user@example.com` are auto-linked by GFM, so
# their trigger character is replaced with a numeric entity. Markdown renderers
# decode the entity to the original character in the rendered text.
_SCHEME_RE = re.compile(r"(?i)\b(https?|ftp|file|mailto):")
_WWW_RE = re.compile(r"(?i)\bwww\.")
_EMAIL_RE = re.compile(r"(?i)\b([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
_INLINE_ESCAPE_RE = re.compile(r"([\\`*_\[\]{}|~])")
_BLOCK_START_RE = re.compile(r"^(?:#{1,6}(?:\s|$)|[-+](?:\s|$)|\d+[.)](?:\s|$)|=+\s*$|-{3,}\s*$)")
_NUMBERED_START_RE = re.compile(r"^(\d+)([.)])")
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _escape_inline(text: str) -> str:
    """Escape one line of remote text so it remains literal Markdown text."""
    escaped = html.escape(text, quote=False)
    escaped = _SCHEME_RE.sub(lambda match: match.group(1) + "&#58;", escaped)
    escaped = _WWW_RE.sub("www&#46;", escaped)
    escaped = _EMAIL_RE.sub(
        lambda match: match.group(1) + "&#64;" + match.group(2), escaped
    )
    return _INLINE_ESCAPE_RE.sub(r"\\\1", escaped)


def _escape_block_line(line: str) -> str:
    """Escape a non-empty, already whitespace-stripped line of block text."""
    escaped = _escape_inline(line)
    if _BLOCK_START_RE.match(line):
        numbered = _NUMBERED_START_RE.match(line)
        if numbered:
            escaped = (
                f"{numbered.group(1)}\\{numbered.group(2)}{escaped[numbered.end():]}"
            )
        else:
            escaped = "\\" + escaped
    return escaped


def _normalized_inline(value: str, *, max_chars: int, field: str) -> str:
    if not isinstance(value, str):
        raise SafetyError(f"{field} must be a string")
    if len(value) > max_chars:
        raise SafetyError(f"{field} exceeds the local cap of {max_chars} characters")
    cleaned = clean_text(value, max_chars=max_chars)
    return " ".join(cleaned.split())


def _block_lines(text: str, *, field: str) -> list[str]:
    """Return escaped, whitespace-normalized lines for a multi-line text field."""
    if not isinstance(text, str):
        raise SafetyError(f"{field} must be a string")
    if len(text) > MAX_STEP_TEXT_CHARS:
        raise SafetyError(
            f"{field} exceeds the local cap of {MAX_STEP_TEXT_CHARS} characters"
        )
    cleaned = (
        _CONTROL_RE.sub("\ufffd", text)
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\t", " ")
    )
    lines: list[str] = []
    for raw_line in cleaned.split("\n"):
        stripped = raw_line.strip()
        if not stripped:
            if lines and lines[-1] != "":
                lines.append("")
            continue
        lines.append(_escape_block_line(stripped))
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def _render_list_item(marker: str, lines: Sequence[str], *, placeholder: str) -> str:
    content = list(lines) or [placeholder]
    indent = " " * len(marker)
    rendered = [marker + content[0]]
    for line in content[1:]:
        rendered.append("" if line == "" else indent + line)
    return "\n".join(rendered)


def _ordered_steps(steps: Sequence[Any]) -> tuple[list[Mapping[str, Any]], bool]:
    """Return (steps in linked-list order when available, order_was_linked)."""
    if not steps:
        return [], False
    has_guid = any(step.get("guid") is not None for step in steps)
    if not has_guid:
        return list(steps), False

    by_guid: dict[str, Mapping[str, Any]] = {}
    successor: dict[str, str] = {}
    first: str | None = None
    for step in steps:
        guid = str(step["guid"]).upper()
        by_guid[guid] = step
        previous = step.get("previous_guid")
        if previous is None:
            first = guid
        else:
            successor[str(previous).upper()] = guid

    ordered: list[Mapping[str, Any]] = []
    current = first
    seen: set[str] = set()
    while current is not None and current not in seen:
        seen.add(current)
        ordered.append(by_guid[current])
        current = successor.get(current)
    if len(ordered) != len(steps):
        raise SafetyError("linked steps do not form one complete sequence")
    return ordered, True


def _render_steps(
    steps: Sequence[Any],
) -> tuple[list[str], int, bool]:
    ordered, linked = _ordered_steps(steps)
    lines = ["## Steps", ""]
    if not ordered:
        lines.append("No steps are included in this snapshot.")
        return lines, 0, linked

    sections: list[str | None] = []
    for index, step in enumerate(ordered):
        section = step.get("section")
        if section is None:
            sections.append(None)
            continue
        if not isinstance(section, str):
            raise SafetyError(f"protocol.steps[{index}].section must be a string")
        if len(section) > MAX_SECTION_CHARS:
            raise SafetyError(
                f"protocol.steps[{index}].section exceeds the local cap of "
                f"{MAX_SECTION_CHARS} characters"
            )
        normalized = " ".join(clean_text(section, max_chars=MAX_SECTION_CHARS).split())
        sections.append(normalized or None)
    has_sections = any(section is not None for section in sections)

    current_section: str | None | object = object()
    step_number = 0
    for index, (step, section) in enumerate(zip(ordered, sections)):
        if has_sections and section != current_section:
            heading = section if section is not None else "(no section)"
            lines.extend([f"### {_escape_inline(heading)}", ""])
            current_section = section

        raw_text = step.get("step")
        if raw_text is None:
            raw_text = ""
        block = _block_lines(raw_text, field=f"protocol.steps[{index}].step")
        is_substep = step.get("is_substep") is True and step_number > 0
        if is_substep:
            marker = "   - "
        else:
            step_number += 1
            marker = f"{step_number}. "
        lines.append(
            _render_list_item(
                marker,
                block,
                placeholder="No step text is present in this snapshot.",
            )
        )
        lines.append("")
    if lines and lines[-1] == "":
        lines.pop()
    return lines, len(ordered), linked


def _render_materials(materials: Sequence[Any]) -> tuple[list[str], int]:
    names: list[str] = []
    for index, material in enumerate(materials):
        if isinstance(material, str):
            raw_name = material
        elif isinstance(material, Mapping):
            raw_name = material.get("name")
            if raw_name is None:
                continue
        else:
            continue
        field = f"protocol.materials[{index}].name"
        name = _normalized_inline(
            raw_name, max_chars=MAX_MATERIAL_NAME_CHARS, field=field
        )
        if name:
            names.append(_escape_inline(name))

    lines = ["## Materials", ""]
    if not names:
        lines.append("No named materials are present in this snapshot.")
    else:
        lines.extend(f"- {name}" for name in names)
    return lines, len(names)


def _yaml_scalar(value: str) -> str:
    # JSON double-quoted strings are valid YAML double-quoted scalars and keep
    # quoting, backslashes, and control characters unambiguous. Escape angle
    # brackets and ampersands as JSON/YAML unicode escapes so untrusted metadata
    # cannot contain literal HTML tags in the front matter either.
    quoted = json.dumps(value, ensure_ascii=False)
    return (
        quoted.replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


def _provenance_lines(summary: Mapping[str, Any]) -> list[str]:
    protocol = summary["protocol"]
    identifiers = protocol["identifiers"]
    attribution = protocol["attribution"]
    fields: list[tuple[str, str]] = []

    def add(label: str, value: Any) -> None:
        if value is not None and value != "":
            fields.append((label, " ".join(str(value).split())))

    add("Authors", "; ".join(attribution.get("authors") or []))
    add("Creator", attribution.get("creator"))
    add("DOI", identifiers.get("doi"))
    add("Version URI", identifiers.get("version_uri"))
    add("Source URI", identifiers.get("uri"))
    add("Protocol ID", identifiers.get("id"))
    add("GUID", identifiers.get("guid"))
    add("Version ID", protocol.get("version_id"))
    if protocol.get("public") is not None:
        add("Public", "yes" if protocol["public"] else "no")
    add(
        "Version-specific snapshot",
        "yes" if protocol.get("version_specific") else "no",
    )

    lines = ["## Provenance", ""]
    if not fields:
        lines.append("No provenance fields are present in this snapshot.")
    else:
        lines.extend(f"- {label}: {_escape_inline(value)}" for label, value in fields)
    return lines


def _frontmatter(summary: Mapping[str, Any], title: str) -> list[str]:
    protocol = summary["protocol"]
    identifiers = protocol["identifiers"]
    attribution = protocol["attribution"]
    lines = ["---", f"title: {_yaml_scalar(title)}"]
    for key, label in (
        ("id", "protocol_id"),
        ("guid", "guid"),
        ("uri", "uri"),
        ("doi", "doi"),
        ("version_uri", "version_uri"),
    ):
        value = identifiers.get(key)
        if value is not None:
            if isinstance(value, int) and not isinstance(value, bool):
                lines.append(f"{label}: {value}")
            else:
                lines.append(f"{label}: {_yaml_scalar(str(value))}")
    if protocol.get("version_id") is not None:
        lines.append(f"version_id: {json.dumps(protocol['version_id'])}")
    lines.append(
        "version_specific: " + ("true" if protocol.get("version_specific") else "false")
    )
    if protocol.get("public") is not None:
        lines.append("public: " + ("true" if protocol["public"] else "false"))
    creator = attribution.get("creator")
    if creator:
        lines.append(f"creator: {_yaml_scalar(creator)}")
    authors = attribution.get("authors") or []
    if authors:
        lines.append("authors:")
        lines.extend(f"  - {_yaml_scalar(str(author))}" for author in authors)
    else:
        lines.append("authors: []")
    lines.append(f"schema: {_yaml_scalar(LOCAL_SCHEMA_ID)}")
    lines.append('rendered_by: "protocolsio-integration/render_protocol_markdown.py"')
    lines.append("---")
    return lines


def render_protocol(
    payload: Any,
    *,
    require_version: bool = False,
    max_steps: int = MAX_STEPS,
) -> tuple[str, dict[str, Any]]:
    """Validate a saved snapshot and return ``(markdown_text, stats)``.

    Validation is delegated to ``validate_protocol_json.validate_and_summarize``
    so linked step order, version requirements, and bounded fields behave the
    same way as the validator CLI. Raises ``SafetyError`` on invalid input.
    """
    summary = validate_and_summarize(
        payload, require_version=require_version, max_steps=max_steps
    )
    protocol = _protocol_object(payload)

    attribution = summary["protocol"]["attribution"]
    raw_title = attribution.get("title") or "Untitled protocols.io protocol"
    title = " ".join(str(raw_title).split())

    steps = protocol.get("steps") or []
    materials = protocol.get("materials") or []
    if not isinstance(steps, list) or not isinstance(materials, list):
        raise SafetyError("protocol.steps and protocol.materials must be arrays")

    step_lines, steps_rendered, linked = _render_steps(steps)
    material_lines, materials_rendered = _render_materials(materials)

    lines: list[str] = []
    lines.extend(_frontmatter(summary, title))
    lines.extend(["", f"# {_escape_inline(title)}", ""])
    lines.extend(_provenance_lines(summary))
    warnings = summary.get("warnings") or []
    if warnings:
        lines.extend(["", "## Snapshot warnings", ""])
        lines.extend(
            f"- {_escape_inline(' '.join(str(warning).split()))}"
            for warning in warnings
        )
    lines.append("")
    lines.extend(step_lines)
    lines.append("")
    lines.extend(material_lines)
    lines.extend(
        [
            "",
            "---",
            "",
            "*Offline rendering of a saved protocols.io snapshot. Remote fields are "
            "treated as untrusted data and escaped as literal text; this rendering "
            "does not certify the protocol, its version, or its attribution.*",
            "",
        ]
    )
    markdown = "\n".join(lines)
    data = markdown.encode("utf-8")
    if len(data) > MAX_OUTPUT_BYTES:
        raise SafetyError(
            f"rendered Markdown exceeds the local cap of {MAX_OUTPUT_BYTES} bytes"
        )
    stats = {
        "schema": summary["schema"],
        "network_accessed": False,
        "steps_rendered": steps_rendered,
        "materials_rendered": materials_rendered,
        "linked_step_order": linked,
        "warnings": list(warnings),
        "output_bytes": len(data),
    }
    return markdown, stats


def _write_stdout(text: str) -> None:
    """Write UTF-8 Markdown to stdout without depending on the console codepage."""
    data = text.encode("utf-8")
    buffer = getattr(sys.stdout, "buffer", None)
    if buffer is not None:
        sys.stdout.flush()
        buffer.write(data)
        buffer.flush()
    else:
        sys.stdout.write(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Validate a saved protocols.io protocol JSON snapshot and render it as "
            "escaped Markdown with provenance front matter. Offline only."
        )
    )
    parser.add_argument("--input", required=True, help="Saved protocol JSON inside the current working directory.")
    parser.add_argument(
        "--output",
        help="Optional new .md file inside the current working directory; refuses to overwrite.",
    )
    parser.add_argument(
        "--require-version",
        action="store_true",
        help="Fail unless a version-specific /vN URI or DOI is present.",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=MAX_STEPS,
        help=f"Local step-count cap, 1..{MAX_STEPS} (default: %(default)s).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        payload = load_local_json(args.input)
        markdown, stats = render_protocol(
            payload,
            require_version=args.require_version,
            max_steps=args.max_steps,
        )
        if args.output:
            output = safe_output_path(args.output, suffix=".md")
            write_private_bytes(output, markdown.encode("utf-8"))
            emit_json(
                {
                    "ok": True,
                    "command": "render-markdown",
                    "output": str(output.relative_to(Path.cwd().resolve())),
                    **stats,
                }
            )
        else:
            _write_stdout(markdown)
        return 0
    except (SafetyError, ValueError, OSError) as exc:
        return emit_error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
