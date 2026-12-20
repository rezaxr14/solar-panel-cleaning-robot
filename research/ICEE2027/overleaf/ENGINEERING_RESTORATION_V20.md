# V20 engineering restoration and critique response

## Decision

The obstacle-transition and gear-strength contributions were restored and developed. Neither topic was removed to avoid a reviewer concern. The manuscript now reports what the available analytical models support and separates those results from claims that would require physical testing or formal mechanical qualification.

## Obstacle/step transition

- Restored a 10-mm step-transition subsection, its free-body figure and a generated feasibility figure.
- The model couples local wheel/step contact normal, friction-cone feasibility, remaining-wheel traction and the shared-drive torque budget.
- A constant assistance force is solved over the complete prescribed 1-s pivot profile, not selected at one convenient instant.
- At 25 degrees, 25% local load, \(\mu=0.8\), 10 N external drag and a 1-s transition, the 0.7-N m torque-floor case is infeasible with 0.60-N m brush torque (assist lower bound 41.3 N; upper bound -19.7 N). Disengaging the brush branch gives 41.3–45.7 N. At the 2.39-N m motor nameplate torque, the same brush-engaged case also gives 41.3–45.7 N.
- The full 81-case sweep per motor/brush condition is retained in step_transition_v20.csv; the script repeats the calculation at 4,001 samples to check the 2,001-sample feasibility classification.
- The paper explicitly labels this a necessary-condition force screen, not proof of traversal. Chassis pitch, multi-wheel contact, impact, compliance, guide retention, clutch transients and the 50-mm lateral transition remain unvalidated.

## Gear tooth stresses

- Restored the stress-demand calculations and added the missing torque accounting at the brush take-off. Stage-2 pinion torque is 5*sqrt(0.85)*T_m - T_b; the brush torque is subtracted before the second mesh.
- Uses STEP-derived nominal widths (30 mm stage 1; 40 mm stage 2), the 18/90 stage-1 pair, existing 18/108 stage-2 pair and proposed 18/126 redesign.
- Reports 20-degree Lewis bending and pitch-point Hertz contact estimates with explicit Kd=1.5, E=210 GPa, nu=0.30, and a 50%-effective-width sensitivity.
- At 2.39 N m motor torque and 0.60 N m brush load, the full-width estimates are 40.9 MPa bending / 449.8 MPa pitch contact for stage 1 and 33.4 / 396.8 MPa for the selected stage 2. At 8.36 N m peak torque, the corresponding estimates are 143.1 / 841.2 MPa and 121.7 / 757.3 MPa.
- These are load-demand estimates, not allowable stresses. No safety factor or safe peak torque is claimed because the CAD does not specify material grade, hardness, heat treatment, manufacturing quality, root fillet, lubrication, alignment or life. The paper cites ISO 6336-2/-3 as the required full-rating route.

## Figure preservation

All ten graphics previously cited in V19 remain in the manuscript. Three mechanical figures were added: mechanics_refined.pdf, gear_strength_v20.pdf and step_shared_v20.pdf. The generated Overleaf archive is validated against the complete figure list. Historical figures and alternatives remain in the repository.

## Remaining work that requires hardware or missing specifications

1. Instrument the 10-mm step test and record per-wheel normal load, contact force, slip, wheel torque and guide retention.
2. Measure the actual clutch disengagement time and residual brush drag.
3. Obtain gear material, hardness, heat treatment, quality, lubrication, alignment and target life; then complete ISO 6336-2/-3 rating.
4. Verify the proposed 126-tooth gear centre distance and packaging in the revised assembly.
5. Measure cleaning torque, wheel/glass friction and wheel load distribution. These are not inferred from the screening scenarios.
