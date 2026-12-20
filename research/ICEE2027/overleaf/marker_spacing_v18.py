"""Reproduce marker-spacing sensitivity on the V17 96-case evaluation set."""
import csv
from pathlib import Path
import numpy as np
import analyze
from validate_shared_retime_v15 import capacities
from certify import certified_run
from speed_headroom import exact_reference
from feedback_v17 import run_plant

ROOT=Path(__file__).resolve().parent

def main():
    params0,*_=capacities(35.0,5.0,0.60)
    old_v,old_a=analyze.V[0],analyze.A[0]
    analyze.V[0],analyze.A[0]=0.14,0.08
    try:
        plan=certified_run(40,1.0,params0,step=0.05)
        params=np.vstack((np.array(analyze.ROB),np.random.default_rng(2027).uniform(
            [0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(32,6))))
        rows=[]
        for spacing in (.25,.50,.75,1.00):
            for lag,noise,delay,varying,condition in (
                (.02,.00002,0.0,False,'nominal_500ppm'),
                (.03,.00005,.002,True,'combined_500ppm')):
                t,x,v,a=exact_reference(plan,.001)
                out=run_plant(t,x,v,a,params,1,lag,noise,900,65,.03,delay,
                              varying,.0005,0,65,65,spacing,.0001)
                rows.append(dict(
                    effective_marker_spacing_m=spacing,condition=condition,
                    plant_lag_s=lag,position_noise_m=noise,encoder_delay_s=delay,
                    encoder_scale_error_ppm=500,peak_error_mm=float(out[:,0].max()),
                    worst_rms_mm=float(out[:,1].max()),
                    cases_meeting_1mm=int((out[:,0]<=1.0).sum()),
                    evaluated_cases=len(out)))
                print(rows[-1],flush=True)
        with (ROOT/'marker_spacing_v18.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader();w.writerows(rows)
    finally:
        analyze.V[0],analyze.A[0]=old_v,old_a

if __name__=='__main__':
    main()
