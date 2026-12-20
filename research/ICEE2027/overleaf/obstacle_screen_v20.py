"""V20 shared-drive 10-mm step-transition force screen.

The model is a prescribed single-wheel pivot with constant assistance P.
It is a necessary-condition screen, not a multibody traversal simulation.
"""
from pathlib import Path
import csv
import math
import numpy as np

ROOT = Path(__file__).resolve().parent
MASS, GRAVITY, WHEEL_RADIUS, STEP_HEIGHT = 28.01, 9.81, 0.030, 0.010
ETA, ETA1, TOTAL_RATIO, FIRST_RATIO = 0.85, math.sqrt(0.85), 35.0, 5.0
DESIGN_FACTOR, INTERNAL_RESISTANCE_N, RESERVE = 2.25, 15.0, 0.97
EQUIVALENT_INERTIA_FACTOR = 0.25


def step_screen(motor_torque, brush_torque, grade_deg, load_fraction,
                friction, duration, external_drag, samples=2001):
    grade = math.radians(grade_deg)
    phi0 = math.acos((WHEEL_RADIUS - STEP_HEIGHT) / WHEEL_RADIUS)
    s = np.linspace(0.0, 1.0, samples)
    q = phi0 * (3.0 * s**2 - 2.0 * s**3)
    omega = phi0 * (6.0 * s - 6.0 * s**2) / duration
    alpha = phi0 * (6.0 - 12.0 * s) / duration**2
    phi = phi0 - q
    local_mass = load_fraction * MASS
    local_weight = local_mass * GRAVITY
    chassis_accel = WHEEL_RADIUS * (np.cos(phi) * alpha + np.sin(phi) * omega**2)
    tangent_0 = local_mass * WHEEL_RADIUS * alpha + local_weight * np.sin(grade + phi)
    tangent_1 = -np.cos(phi)
    normal_0 = local_weight * np.cos(grade + phi) - local_mass * WHEEL_RADIUS * omega**2
    normal_1 = np.sin(phi)
    inertia = EQUIVALENT_INERTIA_FACTOR * local_mass * WHEEL_RADIUS**2
    torque_0 = inertia * alpha + WHEEL_RADIUS * tangent_0
    torque_1 = WHEEL_RADIUS * tangent_1
    assist_0 = (
        (1.0 - load_fraction) * MASS
        * (GRAVITY * math.sin(grade) + chassis_accel)
        + external_drag
    )
    assist_1 = np.ones_like(s)
    assist_cap = RESERVE * friction * (1.0 - load_fraction) * MASS * GRAVITY * math.cos(grade)
    wheel_torque_cap = RESERVE * (
        ETA * TOTAL_RATIO
        * (motor_torque - DESIGN_FACTOR * brush_torque / (FIRST_RATIO * ETA1))
        / DESIGN_FACTOR
        - INTERNAL_RESISTANCE_N * WHEEL_RADIUS
    )
    lower, upper = 0.0, math.inf

    def constrain(coefficient, bound):
        nonlocal lower, upper
        coefficient, bound = np.broadcast_arrays(coefficient, bound)
        if np.any((np.abs(coefficient) < 1e-12) & (bound < 0.0)):
            lower, upper = 1.0, 0.0
            return
        pos, neg = coefficient > 1e-12, coefficient < -1e-12
        if pos.any():
            upper = min(upper, float(np.min(bound[pos] / coefficient[pos])))
        if neg.any():
            lower = max(lower, float(np.max(bound[neg] / coefficient[neg])))

    constrain(-normal_1, normal_0 - 1e-6)
    for sign in (-1.0, 1.0):
        constrain(
            sign * tangent_1 - RESERVE * friction * normal_1,
            RESERVE * friction * normal_0 - sign * tangent_0,
        )
        constrain(sign * assist_1, assist_cap - sign * assist_0)
        for force_sign in (-1.0, 1.0):
            constrain(
                sign * torque_1 + force_sign * WHEEL_RADIUS * assist_1,
                wheel_torque_cap - sign * torque_0 - force_sign * WHEEL_RADIUS * assist_0,
            )

    feasible = bool(upper >= lower and upper >= 0.0)
    midpoint = 0.5 * (lower + upper) if feasible and math.isfinite(upper) else (
        lower if feasible else math.nan
    )
    if feasible:
        normal = normal_0 + normal_1 * midpoint
        tangent = tangent_0 + tangent_1 * midpoint
        assist = assist_0 + assist_1 * midpoint
        torque = torque_0 + torque_1 * midpoint
        contact_util = float(np.max(np.abs(tangent) / np.maximum(RESERVE * friction * normal, 1e-12)))
        traction_util = float(np.max(np.abs(assist) / max(assist_cap, 1e-12)))
        torque_util = float(np.max(
            (np.abs(torque) + WHEEL_RADIUS * np.abs(assist)) / max(wheel_torque_cap, 1e-12)
        ))
        min_normal = float(np.min(normal))
    else:
        contact_util = traction_util = torque_util = min_normal = math.nan

    return {
        "ratio": TOTAL_RATIO, "brush_torque_Nm": brush_torque,
        "motor_torque_Nm": motor_torque, "grade_deg": grade_deg,
        "local_load_fraction": load_fraction, "friction_mu": friction,
        "duration_s": duration, "external_drag_N": external_drag,
        "samples": samples, "assist_lower_N": lower, "assist_upper_N": upper,
        "feasible": feasible, "wheel_torque_cap_Nm": wheel_torque_cap,
        "assist_midpoint_N": midpoint, "minimum_contact_normal_N": min_normal,
        "maximum_contact_friction_utilization": contact_util,
        "maximum_remaining_traction_utilization": traction_util,
        "maximum_shared_torque_utilization": torque_util,
    }


def main():
    rows = []
    for brush in (0.60, 0.0):
        for motor in (0.70, 2.39):
            for drag in (10.0, 17.5, 25.0):
                for load in (0.25, 0.50, 0.75):
                    for mu in (0.60, 0.80, 1.00):
                        for duration in (0.5, 1.0, 2.0):
                            row = step_screen(motor, brush, 25.0, load, mu, duration, drag, 2001)
                            refined = step_screen(motor, brush, 25.0, load, mu, duration, drag, 4001)
                            assert row["feasible"] == refined["feasible"], (row, refined)
                            if row["feasible"]:
                                assert abs(row["assist_lower_N"] - refined["assist_lower_N"]) < 0.05
                                assert abs(row["assist_upper_N"] - refined["assist_upper_N"]) < 0.05
                            rows.append(row)
    with (ROOT / "step_transition_v20.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for motor in (0.70, 2.39):
        for brush in (0.60, 0.0):
            subset = [r for r in rows if r["motor_torque_Nm"] == motor and r["brush_torque_Nm"] == brush]
            print({"motor_torque_Nm": motor, "brush_torque_Nm": brush,
                   "feasible_cases": sum(r["feasible"] for r in subset), "total_cases": len(subset)})
    for row in (
        step_screen(0.70, 0.60, 25.0, 0.25, 0.80, 1.0, 10.0),
        step_screen(0.70, 0.00, 25.0, 0.25, 0.80, 1.0, 10.0),
        step_screen(2.39, 0.60, 25.0, 0.25, 0.80, 1.0, 10.0),
    ):
        print("selected step case", row)


if __name__ == "__main__":
    main()
