# ICEE 2027 portal metadata draft

**Title:** Shared-Drive Design and Motion Control of an Inclined Photovoltaic Cleaning Robot

**Authors:** Reza Nadimi; Behrad Mashadi Zamani Jalayer; Alireza Rezaee

**Affiliation:** Department of Mechatronics, School of Intelligent Systems, College of Interdisciplinary Science and Technology, University of Tehran, Tehran, Iran

**Corresponding author:** Dr. Alireza Rezaee — arrezaee@ut.ac.ir

**Suggested topic:** Control Engineering

**Keywords:** photovoltaic cleaning robot; drivetrain sizing; traction constraints; path parameterization; semi-infinite optimization

**Abstract:**
An inclined photovoltaic cleaning robot must climb while rotating its brushes. In the design studied, one motor drives the wheels and brushes through a two-stage gearbox; brush torque therefore reduces the torque available for traction. We reconstructed the wheel and gear dimensions from the SolidWorks STEP files and checked all 36 geared-motor operating points listed in the project report. The CAD gives a 30:1 reduction and a 30-mm wheel radius, but none of the listed motors reaches the 1,592-rpm input speed required for 10 m/min. We therefore evaluate a catalog 400-W, 3,000-rpm AC servo. For an assumed aggregate 0.5-N m brush torque at the first-stage output, the factored 30:1 sizing point is 0.657 N m at 1,592 rpm (109.6 W), corresponding to 52% of rated torque, 27% of rated power, and 53% of rated speed. The calculated gear-ratio interval is 12.52:1–56.55:1 for this torque scenario and a 0.2-m/s² sizing acceleration. We then retime the prescribed paths using the shared-drive force limits. For the 40-s reference path, adaptive constraint exchange gives a 192.55-s traversal with a same-grid bound gap below 0.001%; at the coarse grid it uses 80.8% fewer constraint rows than 17-point collocation. An encoder-based disturbance observer meets the 1-mm peak-error target in all 96 nominal and 480 held-out simulations; the worst errors are 0.619 and 0.815 mm, respectively.

**Submission note:** the published initial-submission deadline (11 December 2026) has passed as of 20 December 2026. Obtain written confirmation of a late-submission window before attempting portal submission.
