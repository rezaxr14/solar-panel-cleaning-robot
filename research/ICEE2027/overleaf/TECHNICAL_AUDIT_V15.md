# V15 technical audit

## Actuator and drivetrain

| Check | Result |
|---|---:|
| Motor | A6M80-750H2B1-M17, brake-equipped |
| Motor rated power / torque | 750 W / 2.39 N m |
| Motor peak torque / rated speed | 8.36 N m / 3000 rpm |
| Motor rated current / torque constant | 4.60 A / 0.52 N m/A |
| Holding brake | 3.20 N m, 24 V, 8.5 W |
| Drive | A6-750RS, 5.5 A continuous, 16.9 A max |
| Drive braking resistor | 50 ohm, 50 W; 22.41 J capacitor absorption |
| Gear stages | 5:1 brush take-off and 6:1 wheel stage; total 30:1 |
| Wheel radius / robot mass | 0.030 m / 28.01 kg |

For the 30:1, 0.5-N m aggregate brush-load case:

- Motor speed at 10 m/min: 1591.55 rpm.
- Factored motor torque: 0.65732 N m.
- Factored mechanical power: 109.55 W.
- Torque-constant-equivalent current: 1.264 A.
- Nameplate utilization: 27.5% torque, 14.6% power, 27.5% current, 53.1% speed.
- Factored steady-hold torque requirement at the 25-degree/0.5-N m design point: 0.657 N m; brake torque ratio: 4.9.
- Gravity-driven descent power at 25 degrees and 10 m/min: 19.4 W.

## Force envelope

At the worst uphill corner ($\alpha=25^\circ$, $\mu=0.8$, $\beta=0.75$, $R_i=15$ N), after the 3% reserve:

| Ratio | Brush torque | Motor speed | Factored torque demand | Reserved drive capacity | Feasibility |
|---:|---:|---:|---:|---:|---|
| 30:1 | 0.5 N m | 1592 rpm | 0.657 N m | 152.5 N | Feasible |
| 30:1 | 0.6 N m | 1592 rpm | 0.706 N m | 134.6 N | Infeasible at 0.7-N m floor |
| 35:1 | 0.6 N m | 1857 rpm | 0.647 N m | 159.5 N | Feasible |

Reserved traction capacity at this corner is 144.9 N. The 35:1 option is a design candidate, not an implemented gearbox. With a module-2, 18-tooth pinion, the 126-tooth wheel gear gives a 144-mm center distance.

## Path retiming

All retiming cases use the same 3%-reserved force envelope, $V_x=0.1667$ m/s, $A_x=1.0$ m/s$^2$, $V_z=1.5$ m/s, $A_z=2.0$ m/s$^2$, $V_\theta=10$ deg/s, and $A_\theta=60$ deg/s$^2$.

| Source path | Phase-wise dilation | Adaptive exchange | Reduction | Same-grid gap |
|---:|---:|---:|---:|---:|
| 28 s | 273.345 s | 187.350 s | 31.5% | 0.000041% |
| 40 s | 282.121 s | 193.544 s | 31.4% | 0.000042% |
| 47 s | 449.267 s | 292.767 s | 34.8% | 0.000043% |

At a 0.2-s grid:

- 17-point fixed collocation: 195.922 s, 30,600 rows, 0.0194% bracket.
- Adaptive exchange: 195.893 s, 5,953 rows, 0.000038% bracket, 2.18-s measured runtime.
- Adaptive exchange uses 80.5% fewer instantiated rows but is slower than the measured fixed-collocation run (0.60 s). Its demonstrated advantage is constraint economy and a tighter numerical bracket, not runtime.
- Independent two-pass reachability baseline: 210.48 s at 0.2-s/17 samples and 193.92 s at 0.05-s/17 samples. This is a local implementation following TOPP-RA structure, not the published TOPP-RA package.

## Feedback controller

The feedback reference uses the stricter $V_x=0.14$ m/s and $A_x=0.08$ m/s$^2$ limits, with a 0.152-m/s governor. The controller's force-lag model is 30 ms and the observer bandwidth is 35 s$^{-1}$.

At 1-ms integration, over 64 uncertainty vertices and 32 interior samples:

| Controller | Worst peak error | Worst RMS error | Cases within 1 mm |
|---|---:|---:|---:|
| Fixed midrange drag, second-order observer | 475.1 mm | 239.2 mm | 16/96 |
| Augmented-state observer with drag adaptation | 0.704 mm | 0.021 mm | 96/96 |

The proposed controller also passes 96/96 cases at a 2-ms integration step. The fixed-drag baseline is a matched-gain ablation, not an independently gain-optimized controller.

Stress tests use the same 96 mechanical cases per row:

| Plant force lag | Position disturbance | Encoder delay | Worst peak error | Passes |
|---:|---:|---:|---:|---:|
| 15 ms | 20 um | 0 ms | 0.614 mm | 96/96 |
| 25 ms | 20 um | 0 ms | 0.894 mm | 96/96 |
| 30 ms | 20 um | 0 ms | 1.152 mm | 80/96 |
| 20 ms | 50 um | 2 ms | 0.815 mm | 96/96 |
| 25 ms | 50 um | 2 ms | 1.023 mm | 93/96 |

## Build and code checks

- `main_submission.tex` and `main.tex` compile to a five-page IEEE two-column PDF.
- All citations resolve using `main_submission.bbl` / `main.bbl` and `references.bib`.
- No undefined citations or overfull boxes remain. A few underfull-box warnings remain without visible layout defects.
- `feedback_controller_v15.py`, `stress_feedback_v15.py`, `validate_shared_retime_v15.py`, `baselines_v15.py`, `motor_selection_v15.py`, `design_window.py`, and `step_assist_v12.py` generate the V15 result files.
- The 10-mm step-contact screen is supplementary only; it is not presented as a validated full-vehicle obstacle traversal.

## Non-validated assumptions

The 0.7-N m usable-torque floor, 0.5/0.6-N m brush-load cases, tire--glass friction interval, driven-load fraction, internal resistance, and actuator lag are modelling inputs. They are not prototype measurements. The longitudinal force model omits dynamic load transfer, detailed wheel slip, flexible brush contact, and thermal dynamics. The $z$ and $\theta$ axes are constrained kinematically, not by identified torque models.
