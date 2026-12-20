# V18 change log

## Manuscript and design consistency
- Renamed the paper to state that the motion-control results are simulation-based.
- Made the 30:1/0.50 N m baseline and 35:1/0.60 N m selected candidate explicit in the architecture table and text.
- Updated the selected actuator operating point to 0.647 N m at 1,856.8 rpm and 125.8 W at 10 m/min under the stated steady-uphill condition.
- Added the 558 J gravitational-energy estimate for a 4.8 m downhill stroke.
- Re-ran the 28 s, 40 s and 47 s path retiming cases using the final 35:1, 0.60 N m parameters. All three same-grid brackets are below 0.00005%.

## Controller and localization
- Removed the superseded fixed-drag observer comparison from the main results; its figure remains in the post-reference illustrations.
- Retained the independently tuned PID comparison as the main controller benchmark.
- Added effective absolute-marker spacing sensitivity from 0.25 to 1.0 m, including the 500 ppm encoder scale error and combined load/lag/noise/delay case.

## Mechanical verification
- Clarified that the 126-tooth second-stage gear is proposed, not present in the original CAD; it retains the assumed 40 mm face width.
- Added ISO 6336-2/-3 references as the required final gear-rating route.
- Explicitly states that current Lewis/Hertz calculations are preliminary screens and do not establish a gear safety factor or allowable peak torque.
- Added the STEP directory option to the geometry extraction script.

## Validation
- Replaced the late manual `\\balance` call with automatic `flushend` column balancing; the final CI compile has no balance warning or overfull boxes.
- Added `validate_v18.py` to the GitHub Actions build. It checks figure/citation coverage and cross-checks retiming, marker-spacing, controller and obstacle-mode claims against the archived CSVs.
- Removed the empty temporary `.tmp` file from the Overleaf folder and excluded temporary files from the source archive.
- Recompiled the paper to 11 pages.
- Checked all 23 figure references and 14 bibliography citations.
- Cross-checked the final retiming, marker, controller and step-transition claims against the archived CSV files.
- Confirmed no unresolved LaTeX citations/references and no overfull boxes in the final compile.
