"""V11 one-wheel step-contact screen with finite traction available from assisting wheels.
This is a local rigid-wheel pivot model, not a full multibody/contact simulation.
"""
from pathlib import Path
import csv, math
import numpy as np
import matplotlib.pyplot as plt
from engineering_audit import M,g,r,eta,S
from motor_selection_v11 import MOTOR

ROOT=Path(__file__).resolve().parent
G=30.;G1=5.;TB=.5;RE=25.;RI=15.;MU_VALUES=[.6,.8,1.0];LOADS=[.25,.5,.75];DURATIONS=[.5,1.,2.]

def limits():
    # Total wheel-drive force available from the motor after referred brush torque and internal drag.
    tm=MOTOR['rated_torque_Nm']
    c=eta*G*(tm-S*TB/(G1*math.sqrt(eta)))/(S*r)-RI
    return .5*c*r

def evaluate(load_fraction,mu,duration,assist,ns=1001):
    h=.010; phi0=math.acos((r-h)/r)
    t=np.linspace(0,duration,ns); s=t/duration
    theta=phi0*(3*s*s-2*s**3)
    omega=phi0*(6*s-6*s*s)/duration
    alpha=phi0*(6-12*s)/duration**2
    phi=phi0-theta
    W=load_fraction*M*g; mass=W/g
    J=mass*r*r+.25*r*r
    tau=J*alpha+r*(W*np.sin(phi)-assist*np.cos(phi))
    normal=W*np.cos(phi)+assist*np.sin(phi)-mass*r*omega**2
    tangential=mass*r*alpha-assist*np.cos(phi)+W*np.sin(phi)
    util=np.max(np.abs(tangential)/np.maximum(mu*normal,1e-12))
    return dict(min_normal_N=float(np.min(normal)),max_friction_util=float(util),
                peak_wheel_torque_Nm=float(np.max(np.abs(tau))),
                peak_tangential_N=float(np.max(np.abs(tangential))),
                feasible=bool(np.min(normal)>0 and util<=1 and np.max(np.abs(tau))<=limits()))

def find_intervals(load_fraction,mu,duration):
    vals=np.arange(0,250.0001,.1); ok=np.array([evaluate(load_fraction,mu,duration,p)['feasible'] for p in vals])
    if not np.any(ok): return None
    ids=np.flatnonzero(ok); runs=[]; start=prev=ids[0]
    for k in ids[1:]:
        if k>prev+1: runs.append((vals[start],vals[prev]));start=k
        prev=k
    runs.append((vals[start],vals[prev]))
    return runs

def main():
    rows=[]
    for duration in DURATIONS:
        for lam in LOADS:
            for mu in MU_VALUES:
                intervals=find_intervals(lam,mu,duration)
                pmin=intervals[0][0] if intervals else float('nan')
                pmax=intervals[-1][1] if intervals else float('nan')
                pcap=mu*(1-lam)*M*g*math.cos(math.radians(25))
                atmin=evaluate(lam,mu,duration,pmin) if intervals else {}
                rows.append(dict(duration_s=duration,local_load_fraction=lam,friction_mu=mu,
                    minimum_assist_N=pmin,maximum_local_assist_N=pmax,
                    remaining_wheels_traction_cap_N=pcap,
                    assist_margin_N=pcap-pmin if intervals else float('nan'),
                    system_feasible=bool(intervals and pmin<=pcap),
                    peak_wheel_torque_at_min_Nm=atmin.get('peak_wheel_torque_Nm',float('nan')),
                    max_friction_util_at_min=atmin.get('max_friction_util',float('nan'))))
    with (ROOT/'step_assist_v11.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    one=[z for z in rows if z['duration_s']==1.]
    fig,ax=plt.subplots(1,2,figsize=(7.05,2.5),layout='constrained')
    for mu in MU_VALUES:
        rr=[z for z in one if z['friction_mu']==mu]
        xx=[z['local_load_fraction'] for z in rr]
        ax[0].plot(xx,[z['minimum_assist_N'] for z in rr],marker='o',label=f'$\\mu$={mu:g}')
        ax[1].plot(xx,[z['assist_margin_N'] for z in rr],marker='o',label=f'$\\mu$={mu:g}')
    ax[0].set(xlabel='Local wheel load fraction',ylabel='Minimum hub-assist force (N)',title='Required assistance, 1 s step motion')
    ax[1].axhline(0,color='.35',ls='--');ax[1].set(xlabel='Local wheel load fraction',ylabel='Remaining-wheel traction margin (N)',title='Feasibility after assist-wheel limit')
    for a in ax:a.grid(alpha=.2);a.legend(frameon=False,fontsize=7)
    fig.savefig(ROOT/'figures'/'step_assist_v11.pdf');plt.close(fig)
    print('per-wheel motor torque cap',limits())
    for row in one: print(row)

if __name__=='__main__':main()
