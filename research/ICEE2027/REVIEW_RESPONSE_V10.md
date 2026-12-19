# V10 revision record

The paper body and references are followed directly by all illustrations. No figure-selection macros or separate atlas are needed. Dr. Alireza Rezaee remains corresponding author; the college affiliation is unchanged.

| V9 objection | V10 response and status |
|---|---|
| Novelty and weak baselines | Shared-drive design is the focus. Independent TOPP-RA-style backward/forward implementation on matched cells, three repeats, 3/9/17 samples at two grids. A fair comparison with the upstream TOPP-RA package remains distinct from this independent adaptation. |
| Motor not identified | Reject catalog motor; derive joint torque/speed/power and hypothetical 24-V four-quadrant electrical envelope, current, copper loss and braking sink requirement. Vendor selection and thermal characterization remain open. |
| Narrow traction margin | Keep 3% force reserve; reference acceleration capped at 0.1 m/s² (below 0.136 robust reserved bound). Explicit longitudinal heading and grade assumption. Wheel-load and friction measurements remain open. |
| Brush dynamics | Correctly distinguish brush-height belt from rotational transmission. Derive rotation-rate and turns-per-metre constraints, and rate-independent rotation dose. Actual rotational ratio and brush contact/dust performance still require measurement. |
| Ideal feedback and speed violations | Encoder-based friction/extended-state observer, reference preview, conservative force saturation, velocity-dependent governor. 576 nominal tests (3 controllers × 96 cases × 2 time steps), 480 additional stress tests (5 settings × 96 cases). At 1 ms worst nominal peak 0.626 mm; all 96 pass. Worst stress peak 0.806 mm; all 480 pass speed and peak error tests. Model lag 20 ms; actual lag 15–30 ms, deterministic 20–50 μm noise, 0–2 ms delay. Gains selected in the numerical study; no independent hardware identification. |
| Frame calibration | Explicit grade/heading formula and source-clock policy; original versus conditioned paths separated. Actual compiled joint-frame trace still needed. |
| Obstacle crossing | Rigid-wheel pivot dynamic inverse model, contact normal and tangential constraints; 10/36 sampled scenarios feasible. A 10 mm step requires other-wheel assistance under studied loads. This is not a full contact-aware vehicle simulation. Lateral servo arithmetic and Jacobian requirement retained. |
| Numerical bounds | Explicit fixed-grid and floating-point scope; retain exact polynomial extrema and independent reachability comparison. Formal interval arithmetic, jerk limits and general continuous-time proof not claimed. |
| Cleaning effectiveness and hardware validation | Distinguish rotational coverage proxy and absolute shaft-work estimate from measured dust removal and electrical energy. Physical/Simscape contact validation remains required. |

No experiment, motor data, cleaning efficiency or approval has been invented. This is a numerical study. The next indispensable checks are motor/brake sizing from actual datasheets and bench data, full contact model or instrumented robot, and author approval, publication rights and official conference submission requirements. The original announced deadline was 11 December 2026; extension not verified. The working draft is six IEEE-style body/reference pages plus three full-width figure pages for later selection.
