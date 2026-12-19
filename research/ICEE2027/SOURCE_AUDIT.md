# Repository evidence audit

Source: https://github.com/rezaxr14/solar-panel-cleaning-robot (main branch as inspected on 20 Dec 2026).

## Imported geometry and model units

`MATLAB/Assem1.xml`, Git blob `8392c066f0004e53e854106c2ab8680d7b2c81db`, contains these root declarations:

```xml
<ModelUnits mass="kilogram" length="meter"/>
<DataUnits mass="kilogram" length="meter"/>
```

The `SOLAR PANEL-2` and `ind_SOLAR PANEL-1` root instance origins have translations (-2.6203064668251228, 0.07765744289163512, 0.1300286076388939) and (-0.30530646682512375, 0.077657442891592932, 0.13002860763892632), respectively, in metres. Their x separation is 2.315 m. Within the gear assembly, `Gear 2-1`, `Gear 1-1` / `Pinion 2-1`, and `Pinion 1-1` have y origins 0.02731874466398, 0.15331874955702, and 0.20731874951864 m, giving successive offsets of approximately 126 and 54 mm. These are origin offsets, not independently verified pitch-circle geometry. The supplementary vector plot `figures/cad_metadata.pdf` shows them without inventing physical dimensions.

The XML includes UnknownConstraint elements named PathMate2, GearMate1, GearMate4 and Lock1. `MATLAB/Assem1_error.txt` (blob `be33e7abe15d1535b3fcdcc5950aecfbca6f71ca`) additionally reports unsupported Tangent5 and Lock1 constraint geometry. This is evidence of import limitations, not proof that the subsequent Simulink model was never repaired. Inspect the final SLX model and its input physical-signal converters before asserting contact-aware or metre-scale motion.

## Released paths

- `MATLAB/calulate_trajectory.m`: 28 s; `9f4263147969feb98b0179fb91bde82f5b459583`.
- `MATLAB/modifiedcalulate_trajectory.m`: 40 s; `593aafb7da2c5be1004e0ee026e892bd7df2bc2d`.
- `MATLAB/final2.m`: 47 s; `cafe0eca7462104f01a137d667a250bb09663762`.
- `MATLAB/final.m`: excluded because source waypoint times decrease from 19 s to 16 s.

The new Python analysis conditions the PCHIP endpoint derivatives to zero; the result is therefore a conditioned reconstruction, not the unmodified MATLAB trajectory. The README reports 25.3:1 reduction while several MATLAB scripts use 25.4:1; the paper uses 25.3:1 as the stated design reduction. The README reports 28.01 kg, but the analysis has not independently summed the full CAD mass properties. The original images and Persian reports were not transferred into the runtime; do not claim the vector schematic is an original CAD render. The reported nominal torque cannot be interpreted as a continuous motor torque at 1342 rpm without the exact motor variant and datasheet.
