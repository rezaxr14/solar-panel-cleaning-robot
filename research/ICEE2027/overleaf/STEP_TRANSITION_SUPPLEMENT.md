# Supplementary engineering screen: 10-mm step transition

This calculation is retained as a separate design screen and is not part of the main V15 path-planning contribution.

## Model scope

The model represents one rigid wheel rotating about a local contact pivot while a horizontal hub-assist force is applied. It includes the local supported-load fraction, wheel inertia, a friction-cone check, normal-contact positivity, and the available per-wheel torque from the shared drivetrain. It is not a full multibody model and does not represent flexible tire deformation, multi-wheel load transfer, chassis pitch, contact transients, or a physical step experiment.

## V15 screen

The sweep covers:

- 10-mm step height;
- local wheel-load fractions 0.25, 0.50, and 0.75;
- friction coefficients 0.6, 0.8, and 1.0;
- transition durations 0.5, 1.0, and 2.0 s;
- 3% force reserve;
- 0.7-N m conservative usable-torque floor and 2.39-N m 750-W motor rating.

The 0.7-N m floor gives 18 feasible cases out of 27 across all load/friction/duration combinations. The 2.39-N m nameplate case gives 24/27. For the 1-s cases, the counts are 6/9 and 8/9, respectively. The remaining infeasible cases are associated with the remaining-wheel traction cap at high local load and low friction, not simply with motor torque.

The assist-force search uses a 0.1-N grid. Results are screening values; the actual mechanism must be instrumented and tested. The 50-mm lateral-offset mechanism is not represented by this step model and requires a separate kinematic and contact analysis.
