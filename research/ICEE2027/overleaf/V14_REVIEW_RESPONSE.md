# V14 revision record and unresolved reviewer risks

## Changes made

1. Reconciled the step-contact model with the 0.7 N m lower-bound torque case used in the robust path planner, including a 3% reserve on both motor and remaining-wheel force limits.
2. Reported both the conservative 0.7 N m case (18/27 feasible step cases) and the 1.27 N m catalog-rating sensitivity (24/27).
3. Updated the 1-s, 50%-load, `mu=0.8` step result to 42.5 N hub assistance versus 96.6 N reserved remaining-wheel traction.
4. Defined the assumed 0.5 N m brush torque as aggregate torque at the first-stage output.
5. Clarified that the 0.657 N m / 109.6 W / 1.29 A operating point is a factored sizing equivalent, not measured motor draw.
6. Distinguished the motor's 24-V holding brake from the drive's separate dynamic-braking function and external resistor.
7. Corrected vertical path-limit units to m/s and m/s² based on the MATLAB labels and Simscape joint units.
8. Removed CAD renders from the unidentified third-party base chassis. Figure 1 is a redrawn functional schematic; Figure 8 contains only project-generated conceptual obstacle illustrations.
9. Reran fine-grid shared-drive retiming for all 28-, 40- and 47-s source paths using the 30:1, 0.5 N m scenario.
10. Reran motor-selection, gear-window, feedback and five held-out stress analyses.
11. Added an executable consistency audit, a prototype measurement plan, portal metadata and a venue-specific submission-readiness checklist.

## Remaining technical risks

- The 0.5 N m first-stage brush torque is assumed; measure the aggregate brush shaft torque and unknown brush speed ratio.
- The A6 servo is a 220-V AC catalog candidate; verify the inverter/supply, motor torque-speed envelope, thermal duty, drive wiring and braking-resistor thermal rating.
- Wheel–glass friction and driven-wheel normal-load share are assumed; measure them on the intended glass surface.
- The step model is a local rigid-wheel model with equal torque split; validate the full-vehicle contact, guide retention, load transfer and clearance.
- The lateral linkage Jacobian and efficiency are unmeasured; the 50-mm offset is a target, not a demonstrated capability.
- The 1-mm tracking result is from a reduced-order simulation, not hardware.
- Cleaning efficiency and energy per cleaned area have not been measured.
- The base chassis CAD is documented by the project repository as originating from an unidentified third party. CAD renders were removed, but the authors should verify that extracted dimensions from the modified STEP assembly may be reported and add any required attribution.

## Submission risk

The ICEE 2027 published full-paper deadline is 11 December 2026. As of 20 December 2026, no extension or late-submission window has been verified. The 2027 portal must confirm eligibility before any upload. The seven-page candidate is one page over the six-page standard stated in the 2026 conference archive; 2027 page and fee rules need confirmation.
