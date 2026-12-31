---
name: neuralfoil
description: Predicts 2D airfoil (wing section) lift, drag, pitching moment, transition and boundary-layer data in Python with NeuralFoil, a fast neural-network alternative to XFoil that needs no binary and always returns an answer. Use for airfoil polars, CL/CD/CM against angle of attack and Reynolds number, maximum L/D, comparing NACA or UIUC airfoils, analyzing .dat coordinate files, section data for propeller, rotor, wind-turbine and blade-element (BEM) codes or flight simulators, and gradient-based airfoil shape optimization, instead of scripting XFoil or writing a panel method.
license: MIT
compatibility: Requires Python 3.11+, neuralfoil 0.4.2+ and aerosandbox 4.6+, whose install brings NumPy, SciPy and CasADi. Runs offline, on the CPU. An XFoil binary is optional, to verify optimized shapes.
metadata:
  version: "1.0"
  skill-author: Peter Sharpe
---

# NeuralFoil

NeuralFoil is a neural network trained on XFoil results. It gives the viscous, subsonic
aerodynamics of a single airfoil section, close to what XFoil would give, in about a
millisecond, and it takes whole arrays of operating points.

## When to use

- Polars and section coefficients of any single-element airfoil, up to Mach 0.7 or the airfoil's
  critical Mach number, whichever is lower.
- Section data for blade-element, lifting-line or flight-simulation codes.
- Airfoil comparison, selection and shape optimization.

Use something else for a whole wing or airplane (the AeroSandbox library, which uses NeuralFoil
for its sections), for multi-element airfoils, and for transonic flow with shocks (RANS CFD).

## Install

```bash
uv pip install "neuralfoil>=0.4.2" "aerosandbox>=4.6"
```

The examples below were tested with NeuralFoil 0.4.10 and AeroSandbox 4.6.2.

## Quick start

```python
import numpy as np
import neuralfoil as nf

alpha = np.linspace(-5, 15, 41)  # degrees
aero = nf.get_aero_from_airfoil("naca2412", alpha=alpha, Re=1e6)

print(" alpha      CL       CD       CM  confidence")
for row in zip(alpha, aero["CL"], aero["CD"], aero["CM"], aero["analysis_confidence"]):
    print("{:6.1f} {:7.4f} {:8.5f} {:8.4f} {:8.3f}".format(*row))

best = np.argmax(aero["CL"] / aero["CD"])
print(f"Best L/D: {aero['CL'][best] / aero['CD'][best]:.1f} at alpha = {alpha[best]:.1f} deg")
```

## Inputs

NeuralFoil has four functions. Pick the one that matches the geometry you have:

| Geometry | Call |
|---|---|
| Name: any NACA 4-digit airfoil, or one from the UIUC database (`"e387"`, `"sd7037"`, `"dae11"`) | `nf.get_aero_from_airfoil(airfoil="e387", ...)` |
| `.dat` file, in Selig or Lednicer order | `nf.get_aero_from_dat_file(filename=..., ...)` |
| Array of x, y points in Selig order: from the upper trailing edge, around the leading edge, to the lower trailing edge | `nf.get_aero_from_coordinates(coordinates=..., ...)` |
| CST (Kulfan) weights, 8 per side | `nf.get_aero_from_kulfan_parameters(kulfan_parameters=..., ...)` |

**Names** in the database are UIUC file names: the NACA 63-415 is `"n63415"`, the NACA 65-410 is
`"naca65410"`, and the NACA 23012 is `"naca23012"`. Some common wind-turbine airfoils are missing,
such as the NREL S-series and the FFA-W3 family. An unknown name raises a `ValueError`: then get
the airfoil's coordinates, or ask the user for them. Do not use a similar airfoil, or coordinates
from memory, without saying so. The NREL airfoils are not on the UIUC website either, but
airfoiltools.com has them: `http://airfoiltools.com/airfoil/seligdatfile?airfoil=s809-nr`.

All four take the same operating conditions:

- `alpha`: angle of attack in degrees.
- `Re`: Reynolds number based on the chord, `density * speed * chord / viscosity`.
- `mach`: Mach number, 0 by default.
- `n_crit`: transition criterion, 9 by default (an average wind tunnel). Use about 5 for
  turbulent flow, such as a propeller in a wake. XFoil's manual gives 12 to 14 for sailplanes, but
  fits to measured transition are lower: about 7 to 8.5 on smooth wings above `Re = 1e6`, and 8.5 to
  12 for laminar separation bubbles at lower Reynolds numbers.
- `xtr_upper`, `xtr_lower`: x/c of a boundary-layer trip. The default, 1, means no trip.
- `model_size`: `"xsmall"`, `"small"`, `"medium"`, `"large"` (default) or `"xlarge"`. Keep the
  default unless speed matters, or you need the closest agreement with XFoil (`"xlarge"`).

Each of these except `model_size` can be an array, and arrays broadcast as in NumPy. In
`get_aero_from_airfoil()`, a list of airfoils counts as an array with one entry per airfoil: with
`alpha[:, None]`, it gives a table of angles by airfoils. Do not loop over operating points: one call
with 10,000 points is far faster than 10,000 calls.

## Outputs

Results have the shape of the inputs, broadcast together: numbers if they are all scalars, otherwise
arrays.

| Key | Meaning |
|---|---|
| `"CL"`, `"CD"`, `"CM"` | Lift, drag and moment coefficients; the moment is about the quarter chord, positive nose-up |
| `"analysis_confidence"` | 0 to 1: how likely XFoil is to converge at this point, lowered for unusual shapes and conditions |
| `"transition"` | `["upper"]` and `["lower"]`: x/c where the boundary layer becomes turbulent |
| `"boundary_layer"` | Only with `include_boundary_layer=True`: `["upper"]` and `["lower"]`, each with `"theta"` (momentum thickness / chord), `"H"` (shape factor) and `"ue_over_vinf"` (edge velocity ratio), at the 32 stations x/c = `nf.bl_x_points`: the last dimension of each array |

The incompressible pressure coefficient is `1 - ue_over_vinf**2`.

## Recipes

### Table over angle of attack and Reynolds number

```python
import numpy as np
import neuralfoil as nf

alpha = np.linspace(-10, 15, 51)
Re = np.geomspace(2e4, 2e5, 8)

aero = nf.get_aero_from_airfoil("sd7037", alpha=alpha[:, None], Re=Re)
CL, CD = aero["CL"], aero["CD"]  # shape (51, 8): rows are alpha, columns are Re
```

A blade-element code often needs no table: in each iteration, make one call with the arrays of
`alpha` and `Re` of all blade elements.

```python
import neuralfoil as nf


def section_coefficients(alpha, Re):
    aero = nf.get_aero_from_airfoil("sd7037", alpha=alpha, Re=Re, n_crit=5)
    return aero["CL"], aero["CD"]


CL, CD = section_coefficients(alpha=[2.0, 5.0, 8.0], Re=[4e4, 8e4, 1.2e5])
```

### Compare airfoils at a design lift coefficient

```python
import numpy as np
import neuralfoil as nf

alpha = np.linspace(-4, 20, 241)
for name in ["naca2412", "naca4412", "e387", "sd7037", "clarky"]:
    aero = nf.get_aero_from_airfoil(name, alpha=alpha, Re=3e5)
    # Interpolate where the lift first reaches 0.8. Past stall it can reach it again, at a high drag.
    first = np.argmax(aero["CL"] >= 0.8)
    segment = slice(first - 1, first + 1)
    CD = np.interp(0.8, aero["CL"][segment], aero["CD"][segment]) if first > 0 else np.nan
    print(f"{name:10s} CD = {CD:.5f} at CL = 0.8")  # nan: no angle in this range gives this lift
```

To search the whole database instead, use AeroSandbox (`import aerosandbox as asb`):
`asb.find_airfoils(CL=0.8, Re=3e5, min_thickness=0.12)` gives a pandas table of the airfoils that meet
the limits, sorted by drag, in under a minute.

### Optimize an airfoil shape

NeuralFoil accepts CasADi variables, so AeroSandbox's optimizer gets exact gradients. This
minimizes drag at a fixed lift coefficient, for a section at least 12% thick:

```python
import aerosandbox as asb
import aerosandbox.numpy as np
import neuralfoil as nf

start = asb.KulfanAirfoil("naca2412")
opti = asb.Opti()
airfoil = asb.KulfanAirfoil(
    name="Optimized",
    upper_weights=opti.variable(init_guess=start.upper_weights, lower_bound=-0.25, upper_bound=0.5),
    lower_weights=opti.variable(init_guess=start.lower_weights, lower_bound=-0.5, upper_bound=0.25),
    leading_edge_weight=opti.variable(init_guess=start.leading_edge_weight, lower_bound=-1, upper_bound=1),
    TE_thickness=0,
)
alpha = opti.variable(init_guess=5, lower_bound=-5, upper_bound=15)


def wiggliness(airfoil):
    return sum(np.sum(np.diff(np.diff(w)) ** 2) for w in (airfoil.upper_weights, airfoil.lower_weights))


aero = nf.get_aero_from_kulfan_parameters(airfoil.kulfan_parameters, alpha=alpha, Re=5e5)
opti.subject_to([
    aero["CL"] == 0.8,
    aero["analysis_confidence"] > 0.9,
    np.max(airfoil.local_thickness()) >= 0.12,
    airfoil.local_thickness() > 0,
    airfoil.local_thickness(x_over_c=0.9) >= 0.01,  # A trailing edge that can be built
    airfoil.upper_weights[0] > 0.05,  # A rounded leading edge
    airfoil.lower_weights[0] < -0.05,
    wiggliness(airfoil) < 2 * wiggliness(start),
])
opti.minimize(aero["CD"])
sol = opti.solve(verbose=False)

airfoil, alpha = sol(airfoil), sol(alpha)
print(f"CD = {float(sol(aero['CD'])):.5f} at alpha = {float(alpha):.2f} deg")
print(airfoil.coordinates)  # An array of x, y points in Selig order, not a method
airfoil.write_dat("optimized.dat")
```

- Keep every constraint above. Without them an optimizer finds shapes that look good only to the
  network: wavy, too thin, or unlike anything it was trained on.
- Use `"medium"` or `"large"` here, not `"xlarge"`, which optimizers exploit more often.
- A design for one operating point often performs poorly close to it: the drag of the example above is
  27% higher 1.5 degrees past the design angle. Pass arrays of `alpha`, with one target lift
  coefficient each, and minimize the mean drag.
- If the aircraft has to trim the pitching moment, limit it, for example with
  `aero["CM"] >= -0.05` (nose-down is negative).
- Verify the result with XFoil if it is installed, at the same angle of attack:
  `asb.XFoil(airfoil=airfoil.to_airfoil(), Re=5e5).alpha(alpha)`. XFoil's drag can be up to about 15%
  higher, and its lift coefficient can differ by 0.05. Empty arrays mean that XFoil did not converge:
  try an angle 0.1 degrees away.

## Check the results

1. **Range.** The training data covers angles of attack up to about 40 degrees, Mach 0 to 0.7,
   and mostly Reynolds numbers from 1e3 to 1e8. NeuralFoil answers outside that range too, but
   the answer can be wrong by orders of magnitude.
2. **Confidence.** Look at `analysis_confidence` before you report a number. A low value means that
   XFoil itself would probably not converge there, or that the shape is unusual. A high value does
   not prove accuracy: it can stay near 1 past stall and above the critical Mach number.
3. **Stall.** Like XFoil, NeuralFoil tends to predict a maximum lift that is too high. Treat
   points near and beyond maximum lift as rough.
4. **Drag.** `CD` is the drag of the section only: friction and pressure drag, without the induced
   drag of a wing. Above the airfoil's critical Mach number it also lacks the wave drag.

For stall, all 360 degrees, or speeds near the critical Mach number, call
`asb.Airfoil(name).get_aero_from_neuralfoil(alpha_deg=alpha, Re=Re, mach=mach)` from AeroSandbox. It
adds a post-stall model and wave drag, and returns the critical Mach number as `"mach_crit"`. Its
default size is `"medium"`, its `analysis_confidence` ignores the Mach number, and some of its keys
differ, such as `"Top_Xtr"` for `["transition"]["upper"]`.

## References

- Documentation: https://peterdsharpe.github.io/NeuralFoil/
- Code: https://github.com/peterdsharpe/NeuralFoil
- Method and validation: https://arxiv.org/abs/2503.16323
- AeroSandbox: https://github.com/peterdsharpe/AeroSandbox
