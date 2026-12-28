"""Check training-label availability in the documented forecast split."""

import re
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("sklearn")

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "scikit-learn"


def test_forecast_split_uses_only_available_training_labels():
    reference = SKILL_ROOT / "references" / "model_evaluation.md"
    section = reference.read_text().split("**TimeSeriesSplit**\n", 1)[1]
    example = re.search(r"```python\n(.*?)\n```", section, re.S)
    assert example is not None

    origins = np.arange(36)
    label_available_at = origins + 3
    scope = {"X": origins, "y": np.zeros_like(origins)}
    exec(compile(example[1], str(reference), "exec"), scope)

    for train, validation in scope["tscv"].split(origins):
        assert label_available_at[train].max() < origins[validation].min()
