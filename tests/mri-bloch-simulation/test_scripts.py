"""Bloch-equation checks of the MRI sequence parts and of the checker that finds faults in a finished sequence.

The sequences here are built with the skill's own parts, then broken on purpose: a hard inversion pulse, a readout half a
sample late, missing start-up shots. The checker has to pass the first and name the fault in the others.
"""

import re
import sys
from pathlib import Path

import pytest
import skill_contract

np = pytest.importorskip("numpy", reason="mri-bloch-simulation needs numpy")
pp = pytest.importorskip("pypulseq", reason="mri-bloch-simulation needs pypulseq")

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "mri-bloch-simulation"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import building_blocks as bb  # noqa: E402
import check_inversion  # noqa: E402
import single_spin_check  # noqa: E402
from check_sequence import check, play  # noqa: E402

DemoBlockTests = skill_contract.cli.demo_test_case(SKILL_ROOT, ("check_inversion.py",))


def test_a_hard_inversion_leaves_fat_across_and_an_adiabatic_one_does_not():
    across = {}
    for name, (wave, dt) in {"hard": check_inversion.hard(0.4e-3), "secant": check_inversion.hyperbolic_secant()}.items():
        m = check_inversion.bloch(wave, dt, check_inversion.FAT_HZ, 0.35, 0.070)
        across[name] = np.hypot(m[0], m[1])
    assert across["hard"] > 0.2
    assert across["secant"] < 0.02


def test_null_inversion_time_in_the_reference():
    """Repeats inversion, wait TI, read, recover, until steady, and compares with the formula."""
    for t1, tr, train in ((0.35, 3.0, 0.1), (0.35, 0.8, 0.1), (2.5, 9.0, 0.2)):
        ti = t1 * np.log(2 / (1 + np.exp(-(tr - train) / t1)))
        mz = 1.0
        for _ in range(50):
            read = 1 - (1 + mz) * np.exp(-ti / t1)  # after a full inversion of mz
            mz = 1 - np.exp(-(tr - ti - train) / t1)  # the echo train leaves nothing along the field
        assert abs(read) < 1e-9


def test_start_up_shots_in_the_reference():
    t1, tr, angle = 0.9, 0.05, np.radians(30)
    e1 = np.exp(-tr / t1)
    shots = int(np.ceil(np.log(0.01) / np.log(np.cos(angle) * e1)))
    steady, mz = (1 - e1) / (1 - e1 * np.cos(angle)), 1.0
    for _ in range(shots):
        mz = 1 - (1 - mz * np.cos(angle)) * e1
    assert abs(mz - steady) <= 0.0101 * (1 - steady)


SYSTEM = pp.Opts(max_grad=30, grad_unit="mT/m", max_slew=120, slew_unit="T/m/s", B0=1.5)
FAT = (0.288, 0.165, -220.0)
RASTER = SYSTEM.grad_raster_time


def wait(time):
    return pp.make_delay(round(time / RASTER) * RASTER)


def stir(tr, inversion, te=0.03, fov=0.16, n=16, late=0.0):
    """A STIR spin echo with one line per TR. `late` moves the ADC by this many samples."""
    r90 = pp.make_block_pulse(np.pi / 2, duration=0.4e-3, phase_offset=np.pi / 2, system=SYSTEM, use="excitation")
    r180 = pp.make_block_pulse(np.pi, duration=0.8e-3, system=SYSTEM, use="refocusing")
    gx, adc = bb.centred_readout(SYSTEM, fov, n, 250.0)
    adc.delay += late * adc.dwell
    before = pp.make_trapezoid("x", area=gx.area / 2, duration=2e-3, system=SYSTEM)
    pulse = bb.adiabatic_inversion(SYSTEM)
    ti = bb.null_ti(pulse, *FAT, tr, te / 2)
    seq = pp.Sequence(SYSTEM)
    for shot in range(n + 1):
        gy = pp.make_trapezoid("y", area=(max(shot - 1, 0) - n // 2) / fov, duration=2e-3, system=SYSTEM)
        blocks = [
            (inversion,), (wait(ti - inversion.shape_dur / 2 - 0.2e-3),), (r90,), (before, pp.scale_grad(gy, -1)),
            (wait(te / 2 - 0.2e-3 - 2e-3 - 0.4e-3),), (r180,), (wait(te / 2 - 0.4e-3 - pp.calc_duration(gx) / 2),),
            (gx, adc) if shot else (gx,),
        ]  # fmt: skip
        used = sum(pp.calc_duration(*b) for b in blocks)
        for block in [*blocks, (wait(tr - used),)]:
            seq.add_block(*block)
    return seq


@pytest.mark.parametrize("tr", [0.3, 0.8, 3.0])
def test_the_parts_make_a_stir_without_faults(tr):
    assert check(stir(tr, bb.adiabatic_inversion(SYSTEM)), 0.16, 16, dark=FAT) == []


def test_the_checker_finds_a_hard_inversion_and_a_late_readout():
    hard = pp.make_block_pulse(np.pi, duration=0.6e-3, system=SYSTEM, use="inversion")
    assert "dark tissue, centre line" in check(stir(3.0, hard), 0.16, 16, dark=FAT)
    assert check(stir(3.0, bb.adiabatic_inversion(SYSTEM), late=0.5), 0.16, 16, dark=FAT) == ["readout centre"]


def spoiled(start_up=True, in_plane=False, flip=30, tr=0.05, te=8e-3, echoes=1, fov=0.2, n=16):
    gx, adc = bb.centred_readout(SYSTEM, fov, n, 250.0)
    back = pp.make_trapezoid("x", area=-gx.area, system=SYSTEM)
    before = pp.make_trapezoid("x", area=-gx.area / 2, duration=1e-3, system=SYSTEM)
    axis, area = ("x", 2 * n / fov) if in_plane else ("z", 4 / 5e-3)
    spoiler = pp.make_trapezoid(axis, area=area, duration=2e-3, system=SYSTEM)
    first = bb.start_up_shots(flip, tr, 1.0) if start_up else 0
    seq = pp.Sequence(SYSTEM)
    for shot in range(first + n):
        phase, line = bb.spoiling_phase(shot), max(shot - first, 0)
        rf = pp.make_block_pulse(np.radians(flip), duration=0.4e-3, phase_offset=phase, system=SYSTEM, use="excitation")
        gy = pp.make_trapezoid("y", area=(line - n // 2) / fov, duration=1e-3, system=SYSTEM)
        adc.phase_offset = phase
        blocks = [
            (rf,), (before, gy), (wait(te - 0.2e-3 - 1e-3 - pp.calc_duration(gx) / 2),),
            *[(gx, adc) if shot >= first else (gx,), (back,)] * (echoes - 1),
            (gx, adc) if shot >= first else (gx,), (pp.scale_grad(gy, -1), spoiler),
        ]  # fmt: skip
        used = sum(pp.calc_duration(*b) for b in blocks)
        for block in [*blocks, (wait(tr - used),)]:
            seq.add_block(*block)
    return seq


def test_the_parts_make_a_gradient_echo_that_matches_the_formula():
    t1, t2, e1, a = 0.83, 0.083, np.exp(-0.05 / 0.83), np.radians(30)
    expected = np.sin(a) * (1 - e1) / (1 - e1 * np.cos(a)) * np.exp(-8e-3 / t2)
    depths = bb.spin_depths(5e-3)
    assert check(spoiled(), 0.2, 16, tissue=(t1, t2, 0.0), depths=depths, expected=expected) == []
    assert check(spoiled(in_plane=True), 0.2, 16, tissue=(t1, t2, 0.0), expected=expected) == []
    faults = check(spoiled(start_up=False), 0.2, 16, tissue=(t1, t2, 0.0), depths=depths, expected=expected)
    assert "steady from the first line" in faults


def test_the_output_in_the_documentation_is_what_the_checker_prints(capsys):
    hard = pp.make_block_pulse(np.pi, duration=0.6e-3, system=SYSTEM, use="inversion")
    # 31 of the 62.5 microseconds between samples: about half a sample, but on the raster, so the timing check passes.
    check(stir(3.0, hard, n=64, late=31 / 62.5), 0.16, 64, dark=FAT)
    printed = capsys.readouterr().out.strip()
    blocks = re.findall(r"```text\n(.*?)\n```", (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8"), re.S)
    assert printed in blocks


def test_impossible_inversion_time_is_refused():
    with pytest.raises(ValueError, match="No TI nulls this tissue"):
        bb.null_ti(bb.adiabatic_inversion(SYSTEM), *FAT, 0.03, 0.015)


def test_the_single_spin_sequence_passes_the_timing_check():
    """The KomaMRI half of that script needs Julia, so only its sequence is checked here."""
    assert single_spin_check.spin_echo(0.03).check_timing()[0]


def test_play_gives_t2_decay():
    a, b = (
        abs(play(stir(3.0, bb.adiabatic_inversion(SYSTEM), te=te), [(0, 0, 0)], 1.0, 0.08)[-1]).max()
        for te in (0.03, 0.05)
    )
    assert b / a == pytest.approx(np.exp(-0.02 / 0.08), rel=0.03)


def test_a_pulse_on_the_fat_frequency_removes_fat_and_not_water():
    """The direction in which spins and pulses turn must agree. KomaMRI gives 0.139 and 0.989 for these."""
    left = {}
    for shift in (-220.0, 220.0):
        seq = pp.Sequence(SYSTEM)
        pulse = dict(duration=10e-3, time_bw_product=2.0, freq_offset=shift, system=SYSTEM, use="saturation")
        seq.add_block(pp.make_gauss_pulse(np.radians(100), **pulse))
        seq.add_block(pp.make_trapezoid("x", area=960, system=SYSTEM))
        seq.add_block(pp.make_block_pulse(np.pi / 2, duration=0.4e-3, system=SYSTEM, use="excitation"))
        seq.add_block(pp.make_adc(8, dwell=2e-5, delay=2e-5, system=SYSTEM))
        spins = [(x, 0, 0) for x in np.linspace(0, 1 / 96, 100, endpoint=False)]
        left[shift] = [abs(play(seq, spins, *tissue))[0, 0] for tissue in (FAT, (0.9, 0.05, 0.0))]
    assert left[-220.0] == pytest.approx([0.139, 0.989], abs=0.01)
    assert min(left[220.0]) > 0.95


def test_several_echoes_per_line():
    assert check(spoiled(echoes=3, in_plane=True), 0.2, 16, tissue=(0.83, 0.083, 0.0)) == []
    late = check(spoiled(echoes=3, in_plane=True, start_up=False), 0.2, 16, tissue=(0.83, 0.083, 0.0))
    assert late == ["steady from the first line"]
