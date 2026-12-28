"""Structure and content checks for the biophysical-binding-analysis skill."""

from pathlib import Path

SKILL_DIR = (
    Path(__file__).resolve().parents[2]
    / "skills"
    / "biophysical-binding-analysis"
)


def test_skill_files_exist():
    assert (SKILL_DIR / "SKILL.md").is_file()
    assert (SKILL_DIR / "references" / "mcp-contract.md").is_file()


def test_skill_documents_endpoint_and_samples():
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "https://chemillusion.com/mcp/marketplace/mcp" in text
    for tool_name in (
        "analyze_spr_kinetics",
        "analyze_bli_kinetics",
        "analyze_itc_titration",
    ):
        assert tool_name in text
    for sample_id in ("t200_usp5", "octet_r8", "peaq_apj"):
        assert sample_id in text
