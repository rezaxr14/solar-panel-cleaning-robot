# V7 revision audit

| Previous issue | V7 response |
|---|---|
| Original reports inaccessible | Both original reports read; equations, motor catalog, power takeoff and design targets traced in ENGINEERING_AUDIT.md. |
| CAD pictures missing from downloadable paper | Original cropped SolidWorks render and exposed dual-brush assembly in Fig. 1; source and regeneration script included. |
| Wheel radius and reduction unverified | STEP topology and XML center distances support 30 mm and 30:1; discrepancy with report retained rather than silently changed. |
| Motor torque-speed evidence absent | Phase II catalog's 36 rated operating points transcribed and plotted. No listed variant meets target speed with either reduction. |
| Shared brush/wheel drive not coupled | First-stage torque allocation and transmission force capacity derived; six brush torque levels and two ratios evaluated, five feasible cases optimized and seven rejected. |
| Lateral servo torque inconsistent | Original expression gives 16.04 N m, not 12.12 N m, under the report's assumed geometry. |
| Simscape source audit not executed locally | audit_slx.py run against exact uploaded SLX; JSON retained. No dynamic simulation is claimed. |
| Weak retiming comparison | V6 adaptive exchange and same-grid lower/upper numerical bounds retained, clearly distinguished from conditional redesign analysis. |
| No physical validation / 1 mm target | Still unresolved; original reduced-order tracking benchmark does not meet 1 mm. Actual motor, brush, contact and sensor characterization required. |

The manuscript's central result is now a physically grounded rejection of the original catalog-drive operating point and a conditional design/retiming feasibility framework, rather than an unsupported claim that the existing design works. A 0.7-N m replacement torque floor and 0.5-N m brush load are illustrative study assumptions, not measured values. Six pages compiled successfully; official ICEE-specific formatting and third-party CAD attribution still require author verification.

## V8 revisions

The analytical gear-ratio interval now incorporates torque, power, speed and traction jointly. The 30:1 shared-drive tracking test replaces the older no-brush-only tracking paragraph with a 512-run numerical comparison and reports both error improvement and speed violations. The original mechanism animation frames are included. Authorship and the college affiliation are updated; coauthor approval is required before submission. See `VALIDATION_V8.md`.
