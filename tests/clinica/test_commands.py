"""Check that every command in the Clinica skill is accepted by the installed CLI.

Arguments and options are parsed only: no pipeline runs and no data is needed.
"""

import re
import shlex
from pathlib import Path

import pytest

pytest.importorskip("clinica", reason="the clinica skill needs clinica")

from clinica.cmdline import cli  # noqa: E402

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "clinica"
GROUPS = ("convert", "iotools", "run")
DOCS = sorted(SKILL_ROOT.rglob("*.md"))


def _examples():
    for doc in DOCS:
        for block in re.findall(r"```bash\n(.*?)```", doc.read_text(), re.S):
            for line in block.splitlines():
                words = shlex.split(line)
                if words[:1] == ["clinica"] and words[1] in GROUPS:
                    yield pytest.param(words[1:], id=line)


@pytest.mark.parametrize("words", list(_examples()))
def test_example_is_accepted(words, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for folder in ("ADNI", "ADNI_clinical", "bids", "caps", "reports", "work", "ml"):
        (tmp_path / folder).mkdir()
    for table in ("subset", "psf", "covariates", "subjects", "diagnoses"):
        (tmp_path / f"{table}.tsv").touch()
    group, name, *args = words
    command = cli.commands[group].commands[name]
    if args == ["-h"]:
        return
    command.make_context(name, args)


def test_every_named_command_exists():
    known = {name for group in GROUPS for name in cli.commands[group].commands}
    prefix = r"(?:t1|flair|pet|dwi|statistics|machinelearning|deeplearning)-"
    pattern = rf"`({prefix}[a-z0-9-]+|[a-z0-9]+-to-bids)`"
    named = {n for doc in DOCS for n in re.findall(pattern, doc.read_text())}
    assert named and named <= known, named - known
