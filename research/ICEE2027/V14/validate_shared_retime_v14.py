"""Reproduce shared-drive path retiming with a 30:1 drive and 0.5 N m brush torque."""
import csv
from pathlib import Path
import numpy as np
import analyze
from shared_retime import transformed
from exchange import exchange_run
from fixed_collocation import fixed_phase

ROOT = Path(__file__).resolve().parent


def worst_corner(params):
    return min((p for p in params if p[0] == 25 and p[1] == .8 and p[2] == .75
                and p[3] == 25 and p[4] == 15), key=lambda p: p[5])


def capacities(G, G1, Tb):
    params = transformed(G, G1, Tb)
    p = worst_corner(params)
    traction = .8 * .75 * analyze.m * analyze.g * np.cos(np.deg2rad(25))
    drive = analyze.eta * analyze.G * p[5] / (analyze.S * analyze.r) - p[4]
    alo, ahi = analyze.bounds(params, 1)
    return params, traction, drive, alo, ahi


def main():
    rows = []
    # Compare the report ratio, CAD ratio and brush-load sensitivity.
    for G, G1, Tb in [(30., 5., .5), (25.3, 4.6, .5), (30., 5., .6)]:
        params, traction, drive, alo, ahi = capacities(G, G1, Tb)
        row = dict(case='steady_limit', total_ratio=G, first_stage_ratio=G1,
                   brush_torque_Nm=Tb, traction_capacity_N=traction,
                   drive_capacity_N=drive, uphill_accel_lower_m_s2=alo,
                   uphill_accel_upper_m_s2=ahi, duration_s='', lower_bound_s='',
                   gap_pct='', added_cuts='', total_constraint_rows='')
        if ahi > 0:
            result = exchange_run(40, 1., .025, params=params)
            row.update(duration_s=result['optimized'], lower_bound_s=result['lower'],
                       gap_pct=result['gap_pct'], added_cuts=result['cuts'],
                       total_constraint_rows=1600*27+result['cuts'])
        rows.append(row)
        print(row, flush=True)

    # Fine-grid source-path set with the same 30:1, 0.5 N m shared-drive envelope.
    params, traction, drive, alo, ahi = capacities(30., 5., .5)
    for T in (28, 40, 47):
        result = exchange_run(T, 1., .025, params=params)
        row = dict(case='fine_grid_path', total_ratio=30., first_stage_ratio=5.,
                   brush_torque_Nm=.5, source_duration_s=T,
                   traction_capacity_N=traction, drive_capacity_N=drive,
                   uphill_accel_lower_m_s2=alo, uphill_accel_upper_m_s2=ahi,
                   duration_s=result['optimized'], lower_bound_s=result['lower'],
                   gap_pct=result['gap_pct'], added_cuts=result['cuts'])
        rows.append(row)
        print(row, flush=True)

    # Scale-sensitivity cases quoted in the manuscript.
    for T in (28,):
        result = exchange_run(T, .1, .025, params=params)
        row = dict(case='scale_sensitivity', total_ratio=30., first_stage_ratio=5.,
                   brush_torque_Nm=.5, source_duration_s=T, longitudinal_scale_m_per_unit=.1,
                   traction_capacity_N=traction, drive_capacity_N=drive,
                   uphill_accel_lower_m_s2=alo, uphill_accel_upper_m_s2=ahi,
                   duration_s=result['optimized'], lower_bound_s=result['lower'],
                   gap_pct=result['gap_pct'], added_cuts=result['cuts'])
        rows.append(row)
        print(row, flush=True)

    # Coarse-grid comparison: fixed 17-point collocation versus adaptive exchange.
    phases = analyze.phase_data(40, 1., params, .2)
    fixed_lower = fixed_upper = 0.
    fixed_rows = 0
    for _, pieces in phases:
        lo, up, _, _, nrows = fixed_phase(pieces, 17)
        fixed_lower += lo; fixed_upper += up; fixed_rows += nrows
    adaptive = exchange_run(40, 1., .2, params=params)
    adaptive_rows = 200*27 + adaptive['cuts']
    for name, duration, lower, gap, nrows, added in [
        ('fixed_17_point', fixed_upper, fixed_lower,
         100*(fixed_upper-fixed_lower)/fixed_lower, fixed_rows, ''),
        ('adaptive_exchange', adaptive['optimized'], adaptive['lower'],
         adaptive['gap_pct'], adaptive_rows, adaptive['cuts'])]:
        row = dict(case=name, total_ratio=30., first_stage_ratio=5.,
                   brush_torque_Nm=.5, source_duration_s=40,
                   traction_capacity_N=traction, drive_capacity_N=drive,
                   uphill_accel_lower_m_s2=alo, uphill_accel_upper_m_s2=ahi,
                   duration_s=duration, lower_bound_s=lower, gap_pct=gap,
                   added_cuts=added, total_constraint_rows=nrows)
        rows.append(row)
        print(row, flush=True)

    keys = list(dict.fromkeys(k for row in rows for k in row))
    with (ROOT/'shared_retime_v14.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader(); writer.writerows(rows)

if __name__ == '__main__':
    main()
