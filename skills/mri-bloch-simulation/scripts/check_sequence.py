"""Finds faults in a PyPulseq sequence that its timing check cannot see. Needs numpy and pypulseq, no Julia.

    from check_sequence import check
    check(seq, fov=0.2, n=64, dark=(0.288, 0.165, -220.0))

It plays the sequence on a few spins with the Bloch equations: every RF sample, every gradient. Use it on the final
sequence, with the settings the user will use, and again at the shortest TR. It assumes a 2D Cartesian scan with the
readout along x and phase encoding along y.

- `dark`: T1 (s), T2 (s) and off-resonance (Hz) of a tissue that should give no signal, such as fat in STIR.
- `depths`: z of the simulator's spins (m), if it has several through the slice. Leave it out for a flat phantom.
- `expected`: signal per unit of proton density that a formula gives at the centre of k-space, for `tissue`.
"""

from statistics import NormalDist

import numpy as np

GAMMA_HZ_PER_UT = 42.577


def _turns(block, duration):
    """For each axis, a function giving the gradient's area (1/m) from the block's start to a time."""
    result = []
    for axis in ("gx", "gy", "gz"):
        g = getattr(block, axis, None)
        if g is None:
            result.append(np.zeros_like)
            continue
        if g.type == "trap":
            t = np.cumsum([g.delay, g.rise_time, g.flat_time, g.fall_time])
            values = np.array([0, g.amplitude, g.amplitude, 0])
        else:
            t, values = g.delay + np.asarray(g.tt), np.asarray(g.waveform)
        grid = np.linspace(0, duration, 3001)
        wave = np.interp(grid, t, values, left=0, right=0)
        area = np.concatenate([[0], np.cumsum((wave[1:] + wave[:-1]) / 2 * np.diff(grid))])
        result.append(lambda time, grid=grid, area=area: np.interp(time, grid, area))
    return result


def _pulse(rf, areas, where, t1, t2, off_hz, step):
    """What an RF pulse does to each spin, as (matrix, vector): m becomes matrix @ m + vector. For phase offset 0."""
    # The columns are the three directions of m, and the recovery that is added whatever m is.
    m = np.tile(np.eye(3, 4), (len(where), 1, 1))
    count = max(25, int(np.ceil(rf.shape_dur / step)))
    dt = rf.shape_dur / count
    times = (np.arange(count) + 0.5) * dt
    wave = np.interp(times, rf.t, rf.signal.real) + 1j * np.interp(times, rf.t, rf.signal.imag)
    # Spins here turn by exp(-i 2 pi f t), as in KomaMRI, so a pulse aimed at f must turn the same way.
    wave = wave * np.exp(-2j * np.pi * rf.freq_offset * times)
    edges = rf.delay + np.arange(count + 1) * dt
    along = sum(np.diff(area(edges))[None, :] * where[:, i : i + 1] for i, area in enumerate(areas)) / dt + off_hz
    decay, recovery = np.exp(-dt / t2), np.exp(-dt / t1)
    for sample, z in zip(wave, along.T, strict=True):
        field = np.stack([np.full(len(z), sample.real), np.full(len(z), sample.imag), z], axis=1)
        size = np.maximum(np.sqrt((field**2).sum(axis=1)), 1e-12)
        x, y, z = (field / size[:, None]).T[:, :, None]
        cos, sin = np.cos(2 * np.pi * dt * size)[:, None], np.sin(2 * np.pi * dt * size)[:, None]
        a, b, c = m[:, 0], m[:, 1], m[:, 2]
        dot = (x * a + y * b + z * c) * (1 - cos)
        m = np.stack(
            [
                (a * cos - (y * c - z * b) * sin + x * dot) * decay,
                (b * cos - (z * a - x * c) * sin + y * dot) * decay,
                (c * cos - (x * b - y * a) * sin + z * dot) * recovery,
            ],
            axis=1,
        )
        m[:, 2, 3] += 1 - recovery
    return m[:, :, :3], m[:, :, 3]


def play(seq, positions, t1, t2, off_hz=0.0, step=10e-6):
    """Mean signal of spins at `positions` [spin, xyz] (m), as [readout, sample], with the ADC phase removed."""
    where = np.atleast_2d(np.asarray(positions, float))
    across, up = np.zeros(len(where), complex), np.ones(len(where))  # Mx + i My, and Mz
    readouts, blocks, pulses = [], {}, {}

    def turn(areas, start, ends):
        """Turning and T2 decay of each spin from `start` to each of `ends`."""
        ends = np.atleast_1d(ends)
        cycles = sum((area(ends) - area(start))[None, :] * where[:, i : i + 1] for i, area in enumerate(areas))
        return np.exp(-2j * np.pi * (off_hz * (ends - start) + cycles) - (ends - start) / t2)

    for number in range(1, len(seq.block_events) + 1):
        duration = seq.block_durations[number]
        key = (duration, *seq.block_events[number])
        if key not in blocks:  # sequences repeat a few blocks many times
            block = seq.get_block(number)
            areas = _turns(block, duration)
            rf, adc = getattr(block, "rf", None), getattr(block, "adc", None)
            before = during = samples = None
            now = 0.0
            if rf is not None:
                before = turn(areas, 0.0, rf.delay)[:, 0], np.exp(-rf.delay / t1)
                same = (duration, *seq.block_events[number][2:5], rf.signal.tobytes(), rf.freq_offset, rf.delay)
                if same not in pulses:  # RF spoiling changes only the phase, which is applied below
                    pulses[same] = _pulse(rf, areas, where, t1, t2, off_hz, step)
                during = *pulses[same], np.exp(1j * rf.phase_offset)
                now = rf.delay + rf.shape_dur
            elif adc is not None:
                times = adc.delay + (np.arange(int(adc.num_samples)) + 0.5) * adc.dwell
                receiver = adc.phase_offset - 2 * np.pi * adc.freq_offset * (times - adc.delay)
                samples = turn(areas, 0.0, times) * np.exp(-1j * receiver)
            blocks[key] = before, during, samples, turn(areas, now, duration)[:, 0], np.exp(-(duration - now) / t1)
        before, during, samples, after, recovery = blocks[key]
        if during is not None:
            across, up = across * before[0], 1 - (1 - up) * before[1]
            matrix, vector, phase = during
            turned = across * np.conj(phase)
            m = np.einsum("sij,sj->si", matrix, np.stack([turned.real, turned.imag, up], axis=1)) + vector
            across, up = (m[:, 0] + 1j * m[:, 1]) * phase, m[:, 2]
        elif samples is not None:
            readouts.append(across @ samples / len(where))
        across, up = across * after, 1 - (1 - up) * recovery
    return np.array(readouts)


def check(seq, fov, n, dark=None, tissue=(0.9, 0.05, 0.0), depths=(0.0,), expected=None, peak_ut=20.0):
    """Print one line per check and return the list of faults. An empty list is not proof that all is well."""
    faults, centre = [], n // 2

    def line(name, good, detail):
        print(f"{'[OK]' if good else '[FAULT]'} {name}: {detail}")
        if not good:
            faults.append(name)

    fine, errors = seq.check_timing()
    line("timing", fine, "passes" if fine else str(errors[0]))
    pulses = [seq.get_block(i).rf for i in seq.block_events if getattr(seq.get_block(i), "rf", None) is not None]
    peak = max(abs(rf.signal).max() for rf in pulses) / GAMMA_HZ_PER_UT
    line("peak B1", peak <= peak_ut * 1.01, f"{peak:.1f} of {peak_ut:g} microtesla")

    # Where in k-space the middle sample lies, from the phase between spins: one pixel apart to know which step, and
    # eight pixels apart for precision. These spins relax fast enough to forget the shot before and to escape an
    # inversion's null, but slowly enough to outlast the pulses and the echo time.
    pixel = fov / n
    tr = sum(seq.block_durations.values()) / max(1, sum(rf.use == "excitation" for rf in pulses))
    t2 = max(min(0.05, tr / 5), _echo_time(seq, 0, n) / 2)
    here = play(seq, [(0, 0, 0)], t2, t2)[:, centre]

    def steps(axis):
        near, far = (
            np.angle(play(seq, [np.eye(3)[axis] * pixel * d], t2, t2)[:, centre] / here) * n / (2 * np.pi * d)
            for d in (1, 8)
        )
        return far + np.round((near - far) / (n / 8)) * (n / 8)

    kx, lines = steps(0), steps(1)
    first = ", ".join(f"{abs(k):.2f}" for k in kx[:6])
    detail = f"sample {centre} of the first readouts lies {first} steps from k = 0 (more than 0.15 rings)"
    line("readout centre", np.median(abs(kx)) < 0.15, detail)
    middle = int(np.argmin(abs(lines)))
    found = len(set(np.round(lines).astype(int) % n))
    line("phase encoding", found == n, f"{found} different lines of {n}")

    spins, spread = _object(pixel, depths)
    if dark is not None:
        full = np.exp(-_echo_time(seq, middle, n) / dark[1])
        left = abs(play(seq, spins, *dark))
        # A quarter of the lines: leftovers often hide away from the centre and become stripes.
        worst = np.sort(left.max(axis=1))[-max(1, len(left) // 4) :].mean()
        line(
            "dark tissue, centre line",
            left[middle].max() < 0.05 * full,
            f"{left[middle].max() / full:.1%} of full signal",
        )
        line("dark tissue, other lines", worst < 0.05 * full, f"{worst / full:.1%} of full signal")
    else:
        signal = abs(play(seq, spins, *tissue))[:, centre] / spread(lines / n)
        echoes = max(1, round(len(signal) / n))  # per line: compare the same echo of the first and last lines
        change = signal[0] / signal[-echoes] - 1
        if not any(rf.use == "refocusing" for rf in pulses):  # an echo train changes from line to line by design
            line("steady from the first line", abs(change) < 0.1, f"first line {change:+.0%} against the last")
        if expected is not None:
            off = signal[middle] / expected - 1
            line("signal against the formula", abs(off) < 0.05, f"{off:+.1%}")
    if faults:
        print(f"{len(faults)} FAULT(S): the image will be wrong. Fix them, or tell the user which ones remain.")
    print("The simulator's own phantom, noise and reconstruction are not checked here.")
    return faults


def _object(pixel, depths, count=600):
    """Spins of a small soft-edged object, and its signal at a phase-encoding line in cycles per pixel.

    The spins have no regular spacing. On any grid, some ordinary spoiler brings neighbours back in phase and looks as if
    it did nothing. The object is narrow along y, so that the outer lines still have signal."""
    normal = np.vectorize(NormalDist().inv_cdf)
    i = np.arange(1, count + 1)
    x, y = normal((0.5 + i / 1.32471796) % 1), 0.35 * normal((0.5 + i / 1.32471796**2) % 1)
    spins = np.column_stack([x * pixel, y * pixel, np.resize(depths, count)])
    return spins, lambda cycles: abs(np.exp(2j * np.pi * np.outer(cycles, y)).mean(axis=1))


def _echo_time(seq, readout, n):
    """Time from the last excitation to the middle of a readout."""
    now, excitation, count = 0.0, 0.0, 0
    for number in range(1, len(seq.block_events) + 1):
        block = seq.get_block(number)
        rf, adc = getattr(block, "rf", None), getattr(block, "adc", None)
        if rf is not None and rf.use == "excitation":
            excitation = now + rf.delay + rf.shape_dur / 2
        if adc is not None:
            if count == readout:
                return now + adc.delay + (n // 2 + 0.5) * adc.dwell - excitation
            count += 1
        now += seq.block_durations[number]
    return 0.0
