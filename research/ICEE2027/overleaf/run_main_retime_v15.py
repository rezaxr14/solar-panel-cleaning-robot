import csv
from pathlib import Path
import numpy as np
import analyze
from shared_retime import transformed
from exchange import exchange_run
from fixed_collocation import fixed_phase
from validate_shared_retime_v15 import reserve_params, capacities
ROOT=Path(__file__).resolve().parent
params,traction,drive,alo,ahi=capacities(30.,5.,.5)
res=exchange_run(40,1.,.025,params=params)
print('FINE',res['optimized'],res['lower'],res['gap_pct'],res['cuts'],res['runtime'],flush=True)
# Same-grid coarse comparison at 0.2 s.
phases=analyze.phase_data(40,1.,params,.2)
fixed_lower=fixed_upper=0.;fixed_rows=0
for _,pieces in phases:
    lo,up,_,_,nr=fixed_phase(pieces,17);fixed_lower+=lo;fixed_upper+=up;fixed_rows+=nr
adaptive=exchange_run(40,1.,.2,params=params)
adaptive_rows=200*27+adaptive['cuts']
print('COARSE_FIXED',fixed_lower,fixed_upper,100*(fixed_upper-fixed_lower)/fixed_lower,fixed_rows,flush=True)
print('COARSE_ADAPTIVE',adaptive['lower'],adaptive['optimized'],adaptive['gap_pct'],adaptive_rows,adaptive['cuts'],adaptive['runtime'],flush=True)
rows=[
 dict(case='fine_40s',total_ratio=30,brush_torque_Nm=.5,reserved_traction_N=traction,reserved_drive_N=drive,accel_lower=alo,accel_upper=ahi,duration_s=res['optimized'],lower_bound_s=res['lower'],gap_pct=res['gap_pct'],added_cuts=res['cuts'],runtime_s=res['runtime']),
 dict(case='fixed_17_point',total_ratio=30,brush_torque_Nm=.5,reserved_traction_N=traction,reserved_drive_N=drive,accel_lower=alo,accel_upper=ahi,duration_s=fixed_upper,lower_bound_s=fixed_lower,gap_pct=100*(fixed_upper-fixed_lower)/fixed_lower,total_constraint_rows=fixed_rows),
 dict(case='adaptive_exchange',total_ratio=30,brush_torque_Nm=.5,reserved_traction_N=traction,reserved_drive_N=drive,accel_lower=alo,accel_upper=ahi,duration_s=adaptive['optimized'],lower_bound_s=adaptive['lower'],gap_pct=adaptive['gap_pct'],total_constraint_rows=adaptive_rows,added_cuts=adaptive['cuts'],runtime_s=adaptive['runtime']),
]
with (ROOT/'shared_retime_v15_main.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for x in rows for k in x)));w.writeheader();w.writerows(rows)
