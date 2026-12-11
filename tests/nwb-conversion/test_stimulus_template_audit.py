from datetime import datetime, timezone
from pathlib import Path
import re

import pytest

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "nwb-conversion"
np = pytest.importorskip("numpy")
pynwb = pytest.importorskip("pynwb")


def test_documented_audit_detects_swapped_existing_templates(tmp_path):
    reference = (SKILL_ROOT / "references/stimulus-template-audit.md").read_text()
    example, = re.findall(r"```python\n(.*?)\n```", reference, flags=re.DOTALL)
    namespace = {}
    exec(example, namespace)
    planned_hz = {0: 6, 1: 14}
    times = np.arange(128) / 128

    for name, keys, expected in [
        ("correct", ("a", "b"), []),
        ("swapped", ("b", "a"), [0, 1]),
    ]:
        path = tmp_path / f"{name}.nwb"
        nwb = pynwb.NWBFile("Synthetic templates", name, datetime(2026, 1, 1, tzinfo=timezone.utc))
        for key, frequency in [("a", 6), ("b", 14)]:
            nwb.add_stimulus_template(pynwb.TimeSeries(
                name=key, data=np.cos(2 * np.pi * frequency * times),
                unit="arbitrary units", rate=128.0, starting_time=0.0,
            ))
        nwb.add_trial_column(name="template_key", description="Key in stimulus_template")
        for trial_id, key in enumerate(keys):
            nwb.add_trial(start_time=float(trial_id), stop_time=float(trial_id + 1), template_key=key)
        with pynwb.NWBHDF5IO(path, "w") as io:
            io.write(nwb)

        assert pynwb.validate(path=path) == []
        with pynwb.NWBHDF5IO(path, "r") as io:
            reloaded = io.read()
            assert all(key in reloaded.stimulus_template for key in reloaded.trials["template_key"][:])
        assert namespace["mismatched_trials"](path, planned_hz) == expected
