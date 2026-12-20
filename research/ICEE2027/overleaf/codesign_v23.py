"""Coupled obstacle/gear sizing and bounded localization error."""
from pathlib import Path
import csv, math, itertools
import numpy as np
from obstacle_screen_v20 import MASS, GRAVITY, WHEEL_RADIUS, ETA, ETA1, FIRST_RATIO, DESIGN_FACTOR, RESERVE, EQUIVALENT_INERTIA_FACTOR
ROOT=Path(__file__).resolve().parent
def write(name,rows):
    with (ROOT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def design(l,mu,T,Re,n=2001):
    r,m,g=WHEEL_RADIUS,MASS,GRAVITY
    a=math.radians(25); p0=math.acos(2/3)
    s=np.linspace(0,1,n); p=p0*(1-3*s*s+2*s*s*s)
    v=p0*(6*s-6*s*s)/T; ac=p0*(6-12*s)/T**2
    c,sn=np.cos(p),np.sin(p)
    f0=l*m*(r*ac+g*np.sin(a+p)); N0=l*m*(g*np.cos(a+p)-r*v*v)
    fa=(1-l)*m*(g*np.sin(a)+r*(c*ac+sn*v*v))+Re
    tau0=EQUIVALENT_INERTIA_FACTOR*l*m*r*r*ac+r*f0
    lo,hi=0.,math.inf; impossible=False
    def bound(k,b):
        nonlocal lo,hi,impossible
        k,b=np.broadcast_arrays(k,b)
        impossible |= bool(np.any((abs(k)<1e-12)&(b<0)))
        pos,neg=k>1e-12,k< -1e-12
        if pos.any(): hi=min(hi,float(np.min(b[pos]/k[pos])))
        if neg.any(): lo=max(lo,float(np.max(b[neg]/k[neg])))
    bound(-sn,N0-1e-6)
    for z in (-1.,1.): bound(-z*c-RESERVE*mu*sn,RESERVE*mu*N0-z*f0)
    assert not impossible and lo<=hi and np.min(fa)>0
    assert np.max(abs(f0-lo*c)-RESERVE*mu*(N0+lo*sn))<1e-7
    assert np.min(N0+lo*sn)>0
    # With Fa>0, torque and assisting traction demand are nondecreasing in P.
    Q=float(np.max(abs(tau0-r*c*lo)+r*(fa+lo)))
    gamma=float(np.max(fa+lo)/(RESERVE*mu*(1-l)*m*g*math.cos(a)))
    B=DESIGN_FACTOR*.60/(FIRST_RATIO*ETA1)
    K=DESIGN_FACTOR*(Q/RESERVE+15*r)/ETA
    t35=K/35+B; t40=K/40+B
    return dict(load_fraction=l,mu=mu,duration_s=T,external_drag_N=Re,assist_N=lo,
        minimum_assisting_driven_fraction=gamma,motor_35_Nm=t35,motor_40_Nm=t40,
        max_brush_35_Nm=(.7-K/35)*FIRST_RATIO*ETA1/DESIGN_FACTOR,
        min_gear_teeth=math.ceil(18*K/(FIRST_RATIO*(.7-B))),
        passes_40=gamma<=.92 and t40<=.7)

def localization(D,slip,skew=.0005):
    V=1/6; tau=.05; eps=.0005; Q=2*math.pi*WHEEL_RADIUS/(35*2**17)
    k=eps+slip
    fixed=.0001+2*.00005+Q+(1+k)*V*skew
    return dict(travel_m=D,slip_ppm=slip*1e6,skew_ms=skew*1000,
        bound_mm=1000*(fixed+k*(D+V*tau)),max_travel_m=(.0005-fixed)/k-V*tau)

def main():
    rows=[]
    for l,mu,T,Re in itertools.product([.10,.11,.12,.13,.14],[.8,1.],[.5,1.,2.],[10.,17.5,25.]):
        x=design(l,mu,T,Re); y=design(l,mu,T,Re,4001)
        for key in ("minimum_assisting_driven_fraction","motor_35_Nm","motor_40_Nm"):
            assert abs(x[key]-y[key])<1e-5
        assert x["passes_40"]==y["passes_40"]
        rows.append(x)
    write("step_codesign_v23.csv",rows)
    subset=[x for x in rows if x["duration_s"]==1.]
    assert len(subset)==30 and all(x["passes_40"] for x in subset)
    assert max(x["min_gear_teeth"] for x in subset)==136
    assert abs(max(x["motor_35_Nm"] for x in subset)-.730552923)<1e-6
    assert abs(max(x["motor_40_Nm"] for x in subset)-.675840823)<1e-6
    assert abs(max(x["minimum_assisting_driven_fraction"] for x in subset)-.905077997)<1e-6
    assert abs(min(x["max_brush_35_Nm"] for x in subset)-.537403548)<1e-6
    assert sum(x["passes_40"] for x in rows if x["duration_s"]==.5)==27
    # Both ratios also satisfy planar traction, speed and torque conditions.
    a=math.radians(25); r=WHEEL_RADIUS; V=1/6
    F=MASS*(GRAVITY*math.sin(a)+.1)+25
    assert F<RESERVE*.8*.75*MASS*GRAVITY*math.cos(a)
    for G in (35,40):
        tm=DESIGN_FACTOR*r*(F/RESERVE+15)/(ETA*G)+DESIGN_FACTOR*.6/(FIRST_RATIO*ETA1)
        rpm=G*V/r*60/(2*math.pi)
        assert tm<.7 and rpm<3000 and tm*rpm*2*math.pi/60<750
    loc=[localization(D,k,skew) for D,k,skew in itertools.product([.25,.5,.75],[0.,.0005],[0.,.0005,.001])]
    write("localization_budget_v23.csv",loc)
    assert abs(localization(.25,0)["bound_mm"]-.41258)<1e-4
    assert abs(localization(.5,0)["bound_mm"]-.53758)<1e-4
    assert abs(localization(.25,.0005)["bound_mm"]-.54179)<1e-4
    assert abs(localization(.25,0)["max_travel_m"]-.42483)<1e-4
    assert abs(localization(.25,.0005)["max_travel_m"]-.20821)<1e-4
    print("PASS V23:",len(rows),"coupled step cases;",len(loc),"localization budgets")
if __name__=="__main__": main()
