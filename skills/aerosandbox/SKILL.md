---
name: aerosandbox
description: Sizes, analyzes and optimizes airplanes in Python with AeroSandbox, a library of aerodynamics (vortex lattice, viscous drag, airfoil polars), stability, propulsion, weight and atmosphere models with a gradient-based optimizer. Use for any script about an airplane, UAV, RC plane, glider or wing, such as sizing, lift, drag and spanwise loading, static margin and center of gravity, stability derivatives, trim, dynamic modes, motor, propeller and battery choice, endurance, range, glide and climb performance, or airfoil choice and shape, instead of writing textbook formulas, a vortex lattice or a SciPy optimization by hand.
license: MIT
compatibility: Requires Python 3.11+ and aerosandbox 4.6+, whose install brings NumPy, SciPy, CasADi, pandas, Matplotlib and NeuralFoil. Runs offline, on the CPU. AVL and XFoil binaries are optional, to verify results.
metadata:
  version: "1.0"
  skill-author: Peter Sharpe
---

# AeroSandbox

AeroSandbox is a library for the design of aircraft: aerodynamics, stability, propulsion, weights, structures and flight mechanics. Most of its models work inside its optimizer, which gets exact gradients from them.

## When to use

- Size or optimize an airplane, UAV, RC plane, glider or wing.
- Analyze a given one: lift, drag, loads along the span, stability derivatives, neutral point, trim, dynamic modes.
- Choose an airfoil, or a motor, a propeller and a battery.
- Compute range, endurance, fuel, climb and glide, or optimize a trajectory.

For a single airfoil, the smaller library NeuralFoil is enough. For separated or transonic flow in detail, use CFD (RANS), and for a detailed structure, finite elements.

## Install

```bash
uv pip install "aerosandbox>=4.6"  # aerosandbox[full] adds 3D drawing and CAD export
```

```python
import aerosandbox as asb
import aerosandbox.numpy as np  # instead of numpy wherever optimization variables flow through
```

The code below was tested with AeroSandbox 4.6.2. Units are SI. Angles of attack, sideslip and control deflections are in degrees. Geometry axes: x aft, y right, z up.

## Complete scripts

The installed package contains tested scripts for common questions. This prints their folder:

```bash
python -c "import aerosandbox; print(aerosandbox.__path__[0] + '/.agents/skills/aerosandbox/examples')"
```

If one of them answers the question at hand, read it first, then copy it and change its inputs. The text at its top says what it assumes and leaves out, and it ends with a second calculation that checks the result. They are also on [GitHub](https://github.com/peterdsharpe/AeroSandbox/tree/main/aerosandbox/.agents/skills/aerosandbox/examples).

| Script | Question it answers |
|---|---|
| `size_electric_uav.py` | How do I size a small electric fixed-wing UAV for a given payload and flight time? |
| `motor_propeller_battery.py` | Which motor, propeller and battery does my electric airplane need? |
| `choose_airfoil.py` | Which airfoil should my airplane use? |
| `swept_wing_lift_distribution.py` | How is the lift spread over my wing, what drag does that cause, and where does it stall? |
| `stability_and_static_margin.py` | What are my airplane's stability derivatives, neutral point and static margin? |
| `trim_and_dynamic_modes.py` | Which elevator deflection trims my airplane at each speed, and does it settle by itself? |
| `flying_wing_center_of_gravity.py` | Where should I put the center of gravity of a flying wing? |
| `minimum_time_climb.py` | What is the fastest way to climb to a given altitude? |
| `range_and_fuel.py` | How far does my airplane fly, and how much fuel or battery does that take? |
| `hand_launched_glider.py` | Which wing area and aspect ratio give a hand-launched glider the lowest sink rate? |
| `glide_into_headwind.py` | How far can a sailplane glide into a headwind, and how fast should it fly? |

## Which tool

| Task | Use | Know this |
|---|---|---|
| Whole airplane: lift, drag, stability derivatives, neutral point | `asb.AeroBuildup(airplane, op_point).run()` or `.run_with_stability_derivatives()` | Viscous; includes fuselages and the wing's downwash on the tail. Takes arrays of operating points. A low `analysis_confidence` means that an airfoil is outside the range that the model knows. A high one does not rule out stall: sweep `alpha_deg` to find it. For small airplanes (Reynolds numbers below 2e5), pass `model_size="medium"`. |
| Lift along the span, induced drag, bending moment, where a wing stalls | `vlm = asb.VortexLatticeMethod(airplane, op_point)`, `vlm.run()`, `vlm.get_spanwise_loads(wing, include_stall_margin=True)` | Lift is inviscid. `CD` and `D` are the induced drag only, unless you pass `include_profile_drag=True`; do so to judge a winglet or a longer span. Leaves out fuselages. |
| Trim: angle of attack, elevator, thrust | `asb.Trim(airplane=, op_point=, mass_props=, controls=["Elevator"])` | Gives `.op_point.alpha_deg`, `.deflections_deg["Elevator"]`, `.thrust`, `.static_margin`; with an array of velocities, for all of them. For a flying wing, compare with `analysis=functools.partial(asb.VortexLatticeMethod, include_profile_drag=True)`: with sweep, the default is inaccurate for elevons, and a lattice leaves out the friction that matters on small wings. |
| Phugoid, short period, Dutch roll | `asb.get_modes(trim.airplane, trim.op_point, mass_props, aero)` | Trim first; `aero` is from `AeroBuildup(trim.airplane, trim.op_point).run_with_stability_derivatives()`. |
| Mass, center of gravity, inertia | `airplane.mass_properties(density=, areal_density=)`, `asb.MassProperties(mass=, x_cg=, Ixx=, ...)` | Add them up with `+`. |
| Airfoil CL, CD, CM | `asb.Airfoil("naca2412").get_aero_from_neuralfoil(alpha_deg=, Re=, mach=)` | Viscous; takes arrays; works inside an optimization. |
| Choose an airfoil | `asb.find_airfoils(CL=, Re=, min_thickness=)` | Ranks a database of 2,174 airfoils by drag, in about 20 s. |
| Motor, propeller, battery | `motor_propeller_battery_performance(...)` in `aerosandbox.library.propulsion_electric`, with `asb.Propeller.from_diameter_and_pitch(diameter, pitch)` | Speed, current and power for a given thrust or throttle. |
| Range, endurance, fuel | `asb.Mission(drag=, fuel_flow=)`, or `electric_power=` | Climb, cruise and descent as segments. Each input is a function: `drag(op_point, lift)`, `fuel_flow(op_point, thrust)`, `electric_power(op_point, thrust)`. |
| Trajectories | `asb.DynamicsPointMass2DSpeedGamma`, `asb.DynamicsRigidBody3DBodyEuler`, ... | You supply the forces: `add_force(*aero["F_w"], axes="wind")` from an analysis, or `add_force(Fx=-drag, Fz=-lift, axes="wind")` (always name the axes: the default differs between classes), and `add_gravity_force()`. Add thrust yourself. Rigid bodies also need `add_moment(*aero["M_b"], axes="body")`, with `xyz_ref` at the center of gravity. Then call `constrain_derivatives(opti, time)`. Wind, body and Earth axes have z down, so altitude is `-z_e`. |
| Sizing, any optimization | `asb.Opti` | Below. Almost everything in this table works inside it, but not `find_airfoils`, or the flutter and divergence speeds in `aerosandbox.structures`. Pass `opti=opti` to `asb.Trim` and `motor_propeller_battery_performance`. |
| Atmosphere, weights, engines, structures | `asb.Atmosphere(altitude=)`, `aerosandbox.library.*`, `aerosandbox.structures.*` | |

`help(asb.Trim)` and the like say what a tool includes and leaves out, with an example that runs.

Results for airplanes are dictionaries: `CL`, `CD`, `Cm`, `L`, `D`. (For airfoils, the moment coefficient is `CM`.) `run_with_stability_derivatives()` adds derivatives such as `CLa` and `Cma`, per radian, and the neutral point `x_np`. The static margin is `(x_np - airplane.xyz_ref[0]) / airplane.c_ref`, so set `xyz_ref` to the center of gravity (the default is the origin). For a flying wing, or a small airplane whose tail flies at a Reynolds number around 1e5 or below, compare `x_np` without fuselages to that of `VortexLatticeMethod`: they can differ by 10% of the chord, and the smaller static margin is the safe one. `x_np` also moves with `alpha_deg` and the speed, by several percent of the chord: to place the center of gravity, take its smallest value over all flight conditions (arrays work), not the one in cruise. `s_ref`, `c_ref` and `b_ref`, the reference area, chord and span, are attributes, not methods.

## Geometry

```python
wing = asb.Wing(
    name="Wing",
    symmetric=True,  # mirrored about y = 0
    xsecs=[  # root to tip
        asb.WingXSec(xyz_le=[0, 0, 0], chord=0.3, airfoil=asb.Airfoil("sd7037")),
        asb.WingXSec(xyz_le=[0.05, 1, 0], chord=0.2, airfoil=asb.Airfoil("sd7037")),
    ],
)
fuselage = asb.Fuselage(
    name="Fuselage",
    xsecs=[  # nose to tail; xyz_c is the center of each circular section
        asb.FuselageXSec(xyz_c=[-0.3, 0, 0], radius=0),
        asb.FuselageXSec(xyz_c=[0, 0, 0], radius=0.05),
        asb.FuselageXSec(xyz_c=[1, 0, 0], radius=0.02),
    ],
)
airplane = asb.Airplane(  # xyz_ref: center of gravity
    wings=[wing], fuselages=[fuselage], xyz_ref=[0.08, 0, 0]
)
aero = asb.VortexLatticeMethod(airplane, asb.OperatingPoint(velocity=15, alpha_deg=3)).run()
```

An aileron, elevator or flap belongs to a cross-section and runs to the next one outboard: `asb.WingXSec(..., control_surfaces=[asb.ControlSurface(name="Elevator", hinge_point=0.75, deflection_deg=-5, symmetric=True)])`. A positive deflection is trailing edge down, in degrees; ailerons have `symmetric=False`.

## Optimization

```python
opti = asb.Opti()
span = opti.variable(init_guess=2, lower_bound=0.5, upper_bound=3)
chord = opti.variable(init_guess=0.2, lower_bound=0.05)
speed = opti.variable(init_guess=15, log_transform=True)  # for positive quantities
alpha = opti.variable(init_guess=5, lower_bound=-5, upper_bound=12)

atmo = asb.Atmosphere(altitude=0)
Re = atmo.density() * speed * chord / atmo.dynamic_viscosity()
aero = asb.Airfoil("sd7037").get_aero_from_neuralfoil(alpha_deg=alpha, Re=Re)
q = 0.5 * atmo.density() * speed**2
CD = aero["CD"] + 0.015 + aero["CL"] ** 2 / (np.pi * 0.9 * span / chord)

opti.subject_to([q * span * chord * aero["CL"] >= 40, span / chord <= 14])
opti.minimize(q * span * chord * CD * speed)  # Power to fly
sol = opti.solve(verbose=False)
print(sol(span), sol(chord), sol(speed))  # sol(x) works on numbers, lists, and whole Airplane objects
```

Any input above, geometry included, can be a variable. Variables have no value until the solve, so in the model, use `np.where`, `np.minimum` and `np.maximum` instead of `if`, `min` and `max`. Make sure something bounds the design (without the span limit above, a bigger wing is always better). If a solve fails, `print(opti.check())` finds mistakes in the model, and `print(opti.explain_infeasibility())` names constraints that conflict, seen from your guesses. If neither helps, improve the guesses, try many with `opti.solve_multistart()`, or log-transform positive quantities (for values between about 1 and 1000, also try them with `scale=1`).

For a trajectory, make each state a variable with `n_vars=N`, time a `np.linspace(0, t_final, N)` with `t_final` a variable, and check the result with `dyn.simulate()` or a finer mesh.

## Check the results

1. **Stall.** Sweep `alpha_deg`, and check that `CL` still rises at your operating point. Below an `analysis_confidence` of about 0.8, the airfoil's shape, angle or Reynolds number is unusual: say so when you report the number. A high value does not rule out stall.
2. **Maximum lift** is often 10 to 30% too high (measured with NACA airfoils), so the real stall speed is higher.
3. **Stability.** For an airplane with a fuselage, `AeroBuildup` finds too little yaw stability (`Cnb`). Propellers are left out, and make an airplane less stable if they are ahead of the center of gravity.
4. **Optimized designs.** Look at which variables ended at a bound: there, your limit decided, not the physics. Vary the most uncertain inputs, and see `sol.sensitivity_report()` for the parameters that matter.
5. **Second opinion.** Compare one number with a hand formula or with another method, as the scripts do.

## References

- Code: https://github.com/peterdsharpe/AeroSandbox
- Book, with a page for each script: https://peterdsharpe.github.io/AeroSandbox/
