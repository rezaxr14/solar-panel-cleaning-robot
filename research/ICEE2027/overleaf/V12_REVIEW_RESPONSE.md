# V12 revision response

## Manuscript organization and writing

- Rewrote the abstract to state the engineering problem, the shared-drive coupling, the CAD and motor audit, the main numerical results, and the scope of the simulations.
- Rewrote the introduction to explain why brush torque, traction, and motor sizing must be treated together.
- Replaced the previous end-loaded figure layout. Figures 1–7 now appear beside the relevant discussion: robot architecture, force model, motor selection, gear-ratio window, step assistance, retiming comparison, and feedback results.
- Retained the older circular-wheel/obstacle illustration, alternative CAD views, and animation frames together as Figure 8 after the references.
- Removed the duplicate older mechanics illustration and the separate figure-selection workflow.

## Technical revisions

1. **Transmission:** STEP tooth geometry supports 5:1 and 6:1 stages, hence 30:1 overall. The report's 25.3:1 result comes from outside-diameter ratios.
2. **Original motors:** The 36 motor operating points in the Phase II report do not meet the required 1,592-rpm motor speed for 10 m/min with the 30:1 CAD ratio.
3. **Replacement candidate:** Added the catalog A6M60-400H2B1-M17 / A6-400RS operating-point check. At 30:1 and the assumed 0.5-N m referred brush load, the modeled requirement is 0.657 N m at 1,592 rpm, 109.6 W, and 1.29 A. The candidate is 220-V AC and is not presented as a drop-in battery-powered solution.
4. **Braking:** Clarified that the motor brake is a holding brake. The drive manual's external-resistor minimum and DC-link absorption are reported; resistor thermal sizing remains a design task.
5. **Gear-ratio interval:** Recomputed with the published candidate ratings. For the 0.5-N m brush scenario and 0.2-m/s^2 no-reserve sizing target, the interval is 12.52:1–56.55:1; the CAD ratio is inside it.
6. **Shared-drive sensitivity:** Kept the 0.7–1.0-N m derated torque interval explicit. With a 0.7-N m floor, the 30:1 case supports the 0.5-N m brush scenario; the 25.3:1 case does not.
7. **Step model:** Updated the local corner-pivot calculation and the assistance sweep. An admissible hub-assist interval exists in 24 of 27 combinations; three high-load/low-friction cases fail the remaining-wheel traction test.
8. **Feedback:** Re-ran the encoder-based controller using the candidate's 17-bit encoder resolution and 400-W drive ceiling. The maximum nominal peak error is 0.619 mm across 96 cases. The five held-out lag/noise/delay tests have a maximum peak error of 0.815 mm across 480 cases.
9. **Retiming claims:** The 192.55-s result is identified as the fine-grid no-brush path-retiming benchmark. Brush loading is assessed separately in the shared-drive sweep. The adaptive method is credited for its tighter same-grid bound and lower row count, not for lower runtime than reachability.

## Remaining work before a hardware-backed submission

- Confirm the 220-V supply/inverter or select a low-voltage motor with equivalent continuous torque and speed.
- Select and thermally validate the external braking resistor for the intended downhill duty cycle.
- Measure wheel--glass friction, driven-wheel normal-load share, and actual brush torque.
- Validate full-vehicle wheel contact, guide retention, and lateral transitions.
- Measure cleaning performance and energy per cleaned area.

The numerical claims in the paper are tied to the included scripts and CSV outputs. No physical prototype results are claimed.
