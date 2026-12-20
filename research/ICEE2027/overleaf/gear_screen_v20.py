"""V20 preliminary Lewis/Hertz gear stress-demand screen; not an ISO/AGMA rating."""
from pathlib import Path
import csv
import math

ROOT = Path(__file__).resolve().parent
ETA1 = math.sqrt(0.85)
DYNAMIC_FACTOR = 1.5
PRESSURE_ANGLE = math.radians(20.0)
YOUNG_MODULUS_MPA = 210000.0
POISSON_RATIO = 0.30
FIRST_STAGE_RATIO = 5.0


def gear_pair(stage_label, stage, ratio, zp, zg, module, face_width,
              motor_torque, brush_torque, face_fraction):
    pinion_torque = motor_torque if stage == 1 else (
        FIRST_STAGE_RATIO * ETA1 * motor_torque - brush_torque
    )
    if pinion_torque <= 0.0:
        raise ValueError("Non-positive transmitted torque")
    rp, rg = module * zp / 2.0, module * zg / 2.0
    width = face_width * face_fraction
    tangential = DYNAMIC_FACTOR * 1000.0 * pinion_torque / rp
    normal = tangential / math.cos(PRESSURE_ANGLE)
    lewis_factor = math.pi * (0.154 - 0.912 / zp)
    bending = tangential / (width * module * lewis_factor)
    equiv_radius = math.sin(PRESSURE_ANGLE) * rp * rg / (rp + rg)
    equiv_modulus = YOUNG_MODULUS_MPA / (2.0 * (1.0 - POISSON_RATIO**2))
    hertz = math.sqrt(normal * equiv_modulus / (math.pi * width * equiv_radius))
    contact_ratio = (
        math.sqrt((rp + module)**2 - (rp * math.cos(PRESSURE_ANGLE))**2)
        + math.sqrt((rg + module)**2 - (rg * math.cos(PRESSURE_ANGLE))**2)
        - (rp + rg) * math.sin(PRESSURE_ANGLE)
    ) / (math.pi * module * math.cos(PRESSURE_ANGLE))
    return {
        "stage_label": stage_label, "stage": stage, "ratio": ratio,
        "motor_torque_Nm": motor_torque, "brush_torque_Nm": brush_torque,
        "pinion_torque_Nm": pinion_torque, "pinion_teeth": zp, "gear_teeth": zg,
        "module_mm": module, "nominal_face_width_mm": face_width,
        "face_width_fraction": face_fraction, "effective_face_width_mm": width,
        "dynamic_factor": DYNAMIC_FACTOR, "pressure_angle_deg": 20.0,
        "assumed_young_modulus_MPa": YOUNG_MODULUS_MPA,
        "assumed_poisson_ratio": POISSON_RATIO,
        "mesh_tangential_N": tangential, "mesh_normal_N": normal,
        "lewis_form_factor": lewis_factor, "lewis_bending_MPa": bending,
        "pitch_hertz_MPa": hertz, "contact_ratio": contact_ratio,
        "center_distance_mm": module * (zp + zg) / 2.0,
    }


def main():
    rows = []
    for motor in (0.70, 2.39, 8.36):
        for brush in (0.60, 0.0):
            for width_fraction in (1.0, 0.5):
                rows.append(gear_pair("Stage 1 (5:1)", 1, 5.0, 18, 90, 1.0, 30.0,
                                      motor, brush, width_fraction))
                rows.append(gear_pair("Stage 2 baseline (6:1)", 2, 6.0, 18, 108, 2.0, 40.0,
                                      motor, brush, width_fraction))
                rows.append(gear_pair("Stage 2 redesign (7:1)", 2, 7.0, 18, 126, 2.0, 40.0,
                                      motor, brush, width_fraction))
    with (ROOT / "gear_screen_v20.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        if row["brush_torque_Nm"] == 0.60 and row["face_width_fraction"] == 1.0:
            print(row)


if __name__ == "__main__":
    main()
