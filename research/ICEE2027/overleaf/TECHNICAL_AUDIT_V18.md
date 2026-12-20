# V18 technical audit

- **Design configuration:** baseline 30:1 / 0.50 N m; selected candidate 35:1 / 0.60 N m.
- **Selected steady operating point:** 0.6471 N m at 1,856.8 rpm, 125.8 W, at 10 m/min and the stated worst steady-uphill condition.
- **Reserved acceleration:** 0.136068 m/s² for the final selected configuration.
- **Final-design path times:** 187.3496 s (28 s reference), 193.5441 s (40 s), 292.7672 s (47 s).
- **Same-grid gaps:** 0.0000412%, 0.0000424%, 0.0000429%.
- **Nominal PID/observer comparison:** 2.881/0.690 mm; 76.1% peak-error reduction.
- **500 ppm scale error, marker-assisted:** 0.690 mm peak; 96/96 nominal cases pass.
- **Combined lag/noise/delay/scale stress:** 1.367 mm peak; 80/96 pass at 1 ms, 80/96 at 2 ms.
- **Marker spacing sensitivity:** combined-stress pass counts 80, 80, 80 and 73 out of 96 for 0.25, 0.50, 0.75 and 1.00 m.
- **Step mode:** for 35:1, 0.7 N m, 25 degrees, 0.25 mass fraction, μ=0.8, 10 N external drag and 1 s pivot, the disengaged-brush assist interval is 41.285--45.723 N. With 0.60 N m brush torque, no interval exists.
- **Gear stress:** preliminary Lewis/Hertz estimates only. No material-based safety factor or peak torque approval is asserted.
- **Downhill energy:** approximately 558 J over a 4.8 m descent at 25 degrees; braking-resistor thermal duty remains unverified.

Validation script result: `PASS` for 23 figure references, 14 citations, 3 final-design retiming cases, 8 marker-spacing cases, and the controller/step claims.
