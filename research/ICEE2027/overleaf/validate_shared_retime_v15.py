"""V15 shared-drive design and path-retiming verification.
The 0.7-N m usable-torque floor is a conservative stress scenario, not a measured derating curve.
"""
import csv
from pathlib import Path
import numpy as np
import analyze
from shared_retime import transformed
from exchange import exchange_run
from fixed_collocation import fixed_phase
ROOT=Path(__file__).resolve().parent

def reserve_params(G,G1,Tb):
    raw=transformed(G,G1,Tb)
    return [(a,.97*mu,b,R,I,.97*T+.03*I*analyze.S*analyze.r/(analyze.eta*analyze.G))
            for a,mu,b,R,I,T in raw]

def worst_corner(params):
    return min((p for p in params if p[0]==25 and p[1]==.97*.8 and p[2]==.75
                and p[3]==25 and p[4]==15),key=lambda p:p[5])

def capacities(G,G1,Tb):
    params=reserve_params(G,G1,Tb);p=worst_corner(params)
    traction=p[1]*p[2]*analyze.m*analyze.g*np.cos(np.deg2rad(25))
    drive=analyze.eta*analyze.G*p[5]/(analyze.S*analyze.r)-p[4]
    alo,ahi=analyze.bounds(params,1)
    return params,traction,drive,alo,ahi

def main():
    rows=[]
    for G,G1,Tb in [(30.,5.,.5),(30.,5.,.6),(35.,5.,.6)]:
        params,traction,drive,alo,ahi=capacities(G,G1,Tb)
        row=dict(case='design_sensitivity',total_ratio=G,first_stage_ratio=G1,brush_torque_Nm=Tb,
                 reserved_traction_capacity_N=traction,reserved_drive_capacity_N=drive,
                 robust_accel_lower_m_s2=alo,robust_accel_upper_m_s2=ahi,
                 source_duration_s=40,duration_s='',lower_bound_s='',gap_pct='',added_cuts='')
        if ahi>0:
            d=exchange_run(40,1.,.025,params=params)
            row.update(duration_s=d['optimized'],lower_bound_s=d['lower'],gap_pct=d['gap_pct'],added_cuts=d['cuts'])
        rows.append(row);print(row,flush=True)

    params,traction,drive,alo,ahi=capacities(30.,5.,.5)
    for T in (28,40,47):
        d=exchange_run(T,1.,.025,params=params)
        row=dict(case='fine_grid_path',total_ratio=30.,first_stage_ratio=5.,brush_torque_Nm=.5,
                 source_duration_s=T,reserved_traction_capacity_N=traction,reserved_drive_capacity_N=drive,
                 robust_accel_lower_m_s2=alo,robust_accel_upper_m_s2=ahi,
                 duration_s=d['optimized'],lower_bound_s=d['lower'],gap_pct=d['gap_pct'],added_cuts=d['cuts'])
        rows.append(row);print(row,flush=True)

    d=exchange_run(28,.1,.025,params=params)
    rows.append(dict(case='scale_sensitivity',total_ratio=30.,first_stage_ratio=5.,brush_torque_Nm=.5,
                     source_duration_s=28,longitudinal_scale_m_per_unit=.1,
                     reserved_traction_capacity_N=traction,reserved_drive_capacity_N=drive,
                     robust_accel_lower_m_s2=alo,robust_accel_upper_m_s2=ahi,
                     duration_s=d['optimized'],lower_bound_s=d['lower'],gap_pct=d['gap_pct'],added_cuts=d['cuts']))

    phases=analyze.phase_data(40,1.,params,.2)
    fixed_lower=fixed_upper=0.;fixed_rows=0
    for _,pieces in phases:
        lo,up,_,_,nr=fixed_phase(pieces,17);fixed_lower+=lo;fixed_upper+=up;fixed_rows+=nr
    adaptive=exchange_run(40,1.,.2,params=params);adaptive_rows=200*27+adaptive['cuts']
    for name,duration,lower,gap,nrows,added in [
        ('fixed_17_point',fixed_upper,fixed_lower,100*(fixed_upper-fixed_lower)/fixed_lower,fixed_rows,''),
        ('adaptive_exchange',adaptive['optimized'],adaptive['lower'],adaptive['gap_pct'],adaptive_rows,adaptive['cuts'])]:
        rows.append(dict(case=name,total_ratio=30.,first_stage_ratio=5.,brush_torque_Nm=.5,
                         source_duration_s=40,reserved_traction_capacity_N=traction,reserved_drive_capacity_N=drive,
                         robust_accel_lower_m_s2=alo,robust_accel_upper_m_s2=ahi,
                         duration_s=duration,lower_bound_s=lower,gap_pct=gap,total_constraint_rows=nrows,added_cuts=added))
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with (ROOT/'shared_retime_v15.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
