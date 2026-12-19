"""Reproduce the 30:1 shared-drive retiming result with the 0.5 N m brush load."""
import csv
from pathlib import Path
import numpy as np
import analyze
from shared_retime import transformed
from exchange import exchange_run
from fixed_collocation import fixed_phase

ROOT = Path(__file__).resolve().parent

def worst_corner(params):
    return min(
        (p for p in params if p[0] == 25 and p[1] == .8 and p[2] == .75
         and p[3] == 25 and p[4] == 15),
        key=lambda p: p[5]
    )

def capacities(G, G1, Tb):
    params = transformed(G, G1, Tb)
    p = worst_corner(params)
    traction = .8 * .75 * analyze.m * analyze.g * np.cos(np.deg2rad(25))
    drive = analyze.eta * analyze.G * p[5] / (analyze.S * analyze.r) - p[4]
    alo, ahi = analyze.bounds(params, 1)
    return params, traction, drive, alo, ahi

def main():
    rows = []
    # Compare the CAD ratio under the assumed brush load with the rejected report ratio.
    for G, G1, Tb in [(30., 5., .5), (25.3, 4.6, .5), (30., 5., .6)]:
        params, traction, drive, alo, ahi = capacities(G, G1, Tb)
        row = dict(total_ratio=G, first_stage_ratio=G1, brush_torque_Nm=Tb,
                   traction_capacity_N=traction, drive_capacity_N=drive,
                   uphill_accel_lower_m_s2=alo, uphill_accel_upper_m_s2=ahi,
                   retiming_s="", lower_bound_s="", gap_pct="", cuts="")
        if ahi > 0:
            result = exchange_run(40, 1., .025, params=params)
            row.update(retiming_s=result["optimized"], lower_bound_s=result["lower"],
                       gap_pct=result["gap_pct"], cuts=result["cuts"])
        rows.append(row)
        print(row, flush=True)

    # The fixed 17-point and adaptive methods use exactly the same shared-drive constraints.
    params, *_ = capacities(30., 5., .5)
    phases = analyze.phase_data(40, 1., params, .2)
    fixed_lower = fixed_upper = 0.
    fixed_rows = 0
    for _, pieces in phases:
        lo, up, _, _, nrows = fixed_phase(pieces, 17)
        fixed_lower += lo
        fixed_upper += up
        fixed_rows += nrows
    adaptive = exchange_run(40, 1., .2, params=params)
    rows.append(dict(total_ratio=30., first_stage_ratio=5., brush_torque_Nm=.5,
                     traction_capacity_N=capacities(30.,5.,.5)[1],
                     drive_capacity_N=capacities(30.,5.,.5)[2],
                     uphill_accel_lower_m_s2=capacities(30.,5.,.5)[3],
                     uphill_accel_upper_m_s2=capacities(30.,5.,.5)[4],
                     retiming_s=adaptive["optimized"], lower_bound_s=adaptive["lower"],
                     gap_pct=adaptive["gap_pct"], cuts=adaptive["cuts"],
                     comparison="adaptive coarse grid"))
    rows.append(dict(total_ratio=30., first_stage_ratio=5., brush_torque_Nm=.5,
                     retiming_s=fixed_upper, lower_bound_s=fixed_lower,
                     gap_pct=100*(fixed_upper-fixed_lower)/fixed_lower,
                     cuts=fixed_rows, comparison="17-point fixed collocation"))
    with (ROOT / "shared_retime_v13.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    main()
