"""Fixed-collocation and reachability baselines on the same V15 reserved envelope."""
import time, csv
import numpy as np
import analyze
from fixed_collocation import fixed_phase
from reachability import two_pass
from validate_shared_retime_v15 import reserve_params
from exchange import exchange_run
ROOT=__import__('pathlib').Path(__file__).resolve().parent
params=reserve_params(30.,5.,.5)
rows=[]
for nodes in [3,5,9,17]:
    start=time.perf_counter();lo=up=0.;sv=ac=0.;count=0
    for _,pieces in analyze.phase_data(40,1.,params,.2):
        a,b,c,d,e=fixed_phase(pieces,nodes);lo+=a;up+=b;sv=max(sv,c);ac=max(ac,d);count+=e
    row=dict(method='fixed_collocation',step_s=.2,nodes=nodes,lower_s=lo,upper_s=up,gap_pct=100*(up-lo)/lo,rows=count,runtime_s=time.perf_counter()-start,peak_speed_ratio=sv,peak_accel_ratio=ac)
    rows.append(row);print(row,flush=True)
for step in [.2,.05]:
    for nodes in [3,9,17]:
        times=[]
        for _ in range(3):
            start=time.perf_counter();out=[two_pass(p,nodes) for _,p in analyze.phase_data(40,1.,params,step)];times.append(time.perf_counter()-start)
        raw=sum(x[0] for x in out);feasible=sum(x[1] for x in out);sv=max(x[2] for x in out);ac=max(x[3] for x in out)
        row=dict(method='reachability',step_s=step,nodes=nodes,lower_s='',upper_s=feasible,gap_pct='',rows=sum(len(p) for _,p in analyze.phase_data(40,1.,params,step))*nodes*9,runtime_s=float(np.median(times)),peak_speed_ratio=sv,peak_accel_ratio=ac,raw_s=raw)
        rows.append(row);print(row,flush=True)
with (ROOT/'baselines_v15.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
