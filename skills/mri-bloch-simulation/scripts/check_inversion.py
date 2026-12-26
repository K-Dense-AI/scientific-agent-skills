"""Why STIR needs an adiabatic pulse, and why a spoiler needs the right number of spin layers. Needs only numpy.

python check_inversion.py
"""

import numpy as np

GAMMA_HZ_PER_UT = 42.577
FAT_HZ = -220.0  # at 1.5 T


def bloch(b1_hz, dt, off_hz, t1, t2, start=(0.0, 0.0, 1.0)):
    """Magnetization after an RF waveform (complex, Hz), starting from equilibrium unless `start` is given."""
    m = np.array(start, float)
    for sample in b1_hz:
        b = np.array([sample.real, sample.imag, off_hz]) * 2 * np.pi * dt
        angle = np.linalg.norm(b)
        if angle:
            k = b / angle
            m = m * np.cos(angle) - np.cross(k, m) * np.sin(angle) + k * (k @ m) * (1 - np.cos(angle))
        m[:2] *= np.exp(-dt / t2)
        m[2] = 1 - (1 - m[2]) * np.exp(-dt / t1)
    return m


def hard(duration, dt=1e-6):
    n = round(duration / dt)
    return np.full(n, 0.5 / duration, complex), dt


def hyperbolic_secant(duration=15e-3, mu=6.0, beta=800.0, peak_ut=18.0, dt=4e-6):
    n = round(duration / dt)
    t = (np.arange(n) + 0.5) * dt - duration / 2
    sech = 1 / np.cosh(beta * t)
    return peak_ut * GAMMA_HZ_PER_UT * sech * np.exp(1j * mu * np.log(sech)), dt


def left_after_spoiler(layers, cycles):
    """Share of the transverse signal that survives, for evenly spaced layers across the slice."""
    z = (np.arange(layers) + 0.5) / layers - 0.5
    return abs(np.exp(2j * np.pi * cycles * z).mean())


def main():
    tissues = {  # T1, T2, off-resonance: typical 1.5 T values
        "water, long T2": (2.5, 0.300, 0.0),
        "muscle": (0.9, 0.047, 0.0),
        "fat": (0.35, 0.070, FAT_HZ),
    }
    pulses = {"hard, 0.4 ms": hard(0.4e-3), "hyperbolic secant, 15 ms": hyperbolic_secant()}
    print("After inversion; ideal is Mz -1, across 0")
    result = {}
    for pulse, (wave, dt) in pulses.items():
        for name, (t1, t2, off) in tissues.items():
            m = bloch(wave, dt, off, t1, t2)
            result[pulse, name] = m[2], np.hypot(m[0], m[1])
            print(f"  {pulse:26s} {name:15s} Mz {m[2]:+.3f}   across {result[pulse, name][1]:.3f}")

    print("\nThe same secant pulse when the transmit field is 10% off")
    for scale in (0.9, 1.1):
        wave, dt = hyperbolic_secant(peak_ut=18.0 * scale)
        m = bloch(wave, dt, FAT_HZ, *tissues["fat"][:2])
        print(f"  {scale:.0%} fat  Mz {m[2]:+.3f}   across {np.hypot(m[0], m[1]):.3f}")
        assert np.hypot(m[0], m[1]) < 0.02 and m[2] < -0.9, "not adiabatic: raise the peak"

    print("\nSignal left by a spoiler of 4 cycles across the slice")
    for layers in (1, 2, 4, 5, 8, 9):
        print(f"  {layers} layers: {left_after_spoiler(layers, 4):.2f}")
    # One subtlety: 8 layers share a factor with 4 cycles, yet one spoiler alone still cancels. Repeated spoilers add.
    print("After 2 repetitions (8 cycles): 8 layers", f"{left_after_spoiler(8, 8):.2f},", end=" ")
    print("5 layers", f"{left_after_spoiler(5, 8):.2f}")

    assert result["hard, 0.4 ms", "fat"][1] > 0.2, "a hard pulse should leave fat signal across"
    assert result["hyperbolic secant, 15 ms", "fat"][1] < 0.02
    assert left_after_spoiler(4, 4) > 0.99 and left_after_spoiler(5, 4) < 0.01
    assert left_after_spoiler(8, 8) > 0.99 and left_after_spoiler(5, 8) < 0.01


if __name__ == "__main__":
    main()
