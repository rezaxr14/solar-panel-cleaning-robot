# V14 technical consistency audit

## Recomputed motor and drivetrain values

| Quantity | Recomputed value | Interpretation |
|---|---:|---|
| Wheel radius | 30 mm | STEP outer radius |
| Gear stages | 5:1 and 6:1 | Tooth-tip-face counts with standard spur-gear assumptions |
| Total reduction | 30:1 | CAD-derived inference; verify tooth features before manufacture |
| Wheel speed at 10 m/min | 53.05 rpm | 30-mm wheel |
| Motor input speed at 30:1 | 1,591.55 rpm | Required speed |
| Motor input speed at 25.3:1 | 1,342.21 rpm | Report ratio |
| Factored motor torque at 30:1, 0.5 N m brush torque | 0.65732 N m | Includes the 2.25 design factor |
| Factored mechanical power | 109.55 W | Sizing equivalent, not measured operating draw |
| Factored current equivalent | 1.289 A | Torque-constant conversion of factored torque; not measured current |
| Unfactored model torque/power/current | 0.292 N m / 48.69 W / 0.573 A | Model estimate before applying the 2.25 design factor |
| Catalog gear-ratio window | 12.52:1–56.55:1 | A6 rated torque, power and speed; 0.5 N m brush scenario; 0.2 m/s² sizing acceleration |

## Shared-drive force and path retiming

At the worst modeled uphill corner (`alpha=25 deg`, `mu=0.8`, `beta=0.75`, `Re=25 N`, `Ri=15 N`, `T*=0.7 N m`):

- Tire–glass traction capacity: 149.42 N.
- 30:1 motor-limited drive capacity at 0.5 N m first-stage brush torque: 157.25 N.
- The 30:1 case is therefore traction-limited at this brush-torque scenario.
- The 25.3:1 report ratio provides 123.50 N and cannot sustain uphill motion (`a+ = -0.629 m/s²`).
- At 0.6 N m first-stage brush torque, the 30:1 drive provides 138.81 N and is infeasible (`a+ = -0.083 m/s²`).

The MATLAB labels identify the longitudinal and vertical coordinates in metres, so the paper now reports only the physically calibrated $s_x=1$ cases. The fine-grid exchange solver was rerun with the transformed 30:1, 0.5 N m shared-drive parameters for all three source paths:

| Source duration | Retimed duration | Same-grid gap |
|---:|---:|---:|
| 28 s | 186.353 s | 0.0000441% |
| 40 s | 192.551 s | 0.0000432% |
| 47 s | 291.757 s | 0.0000432% |

At the 40-s coarse grid (`h=0.2 s`), adaptive exchange uses 5,866 total rows and gives 194.887521 s; 17-point fixed collocation uses 30,600 rows and gives 194.942207 s. The adaptive method uses 80.8% fewer rows, but its measured runtime is higher. The numerical brackets are floating-point, same-grid bounds, not exact-arithmetic certificates or unrestricted continuous-time optimality claims. Earlier unscaled-source sensitivity runs are not used to support the reported conclusions.

## Step and lateral-transition consistency

The step-contact screen now uses the same 0.7 N m lower-bound torque case as the robust path planner and applies a 3% reserve to both the assist-wheel torque and remaining-wheel traction limits.

| Motor torque ceiling | Feasible cases | Total cases |
|---:|---:|---:|
| 0.7 N m lower-bound case | 18 | 27 |
| 1.27 N m catalog rating | 24 | 27 |

At 50% local wheel load, `mu=0.8`, and a 1-s transition, the 0.7 N m case needs 42.5 N hub assistance; reserved traction from the remaining wheels is 96.6 N. All nine 75%-load cases exceed the local wheel-torque capacity at the 0.7 N m floor. The 1.27 N m sensitivity case has three failures at `mu=0.6` due to remaining-wheel traction. The model assumes equal motor torque split between the two drive wheels and is a local rigid-wheel model, not a full-vehicle contact simulation.

The report's lateral-guide load calculation gives 187.7 N. Applying its stated factor and 30-mm arm gives 16.0 N m, rather than 12.12 N m. The linkage Jacobian, efficiency and load sharing remain unmeasured; the 50-mm offset is a target, not a validated motion.

## Feedback results

- Controller reference path: 219.274 s with 3% reserves on the traction and motor-force envelopes, 0.15 m/s speed reference and 0.1 m/s² acceleration cap.
- Proposed encoder-based observer: worst peak error 0.619 mm across 96 nominal parameter cases.
- Held-out stress cases: worst peak error 0.815 mm; all 96 cases in each of five stress settings meet the 1-mm simulated target.
- These are reduced-order simulations, not hardware measurements.

## Source, formatting and rights checks

- The original MATLAB scripts label prismatic `x,z` trajectories in metres; the stored Simscape model routes them through unit-gain converters to metre-valued prismatic joints. The angular source is converted from degrees to radians.
- The vertical path limits are now labelled m/s and m/s², not generic source units.
- The motor's 24-V electromagnetic brake is a holding brake. The A6-400RS drive has a separate dynamic-braking function and specifies an external braking resistor.
- The project README records an unidentified third-party source for the base chassis CAD. CAD renders have been removed from the paper and Overleaf submission package; the paper explicitly disclaims authorship of that base geometry.
- `audit_v14.py` passes: all figure paths exist, citation keys are present, no undefined references or overfull boxes are reported, and both PDFs are US Letter.
