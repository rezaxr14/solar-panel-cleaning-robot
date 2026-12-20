"""Re-run path-retiming baselines on the selected 35:1 / 0.60 N m envelope.

The comparison uses identical spline cells and the same robust force constraints
for adaptive exchange, fixed collocation, and a two-pass reachability baseline.
"""
import csv
import time
from pathlib import Path

from analyze import phase_data
from exchange import exchange_run
from fixed_collocation import fixed_phase
from reachability import two_pass
from validate_shared_retime_v15 import capacities

ROOT = Path(__file__).resolve().parent


def main():
    params, traction, drive, a_lower, a_upper = capacities(35.0, 5.0, 0.60)
    common = dict(
        traction_capacity_N=traction,
        drive_capacity_N=drive,
        uphill_accel_limit_m_s2=a_upper,
    )
    rows = []

    for step in (0.20, 0.05):
        phases = phase_data(40, 1.0, params, step)
        cell_count = sum(len(pieces) for _, pieces in phases)

        # Fixed 17-point collocation on the same path cells and force envelope.
        start = time.perf_counter()
        fixed_lower = fixed_upper = 0.0
        fixed_rows = 0
        fixed_speed = fixed_accel = 0.0
        for _, pieces in phases:
            lower, upper, speed_ratio, accel_ratio, nrows = fixed_phase(
                pieces, 17
            )
            fixed_lower += lower
            fixed_upper += upper
            fixed_rows += nrows
            fixed_speed = max(fixed_speed, speed_ratio)
            fixed_accel = max(fixed_accel, accel_ratio)
        fixed_runtime = time.perf_counter() - start
        rows.append(dict(
            method="fixed_collocation", step_s=step, nodes=17,
            raw_duration_s=fixed_lower, feasible_duration_s=fixed_upper,
            lower_bound_s=fixed_lower,
            gap_pct=100.0 * (fixed_upper - fixed_lower) / fixed_lower,
            rows=fixed_rows, runtime_s=fixed_runtime,
            peak_speed_ratio=fixed_speed, peak_accel_ratio=fixed_accel,
            **common,
        ))

        # Two-pass reachability baseline, independently implemented from the
        # published algorithmic structure; it is not the official TOPP-RA code.
        start = time.perf_counter()
        reach_raw = reach_feasible = 0.0
        reach_rows = 0
        reach_speed = reach_accel = 0.0
        for _, pieces in phases:
            raw, feasible, speed_ratio, accel_ratio = two_pass(pieces, 17)
            reach_raw += raw
            reach_feasible += feasible
            reach_rows += len(pieces) * 17 * 9
            reach_speed = max(reach_speed, speed_ratio)
            reach_accel = max(reach_accel, accel_ratio)
        reach_runtime = time.perf_counter() - start
        rows.append(dict(
            method="reachability", step_s=step, nodes=17,
            raw_duration_s=reach_raw, feasible_duration_s=reach_feasible,
            lower_bound_s="", gap_pct="", rows=reach_rows,
            runtime_s=reach_runtime, peak_speed_ratio=reach_speed,
            peak_accel_ratio=reach_accel, **common,
        ))

        # Adaptive polynomial-extrema exchange on the identical cells.
        adaptive = exchange_run(40, 1.0, step, params=params)
        rows.append(dict(
            method="adaptive_exchange", step_s=step, nodes="adaptive",
            raw_duration_s=adaptive["optimized"],
            feasible_duration_s=adaptive["optimized"],
            lower_bound_s=adaptive["lower"], gap_pct=adaptive["gap_pct"],
            rows=cell_count * 27 + adaptive["cuts"],
            runtime_s=adaptive["runtime"],
            peak_speed_ratio="", peak_accel_ratio="", **common,
        ))

        print({
            "step_s": step,
            "traction_capacity_N": traction,
            "drive_capacity_N": drive,
            "uphill_accel_limit_m_s2": a_upper,
            "fixed_duration_s": fixed_upper,
            "reachability_duration_s": reach_feasible,
            "adaptive_duration_s": adaptive["optimized"],
            "adaptive_gap_pct": adaptive["gap_pct"],
        }, flush=True)

    out = ROOT / "baselines_v19.csv"
    with out.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    assert abs(a_upper - 0.13606827863622506) < 1e-9
    for step in (0.20, 0.05):
        adaptive = next(r for r in rows if r["method"] == "adaptive_exchange"
                        and r["step_s"] == step)
        fixed = next(r for r in rows if r["method"] == "fixed_collocation"
                     and r["step_s"] == step)
        reach = next(r for r in rows if r["method"] == "reachability"
                     and r["step_s"] == step)
        assert adaptive["gap_pct"] < 0.00005
        assert fixed["feasible_duration_s"] >= fixed["lower_bound_s"]
        assert reach["feasible_duration_s"] >= reach["raw_duration_s"] - 1e-8
    print(f"Wrote {out.name}: {len(rows)} matched-envelope baseline records.",
          flush=True)


if __name__ == "__main__":
    main()
