"""Discrete gearbox redesign and absolute localization error budget.
All loads are explicit design scenarios. Tooth sweep is a packaging/ratio screen,
not a strength, bearing, or manufacturability qualification.
"""
import csv, math
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from analyze import m,g,r,eta,S,bounds
from validate_shared_retime_v15 import capacities
ROOT=Path(__file__).parent
rho=.97; Tc=.7; G1=5.; zp=18; module=2.; v=1/6; R=25.; I=15.; a=math.radians(25)
H=m*g*math.sin(a); ctr=rho*.8*.75*m*g*math.cos(a); ad=.1
# Invert the reserved torque constraint for the admissible aggregate brush load.
def load_limit(G,acc):
    F=H+R+m*acc
    return G1*math.sqrt(eta)/S*(Tc-S*r*(F/rho+I)/(eta*G))

def main():
    rows=[]
    for z in range(108,127):
        G=G1*z/zp; _,ct,cd,lo,hi=capacities(G,G1,.6)
        rpm=60*v*G/(2*math.pi*r)
        rows.append(dict(teeth=z,ratio=G,center_distance_mm=module*(z+zp)/2,accel_max=hi,brush_limit_at_a0p1=load_limit(G,ad),brush_limit_at_traction=load_limit(G,(ctr-H-R)/m),motor_rpm=rpm,passes=hi>=ad and rpm<=3000,traction_limited=cd>=ct))
    assert next(x['teeth'] for x in rows if x['passes'])==115
    assert next(x['teeth'] for x in rows if x['traction_limited'])==116
    with (ROOT/'codesign_v16.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    # Same reserved longitudinal constraints at both designs, across all signs.
    pa,*_=capacities(30.,5.,.5);pb,*_=capacities(35.,5.,.6)
    for sig in [-1,0,1]:
        print('bounds',sig,bounds(pa,sig),bounds(pb,sig)); assert np.allclose(bounds(pa,sig),bounds(pb,sig))
    for z in [108,115,116,126]:print(rows[z-108])
    plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(1,2,figsize=(7.05,2.55),layout='constrained'); teeth=np.array([x['teeth'] for x in rows]); ac=np.array([x['accel_max'] for x in rows]); bl=np.array([x['brush_limit_at_a0p1'] for x in rows]); ax[0].plot(teeth,ac,'o-',ms=3);ax[0].axhline(ad,ls='--',color='.35',label='Design target');ax[0].axhline(0,color='.5',lw=.8);ax[0].axvline(115,color='.4',ls=':');ax[0].set(xlabel='Second-stage driven gear teeth',ylabel='Reserved uphill acceleration (m/s²)');ax[0].legend(frameon=False)
    ax[1].plot(teeth,bl,'o-',ms=3);ax[1].axhline(.6,ls='--',color='.35',label='0.60 N m design load');ax[1].set(xlabel='Second-stage driven gear teeth',ylabel='Admissible brush torque (N m)');ax[1].legend(frameon=False)
    for a0 in ax:a0.grid(alpha=.2)
    fig.savefig(ROOT/'figures/codesign_v16.pdf');plt.close(fig)
if __name__=='__main__':main()
