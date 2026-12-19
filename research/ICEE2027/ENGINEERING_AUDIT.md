# Source-based engineering audit (V7)

## Inputs and traceability
- Uploaded archive `solarPanel_Reza_Behrad.zip`; both Phase I and Phase II Persian reports (DOCX/PDF), SolidWorks parts and assembly, PICS, and MATLAB files inspected. The local SLX has Git blob SHA-1 `cb3287c24aa3155fb3b3378e5cb02cfd7c73ac4b`, matching the released binary.
- Phase II report: equations 2-3 through 2-18 (gravity, obstacle resistance, wheel and transmission sizing); Fig. 2-2 (`word/media/image4.png`, embedded ZYTD-520 12/24 V catalog table); eqs. 2-24 through 2-47 (step and lateral wheel); section 3-2-2 (brush takeoff at first stage); eqs. 2-49 through 2-53 (encoder); SolidWorks capture `PICS/22.png` (28.010099669 kg, including hidden components; coordinate origin and axes are not yet calibrated to contact frames).
- STEP source files `MATLAB/Wheel_Default_sldprt.STEP`, `Pinion 1_Default_sldprt.STEP`, `Gear 1_Default_sldprt.STEP`, `Pinion 2_Default_sldprt.STEP`, `Gear 2_Default_sldprt.STEP`. `engineering_audit.py` counts ADVANCED_FACE entities on cylindrical surfaces at each outer radius; `cad_geometry.csv` records results and SHA-256 hashes of the uploaded bytes. Git checkout text normalization may change hashes but should not change geometric counts.
- The original CAD chassis has unidentified third-party provenance per the repository README. Confirm publication rights/credit before submission; original figures are not represented as photographs of a prototype.

## Reconciliation
| Quantity | Report | Recomputed / source finding |
|---|---|---|
| Wheel radius | 60 mm in initial sizing, 30 mm elsewhere | STEP outer radius 30 mm |
| Gear 1 / pinion 1 | 92/20 | 90/18 tooth-tip faces; inferred module 1 mm, center distance 54 mm |
| Gear 2 / pinion 2 | 220/40 | 108/18 tooth-tip faces; inferred module 2 mm, center distance 126 mm |
| Custom reduction | 25.3:1 | 30:1 CAD inference, conditional on the paired standard spur geometry |
| Factored wheel torque | 18.98 N m per wheel (calculation uses 60 mm, divides by two) | 18.99 N m **total** at 30 mm for the 632.86-N factored load; allocation between wheels depends on drivetrain and normal loads |
| Lateral servo design torque | 12.12 N m | (187.7 N × 0.03 m + 1.5 N m) × 2.25 = 16.04 N m under the report's assumed load/pivot model |
| Encoder quantization | 0.062 mm | 0.0621 mm at 25.3:1, 0.0524 mm at 30:1, assuming the 120-slot encoder is on the custom input shaft. Quantization is not positioning accuracy. |

Tooth-count inference uses outer tip-face topology plus the standard full-depth addendum assumption and independent shaft-center distances from Assem1.xml. The actual pair tooth counts should be confirmed in the CAD gear feature definitions before manufacturing. The report's two-stage ratios divide outside diameters, which do not equal pitch-diameter ratios for standard external spur gears. The scripts use 25.4; that differs from both the report and the inferred CAD geometry.

## Actuation incompatibility and required redesign
The Phase II catalog screenshot lists 18 internal gear ratios at each of two voltages. The 36 rated output torque/speed pairs are transcribed in `motor_catalog.csv`, with kgf cm converted by 0.0980665. These are discrete catalog operating points, not a measured motor curve. Highest listed no-load geared-output speed is 555 rpm; highest listed rated speed is 460 rpm. At 10 m/min and 30-mm wheel radius, custom input speed is 1342 rpm for 25.3:1 and 1592 rpm for 30:1. No listed candidate satisfies either speed demand; at 555 rpm the travel speeds are 4.13 and 3.49 m/min, respectively. The largest catalog rated mechanical power point is 2.27 W; gravity-only input power at target speed is 22.77 W with 85% efficiency even before applying design factors or brush loads. No assertion about overload or a different motor variant follows from the table.

Phase I's preliminary BOM mentions a 150-W geared motor at 60–100 rpm; that speed would also be incompatible if coupled to the full custom reduction. Re-select the input-shaft motor/transmission as one system instead of using a motor's torque rating alone. A 0.7 N m continuous output floor at 1592 rpm requires 116.7 W mechanical output; this is a hypothetical design criterion, not a vendor product or electrical rating. Equation (4) in the manuscript requires the wheel and aggregate brush torque simultaneously. For the worst steady uphill loads of the study and an illustrative 0.5 N m first-stage brush torque, 30:1 requires 0.657 N m at 1592 rpm; 25.3:1 requires 0.755 N m at 1342 rpm. The former passes the conditional 0.7-N m envelope, the latter fails. The 0.5 N m is motivated by the report's pulley sizing (25 N × 20 mm); actual aggregate cleaning-brush shaft torque is unknown. No two separate forces or mechanical power streams have been treated as free energy.

## Validation priorities
1. Confirm exact gear tooth counts and stage takeoff arrangement in SolidWorks, actual motor part number, gearbox ratio, rated speed/torque/current, permissible braking and thermal ratings.
2. Measure steady and transient brush torque at expected contact pressure, speed and surface contamination, separating rolling resistance from internal drivetrain losses.
3. Measure normal loads at each wheel on a 0–25-degree fixture; identify dry and dusty traction coefficients, not just an assumed friction range.
4. Rebuild unsupported gear/path/lock constraints, make the drive torque-actuated, add contact and friction models, and log wheel force, slip, drive/brush torque, displacement and current. The provided SLX is prescribed-motion and cannot validate these metrics without modification and execution.
5. Evaluate the 10-mm step and 50-mm lateral offset with retention, load-transfer and clearance checks. Verify stop distance with the actual braking envelope and sensor latency before relying on edge detection.
6. Measure cleaned area, dust removal and electrical energy. The paper is a numerical design feasibility study until such measurements exist.

The animation videos are optional for the current study: they could illustrate prescribed geometry or show a unique scenario, but cannot replace saved quantitative force/torque/contact logs.
