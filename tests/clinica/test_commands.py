"""Check the Clinica skill's commands and warnings against the installed release.

Examples are parsed only: no pipeline runs and no data is needed.
"""

import json
import re
import shlex
from pathlib import Path
from types import SimpleNamespace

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
    for folder in ("ADNI", "ADNI_clinical", "bids", "caps", "caps_flair", "reports", "work", "ml"):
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


def test_statistics_labels_are_not_reused():
    position = {"t1-volume": 4, "statistics-surface": 3, "statistics-volume": 3}
    runs = [param.values[0] for param in _examples()]
    labels = [words[position[words[1]]] for words in runs if words[1] in position]
    assert len(labels) == len(set(labels)) > 1, labels


@pytest.fixture
def datasets(tmp_path):
    """A BIDS folder, and a CAPS folder with file names from a finished `t1-linear` run."""
    bids, caps = tmp_path / "bids", tmp_path / "caps"
    for root, kind in ((bids, "raw"), (caps, "derivative")):
        root.mkdir()
        description = {"Name": "test", "BIDSVersion": "1.7.0", "CAPSVersion": "1.0.0", "DatasetType": kind}
        (root / "dataset_description.json").write_text(json.dumps(description))
    visit = Path("sub-01", "ses-M000")
    raw = bids / visit / "anat" / "sub-01_ses-M000_T1w.nii.gz"
    output = caps / "subjects" / visit / "t1_linear"
    raw.parent.mkdir(parents=True)
    raw.touch()
    output.mkdir(parents=True)
    prefix = "sub-01_ses-M000_space-MNI152NLin2009cSym"
    for name in ("desc-Crop_res-1x1x1_T1w.nii.gz", "res-1x1x1_T1w.nii.gz", "res-1x1x1_affine.mat"):
        (output / f"{prefix}_{name}").touch()
    return bids, caps


# The next two tests record faults in Clinica 0.12.0 that the skill warns about.
# If one fails on a later release, the fault is probably fixed: remove the warning.


def test_finished_t1_linear_is_reported_as_missing(datasets, tmp_path):
    from clinica.iotools.data_handling import compute_missing_processing

    report = tmp_path / "processing.tsv"
    compute_missing_processing(*datasets, report)
    header, row = (line.split("\t") for line in report.read_text().splitlines())
    assert dict(zip(header, row))["t1-linear"] == "0"


def test_flair_linear_counts_t1_linear_outputs_as_its_own(datasets):
    from clinica.pipelines.t1_linear.anat_linear_pipeline import AnatLinear

    flair = SimpleNamespace(
        name="flair-linear", subjects=["sub-01"], sessions=["ses-M000"], caps_directory=datasets[1], parameters={}
    )
    assert len(AnatLinear.get_processed_visits(flair)) == 1


def test_psf_table_uses_file_name_tracers(tmp_path):
    from clinica.pipelines.pet.utils import read_psf_information
    from clinica.utils.pet import Tracer

    table = tmp_path / "psf.tsv"
    header = "participant_id\tsession_id\tacq_label\tpsf_x\tpsf_y\tpsf_z\n"
    read = lambda: read_psf_information(table, ["sub-01"], ["ses-M000"], Tracer.FDG)  # noqa: E731
    table.write_text(header + "sub-01\tses-M000\t18FFDG\t6\t6\t6\n")
    assert list(read()[0]) == [6, 6, 6]
    table.write_text(header + "sub-01\tses-M000\tFDG\t6\t6\t6\n")
    with pytest.raises(RuntimeError):
        read()
