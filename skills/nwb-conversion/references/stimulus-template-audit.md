# Audit trial-to-template assignments

This standalone PyNWB example audits an existing NWB file. It does not add an input stream to
`convert_session.py`. [Schema validation](https://pynwb.readthedocs.io/en/stable/validation.html)
and key-existence checks can pass even if two trials point to each other's templates.

For this synthetic example, each trial has a custom `template_key` column naming an entry
in `nwb.stimulus_template`. Load the expected 6 Hz and 14 Hz assignments from a separate
trial plan keyed by trial ID, not from the exported template names or metadata. Reopen the
file and compare the referenced sample arrays and sample rates against the plan:

```python
import numpy as np
from pynwb import NWBHDF5IO


def mismatched_trials(path, planned_hz_by_id):
    with NWBHDF5IO(path, "r") as io:
        nwb = io.read()
        trials = nwb.trials.to_dataframe()
        if not trials.index.is_unique or set(trials.index) != set(planned_hz_by_id):
            raise ValueError("NWB trial IDs do not match the independent plan")

        rate = 128.0
        times = np.arange(128) / rate
        mismatches = []
        for trial_id, key in trials["template_key"].items():
            expected = np.cos(2 * np.pi * planned_hz_by_id[trial_id] * times)
            template = nwb.stimulus_template.get(key)
            if template is None or template.rate != rate or template.data.shape != expected.shape:
                mismatches.append(trial_id)
            elif not np.allclose(template.data[:], expected, rtol=0, atol=1e-8):
                mismatches.append(trial_id)
        return mismatches
```

With `{0: 6, 1: 14}`, expect `[]` for the correct assignment and `[0, 1]` when the
templates are swapped. The waveform, rate, sample count, and tolerance are specific to
this fixture; use the independently specified templates for real data. If using the
[SSTIM example](https://github.com/w3c-cg/sstim/issues/22#issuecomment-7517752459), retain
its [0.21.0 vocabulary release](https://w3id.org/sstim/0.21.0) in the provenance.
Software timing markers and stored templates verify neither physical delivery nor acoustic output.
