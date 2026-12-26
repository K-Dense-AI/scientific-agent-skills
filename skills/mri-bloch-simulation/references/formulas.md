# Formulas

All times in seconds. Each holds for ideal pulses and pixels of one tissue.

## Signal

| Sequence | Signal per unit of proton density |
| --- | --- |
| Spin echo, TR much longer than TE | (1 − e^(−(TR − D)/T1)) · e^(−TE/T2), where D is the time from excitation to the last refocusing pulse, whose repeated pulses keep Mz near zero |
| Inversion recovery | \|1 − 2e^(−TI/T1) + e^(−(TR − D)/T1)\| · e^(−TE/T2) |
| Spoiled gradient echo | sin α · (1 − E1) / (1 − E1 cos α) · e^(−TE/T2*), with E1 = e^(−TR/T1) |

Magnitude images show a tissue that is still inverted as bright as one that has recovered.

## Inversion time that nulls a tissue

    TI = T1 · ln( 2 / (1 + e^(−(TR − D)/T1)) )

It tends to 0.69 · T1 only for TR much longer than T1. Each TR and echo train has its own null, so a search over protocols must not change TR and keep TI.

If the pulse inverts only partly, so that Mz after = a · Mz before + b with a near −1, use that in the recovery instead of −1.

The fat T1 you choose sets the answer: published 1.5 T values run from about 260 to 350 ms, which moves the null from about 180 to 243 ms. Name the source.

## Gradient echo

- Flip angle with the most signal (Ernst): cos α = e^(−TR/T1).
- The distance to the steady state shrinks by cos α · e^(−TR/T1) in every shot. Shots to come within 1%: ln 0.01 / ln(cos α · e^(−TR/T1)), rounded up.
- RF spoiling: phase of shot n = 117° · n(n + 1)/2, applied to the pulse and to the ADC.

## Noise, SNR and fat shift

- SNR ∝ voxel volume · √(phase lines · NEX / bandwidth per pixel).
- Fat shift in pixels = 220 Hz / bandwidth per pixel, at 1.5 T.
- Scan time = TR · (start-up shots + NEX · phase lines / ETL) · passes.

## Hyperbolic secant inversion

Amplitude A · sech(βt), phase μ · ln(sech(βt)). It sweeps μβ/π Hz. The adiabatic condition is A well above √μ · β / γ. For 1.5 T, μ = 6, β = 800 /s, 15 ms and an 18 µT peak covers water and fat, at about 2.5 times the threshold (Silver et al., Phys. Rev. A 31 (1985) 2753). Check your own values with `scripts/check_inversion.py`.
