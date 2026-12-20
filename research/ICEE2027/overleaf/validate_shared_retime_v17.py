"""Reproduce the final 35:1, 0.60 N m shared-drive retiming results."""
import csv
from pathlib import Path
from validate_shared_retime_v15 import capacities
from exchange import exchange_run

ROOT = Path(__file__).resolve().parent

def main():
    params, traction, drive, alo, ahi = capacities(35.0, 5.0, 0.60)
    rows=[]
    for source_duration in (28,40,47):
        result=exchange_run(source_duration,1.0,0.025,params=params)
        rows.append(dict(
            total_ratio=35, brush_torque_Nm=0.60,
            source_duration_s=source_duration,
            retimed_duration_s=float(result['optimized']),
            lower_bound_s=float(result['lower']),
            gap_pct=float(result['gap_pct']),
            exchange_cuts=int(result['cuts']),
            solver_runtime_s=float(result['runtime']),
            reserved_traction_N=float(traction),
            reserved_drive_N=float(drive),
            uphill_accel_limit_m_s2=float(ahi)))
        print(rows[-1],flush=True)
    with (ROOT/'shared_retime_v17.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    assert abs(ahi-0.13606827863622506)<1e-9
    assert rows[1]['gap_pct']<0.00005

if __name__=='__main__':
    main()
