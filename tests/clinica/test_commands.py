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


def test_no_example_uses_a_command_that_fails():
    commands = [param.id for param in _examples()]
    assert not [c for c in commands if "statistics-surface" in c or "RegionBased" in c]


@pytest.fixture
def datasets(tmp_path):
    """A BIDS folder, and a CAPS folder with file names from a finished `t1-linear` run."""
    bids, caps = tmp_path / "bids", tmp_path / "caps"
    for root, kind in ((bids, "raw"), (caps, "derivative")):
        root.mkdir()
        description = {"Name": "test", "BIDSVersion": "1.7.0", "CAPSVersion": "1.0.0", "DatasetType": kind}
        (root / "dataset_description.json").write_text(json.dumps(description))
    visit = Path("sub-01", "ses-M000")
    for folder, name in (("anat", "T1w"), ("pet", "trc-18FFDG_pet")):
        for subject in ("sub-01", "sub-02"):
            image = bids / subject / "ses-M000" / folder / f"{subject}_ses-M000_{name}.nii.gz"
            image.parent.mkdir(parents=True)
            image.touch()
    output = caps / "subjects" / visit / "t1_linear"
    output.mkdir(parents=True)
    prefix = "sub-01_ses-M000_space-MNI152NLin2009cSym"
    for name in ("desc-Crop_res-1x1x1_T1w.nii.gz", "res-1x1x1_T1w.nii.gz", "res-1x1x1_affine.mat"):
        (output / f"{prefix}_{name}").touch()
    return bids, caps


# The tests below record faults in Clinica 0.12.0 that the skill warns about.
# If one fails on a later release, recheck the fault, then update the warning and the test.


def test_finished_t1_linear_is_reported_as_missing(datasets, tmp_path):
    from clinica.iotools.data_handling import compute_missing_processing

    report = tmp_path / "processing.tsv"
    compute_missing_processing(*datasets, report)
    # One row only: `sub-02` has no output and is left out instead of being listed.
    header, row = (line.split("\t") for line in report.read_text().splitlines())
    assert dict(zip(header, row))["t1-linear"] == "0"


def test_missing_processing_crashes_on_pet_volume_results(datasets, tmp_path):
    from clinica.iotools.data_handling import compute_missing_processing

    bids, caps = datasets
    (caps / "groups" / "group-ADCN").mkdir(parents=True)
    results = caps / "subjects" / "sub-01" / "ses-M000" / "pet" / "preprocessing" / "group-ADCN"
    results.mkdir(parents=True)
    (results / "sub-01_ses-M000_trc-18FFDG_pet_space-Ixi549Space_suvr-pons_pet.nii.gz").touch()
    with pytest.raises(TypeError):
        compute_missing_processing(bids, caps, tmp_path / "processing.tsv")


def test_statistics_surface_cannot_start(tmp_path):
    from clinica.pipelines.statistics_surface._utils import init_input_node

    table = tmp_path / "covariates.tsv"
    table.write_text("participant_id\tsession_id\tgroup\n")
    with pytest.raises(TypeError, match="pipeline_parameters"):
        init_input_node({}, "group-ADvsCN", tmp_path, table)


def test_region_based_t1w_looks_for_a_name_clinica_does_not_write(tmp_path, monkeypatch):
    from clinica.pipelines.machine_learning.input import CAPSRegionBasedInput
    from clinica.pipelines.t1_volume_parcellation.t1_volume_parcellation_utils import atlas_statistics
    from clinica.utils.atlas import T1AndPetVolumeAtlasName

    monkeypatch.setattr("clinica.utils.statistics.statistics_on_atlas", lambda image, atlas, out: out.touch())
    atlas = T1AndPetVolumeAtlasName.AAL2
    visit = "subjects/sub-01/ses-M000/t1/spm/dartel/group-ADCN"
    folder = tmp_path / visit / "atlas_statistics"
    folder.mkdir(parents=True)
    monkeypatch.chdir(folder)
    prefix = "sub-01_ses-M000_T1w_segm-graymatter_space-Ixi549Space_modulated-on"
    atlas_statistics(str(folder.parent / f"{prefix}_probability.nii.gz"), [atlas])
    assert len(list(folder.iterdir())) == 1

    reader = CAPSRegionBasedInput.__new__(CAPSRegionBasedInput)
    reader._images, reader._subjects, reader._sessions = None, ["sub-01"], ["ses-M000"]
    reader._input_params = {
        "caps_directory": str(tmp_path), "group_label": "ADCN", "image_type": "T1w", "atlas": atlas
    }
    with pytest.raises(Exception, match="doesn't exists"):
        reader.get_images()


def test_classifier_pairs_diagnoses_by_row_order(tmp_path):
    from clinica.pipelines.machine_learning.input import CAPSVoxelBasedInput

    subjects, diagnoses = tmp_path / "subjects.tsv", tmp_path / "diagnoses.tsv"
    subjects.write_text("participant_id\tsession_id\nsub-01\tses-M000\nsub-02\tses-M000\n")
    diagnoses.write_text("participant_id\tdiagnosis\nsub-02\tAD\nsub-01\tCN\n")
    reader = CAPSVoxelBasedInput(
        {"subjects_visits_tsv": subjects, "diagnoses_tsv": diagnoses, "image_type": "T1w", "precomputed_kernel": None}
    )
    assert dict(zip(reader._subjects, reader._diagnoses)) == {"sub-01": "AD", "sub-02": "CN"}


def test_oasis3_scores_are_matched_by_session_only():
    import pandas as pd
    from clinica.converters.oasis3_to_bids._utils import _merge_clinical_scores

    columns = ["mmse", "cdr", "commun", "dx1", "homehobb", "judgment", "memory", "orient", "perscare", "sumbox"]
    people = ["OAS30001", "OAS30002"]
    scans = pd.DataFrame({"Subject": people, "session": [0, 0]})
    visits = pd.DataFrame({"Subject": people, "Date": ["d0000", "d0000"], **{c: [30, 10] for c in columns}})
    merged = _merge_clinical_scores(scans, visits)
    assert set(merged.loc[merged.Subject == "OAS30002", "mmse"]) == {30, 10}


def test_classifier_treats_the_second_label_as_positive():
    from clinica.pipelines.machine_learning.input import CAPSVoxelBasedInput

    reader = CAPSVoxelBasedInput.__new__(CAPSVoxelBasedInput)
    reader._y, reader._diagnoses = None, ["CN", "AD"]
    assert list(reader.get_y()) == [1, 0]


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
