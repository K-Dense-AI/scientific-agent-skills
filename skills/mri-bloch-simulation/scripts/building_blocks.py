"""PyPulseq parts that are easy to get wrong in a way nothing reports. Copy the ones you need. Times in s, SI units.

Each is tested against a Bloch calculation in tests/mri-bloch-simulation.
"""

from math import ceil, cos, exp, log, radians

import numpy as np
import pypulseq as pp


def adiabatic_inversion(system):
    """An inversion that also inverts fat, 220 Hz away at 1.5 T. Peak 18 microtesla, 15 ms.

    A hard or composite pulse at the scanner's peak B1 leaves fat partly across the field, which becomes stripes.
    At 3 T fat is 440 Hz away: check it again with `inversion_effect`."""
    return pp.make_adiabatic_pulse(
        "hypsec", duration=15e-3, mu=6.0, beta=800.0, adiabaticity=6, delay=system.rf_dead_time, system=system
    )


def inversion_effect(pulse, t1, t2, off_hz):
    """(a, b): the pulse turns Mz into a * Mz + b by its end. Ideal is (-1, 0); short T2 loses some during the pulse."""
    step = 4
    dt = float(pulse.t[1] - pulse.t[0]) * step
    ends = []
    for start in (1.0, 0.0):
        m = np.array([0.0, 0.0, start])
        for sample in np.asarray(pulse.signal)[step // 2 :: step]:
            field = np.array([sample.real, sample.imag, off_hz])
            size = np.linalg.norm(field)
            axis, angle = field / max(size, 1e-12), size * 2 * np.pi * dt
            m = m * np.cos(angle) - np.cross(axis, m) * np.sin(angle) + axis * (axis @ m) * (1 - np.cos(angle))
            m[:2] *= exp(-dt / t2)
            m[2] = 1 - (1 - m[2]) * exp(-dt / t1)
        ends.append(m[2])
    return ends[0] - ends[1], ends[1]


def null_ti(pulse, t1, t2, off_hz, tr, busy):
    """TI, from the inversion's centre to the excitation's centre, at which a tissue has no signal.

    `busy`: time from the excitation to the last refocusing pulse, or to the end of a gradient echo's readout; Mz starts
    recovering after it. 0.69 * T1 is right only for a long TR, and each TR and echo train has its own answer."""
    a, b = inversion_effect(pulse, t1, t2, off_hz)
    half = pulse.shape_dur / 2

    def left(ti):
        before = 1 - exp(-(tr - busy - ti - half) / t1)
        return 1 - (1 - (a * before + b)) * exp(-(ti - half) / t1)

    low, high = half, tr - busy - half
    if high <= low or left(low) >= 0 or left(high) <= 0:
        raise ValueError(f"No TI nulls this tissue at TR {tr * 1e3:g} ms")
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if left(middle) < 0 else (low, middle)
    return low


def centred_readout(system, fov, n, bandwidth, channel="x"):
    """(gradient, adc) with sample n // 2 exactly on the middle of the flat top. `bandwidth` in Hz per pixel.

    Sample i is taken at delay + (i + 0.5) * dwell. Starting the ADC with the flat top therefore puts every sample half a
    step off, and the image rings and repeats with changed sign. Prephase by half of `gradient.area`."""
    raster = system.grad_raster_time
    dwell = round(1 / bandwidth / n / system.adc_raster_time) * system.adc_raster_time
    flat = ceil((n + 1) * dwell / raster - 1e-6) * raster  # one dwell to spare
    gradient = pp.make_trapezoid(channel, amplitude=1 / fov / dwell, flat_time=flat, system=system)
    delay = gradient.rise_time + flat / 2 - (n // 2 + 0.5) * dwell
    delay = round(delay / system.rf_raster_time) * system.rf_raster_time
    return gradient, pp.make_adc(n, dwell=dwell, delay=delay, system=system)


def start_up_shots(flip_degrees, tr, longest_t1, within=0.01):
    """Shots to play without ADC before a gradient echo is steady. The first lines are several times too bright without."""
    shrink = max(cos(radians(flip_degrees)), 0.0) * exp(-tr / longest_t1)
    return 1 if shrink <= within else ceil(log(within) / log(shrink))


def spoiling_phase(shot):
    """RF spoiling phase in radians. Give the same phase to the pulse and to the ADC of that shot."""
    return radians(117.0 * shot * (shot + 1) / 2 % 360)


def spin_depths(slice_thickness, layers=9):
    """z of the spins a spoiler of 4 turns across the slice needs. The number of layers must share no factor with the
    turns, or the leftovers line up again. With all spins at one depth, a z spoiler does nothing: spoil in the plane."""
    return ((np.arange(layers) + 0.5) / layers - 0.5) * slice_thickness
