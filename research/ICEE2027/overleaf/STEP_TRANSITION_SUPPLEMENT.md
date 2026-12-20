# 10-mm obstacle-transition force screen — V20

## Purpose and scope

The obstacle-transition analysis is retained as a mechanical design contribution and is presented as a necessary-condition force screen. It is not a multibody simulation and does not prove that the complete robot traverses a step. The model considers a 30-mm-radius wheel, a 10-mm step, a prescribed rest-to-rest pivot, a constant hub-assist force, and a shared motor torque budget.

## Model

The initial pivot angle is

\[
\phi_0=\cos^{-1}\left(\frac{r-h}{r}\right)=48.2^\circ.
\]

A cubic rest-to-rest transition of duration \(T\) prescribes the wheel pivot coordinate \(q\). At each of 2,001 time samples, the calculation enforces positive wheel/step contact normal, a friction-cone limit with a 3% reserve, the remaining wheels' traction limit, and the total shared-drive torque limit after the brush branch and internal resistance are accounted for.

The local equivalent inertia is \(I_\ell=0.25\lambda m r^2\). The assist force is held constant over the transition and is found by intersecting all linear admissible intervals. The sweep uses a 25-degree grade, local load fractions 0.25/0.50/0.75, friction coefficients 0.6/0.8/1.0, external drag 10/17.5/25 N, durations 0.5/1/2 s, motor torque 0.7/2.39 N m, and brush torque 0.60/0 N m.

## Selected result

For \(\lambda=0.25\), \(\mu=0.8\), 10 N external drag and a 1-s pivot:

| Motor torque | Brush torque | Admissible assist interval | Result |
|---:|---:|---:|---|
| 0.70 N m | 0.60 N m | Empty (lower 41.3 N; upper -20.4 N) | Infeasible |
| 0.70 N m | 0 N m | 41.3–45.7 N | Feasible screen |
| 2.39 N m | 0.60 N m | 41.3–45.7 N | Feasible screen |

Across the 81 combinations of load fraction, friction, drag and duration, the 0.70-N m / 0.60-N m case has no feasible interval; the 0.70-N m brush-disengaged case has 11 feasible intervals. The selected result is conditional on the prescribed motion, load split, friction, drag and constant-assist assumption.

## Limits

The calculation does not resolve chassis pitch, simultaneous multi-wheel contact, impact, tire compliance, wheel slip transients, guide-wheel retention, clutch disengagement time or the 50-mm lateral guide transition. A feasible force interval is not evidence of a successful physical traversal. The prototype requires instrumented step testing before any traversal claim.
