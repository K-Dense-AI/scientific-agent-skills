"""One spin through PyPulseq and KomaMRI, against theory. Run it before simulating anatomy.

    python single_spin_check.py

Needs pypulseq, komamripy and Julia. The first run can take minutes while Julia installs and compiles.
"""

import os

os.environ.setdefault("PYTHON_JULIACALL_THREADS", "auto")  # Julia reads these once, at start-up
os.environ.setdefault("PYTHON_JULIACALL_HANDLE_SIGNALS", "yes")

import tempfile
from math import ceil
from pathlib import Path

import numpy as np
import pypulseq as pp

FOV, MATRIX, BANDWIDTH = 0.2, 64, 250.0  # m, pixels, Hz per pixel
SYSTEM = pp.Opts(max_grad=30, grad_unit="mT/m", max_slew=120, slew_unit="T/m/s", B0=1.5)


def spin_echo(te):
    """A single spin echo readout, with sample MATRIX // 2 on the centre of k-space."""
    s, raster = SYSTEM, SYSTEM.grad_raster_time
    rf90 = pp.make_block_pulse(np.pi / 2, duration=0.2e-3, phase_offset=np.pi / 2, system=s, use="excitation")
    rf180 = pp.make_block_pulse(np.pi, duration=0.4e-3, system=s, use="refocusing")
    dwell = round(1 / BANDWIDTH / MATRIX / s.adc_raster_time) * s.adc_raster_time
    flat = ceil((MATRIX + 1) * dwell / raster - 1e-6) * raster  # one dwell spare, for the shift below
    gx = pp.make_trapezoid("x", amplitude=1 / FOV / dwell, flat_time=flat, system=s)
    before = pp.make_trapezoid("x", area=gx.area / 2, duration=1e-3, system=s)
    delay = gx.rise_time + flat / 2 - (MATRIX // 2 + 0.5) * dwell  # sample n is taken at delay + (n + 0.5) dwell
    delay = round(delay / s.rf_raster_time) * s.rf_raster_time
    adc = pp.make_adc(MATRIX, dwell=dwell, delay=delay, system=s)

    after90 = pp.calc_duration(rf90) - rf90.delay - pp.calc_rf_center(rf90)[0]
    before180 = rf180.delay + pp.calc_rf_center(rf180)[0]
    after180 = pp.calc_duration(rf180) - before180

    def wait(t):
        return pp.make_delay(round(t / raster) * raster)

    seq = pp.Sequence(s)
    seq.add_block(rf90)
    seq.add_block(before)
    seq.add_block(wait(te / 2 - after90 - 1e-3 - before180))
    seq.add_block(rf180)
    seq.add_block(wait(te / 2 - after180 - pp.calc_duration(gx) / 2))
    seq.add_block(gx, adc)
    ok, errors = seq.check_timing()
    assert ok, errors[0]
    return seq


def simulate(seq, x, t1, t2):
    import komamripy as km

    vector = km.seval("v -> collect(Float64, v)")
    values = {"x": x, "y": 0.0, "z": 0.0, "T1": t1, "T2": t2, "ρ": 1.0, "Δw": 0.0}  # Δw is in rad/s
    phantom = km.Phantom(**{name: vector(np.array([value], float)) for name, value in values.items()})
    params = km.core.default_sim_params()
    params["return_type"] = "mat"
    params["gpu"] = False
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "sequence.seq"
        seq.write(str(path))
        raw = km.simulate(phantom, km.read_seq(str(path)), km.Scanner(), sim_params=params, verbose=False)
    return np.asarray(raw).ravel()


def main():
    t1, t2, middle = 1.0, 0.08, MATRIX // 2
    short, long = (simulate(spin_echo(te), 0.0, t1, t2) for te in (0.03, 0.09))
    ratio, expected = abs(long[middle]) / abs(short[middle]), np.exp(-0.06 / t2)
    print(f"Signal at TE 90 over TE 30 ms: {ratio:.4f}, theory {expected:.4f}")
    assert abs(ratio / expected - 1) < 0.01, "T2 decay is wrong: check TE and the refocusing pulse"

    pixels = 10
    moved = simulate(spin_echo(0.03), pixels * FOV / MATRIX, t1, t2)
    phase = np.angle(moved[middle] / short[middle], deg=True)
    print(f"Phase of the middle sample when the spin moves {pixels} pixels: {phase:+.2f} degrees")
    assert abs(phase) < 5, "the middle sample is off k = 0: check the ADC delay"

    image = abs(np.fft.fftshift(np.fft.fft(np.fft.ifftshift(moved))))
    found = int(image.argmax()) - middle
    print(f"The spin appears {found:+d} pixels from the centre, expected {pixels} either way")
    assert abs(found) == pixels, "readout scale is wrong: check dwell and gradient amplitude"
    print(
        "The sign depends on the simulator's and the transform's conventions: fix it once, with an asymmetric object."
    )


if __name__ == "__main__":
    main()
