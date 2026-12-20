"""V21: invert the obstacle force screen and quantify directional power flow.

No physical traversal, clutch, differential or regenerative qualification is claimed.
"""
from pathlib import Path
import csv
import math
import numpy as np
from obstacle_screen_v20 import (MASS, GRAVITY, WHEEL_RADIUS, STEP_HEIGHT,
    ETA, ETA1, TOTAL_RATIO, FIRST_RATIO, DESIGN_FACTOR, INTERNAL_RESISTANCE_N,
    RESERVE, EQUIVALENT_INERTIA_FACTOR, step_screen)

ROOT = Path(__file__).resolve().parent

def threshold(load, mu, duration, drag, samples=2001):
    # A high motor cap removes the torque bound; contact and traction remain.
    base = step_screen(100.0, 0.0, 25.0, load, mu, duration, drag, samples)
    row = dict(load_fraction=load, friction=mu, duration_s=duration,
               external_drag_N=drag, contact_traction_feasible=base["feasible"],
               assist_lower_N=base["assist_lower_N"], assist_upper_N=base["assist_upper_N"])
    if not base["feasible"]:
        return dict(row, optimal_assist_N=math.nan, wheel_demand_Nm=math.nan,
                    motor_zero_brush_Nm=math.nan, motor_loaded_Nm=math.nan,
                    residual_brush_limit_Nm=math.nan)
    r, m, g = WHEEL_RADIUS, MASS, GRAVITY
    phi0 = math.acos((r-STEP_HEIGHT)/r)
    grade = math.radians(25)
    s = np.linspace(0, 1, samples)
    phi = phi0*(1-3*s*s+2*s*s*s)
    omega = phi0*(6*s-6*s*s)/duration
    acc = phi0*(6-12*s)/duration**2
    ax = r*(np.cos(phi)*acc+np.sin(phi)*omega**2)
    tangent = load*m*(r*acc+g*np.sin(grade+phi))
    tau0 = EQUIVALENT_INERTIA_FACTOR*load*m*r*r*acc+r*tangent
    assist0 = (1-load)*m*(g*math.sin(grade)+ax)+drag

    def cost(P):
        return float(np.max(np.abs(tau0-r*np.cos(phi)*P)+r*np.abs(assist0+P)))

    lo, hi = row["assist_lower_N"], row["assist_upper_N"]
    L, H = lo, hi
    for _ in range(70):
        u, v = L+(H-L)/3, H-(H-L)/3
        if cost(u) <= cost(v):
            H = v
        else:
            L = u
    P = min([lo, hi, (L+H)/2], key=cost)
    Q = cost(P)
    motor = DESIGN_FACTOR/(ETA*TOTAL_RATIO)*(Q/RESERVE+r*INTERNAL_RESISTANCE_N)
    loaded = motor+DESIGN_FACTOR*0.60/(FIRST_RATIO*ETA1)
    residual = (0.70-motor)*FIRST_RATIO*ETA1/DESIGN_FACTOR
    # Test the inverted threshold against the original interval solver.
    for brush, tm in ((0.0,motor),(0.60,loaded)):
        assert step_screen(tm+1e-6,brush,25,load,mu,duration,drag,samples)["feasible"]
        assert not step_screen(tm-1e-6,brush,25,load,mu,duration,drag,samples)["feasible"]
    return dict(row, optimal_assist_N=P, wheel_demand_Nm=Q,
                motor_zero_brush_Nm=motor, motor_loaded_Nm=loaded,
                residual_brush_limit_Nm=residual)

def write(name, rows):
    with (ROOT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def main():
    rows=[]
    for load in (.25,.50,.75):
        for mu in (.60,.80,1.0):
            for duration in (.5,1.,2.):
                for drag in (10.,17.5,25.):
                    a=threshold(load,mu,duration,drag,2001)
                    b=threshold(load,mu,duration,drag,4001)
                    assert a["contact_traction_feasible"]==b["contact_traction_feasible"]
                    if a["contact_traction_feasible"]:
                        assert abs(a["motor_loaded_Nm"]-b["motor_loaded_Nm"])<1e-4
                    rows.append(a)
    valid=[r for r in rows if r["contact_traction_feasible"]]
    assert len(valid)==11
    selected=threshold(.25,.8,1.,10.)
    for key,value in (("wheel_demand_Nm",5.401825),("motor_zero_brush_Nm",.455210),
                      ("motor_loaded_Nm",.748066),("residual_brush_limit_Nm",.501522)):
        assert abs(selected[key]-value)<1e-5,(key,selected[key])
    assert abs(min(r["motor_zero_brush_Nm"] for r in valid)-.443208)<1e-5
    assert abs(max(r["motor_zero_brush_Nm"] for r in valid)-.510746)<1e-5
    write("step_threshold_v21.csv",rows)
    r=WHEEL_RADIUS
    phi0=math.acos((r-STEP_HEIGHT)/r)
    s=np.linspace(0,1,4001)
    phi=phi0*(1-3*s*s+2*s*s*s)
    omega=phi0*(6*s-6*s*s)
    angle=phi0-math.sin(phi0)
    speed=float(np.max(omega*(1-np.cos(phi))))
    assert abs(math.degrees(angle)-5.4839325)<1e-5
    assert abs(speed-.22847544)<1e-5
    write("wheel_compatibility_v21.csv",[dict(step_height_mm=10,duration_s=1,
        mismatch_deg=math.degrees(angle),mismatch_travel_mm=1000*r*angle,
        peak_mismatch_rad_s=speed)])
    power=[]
    H=MASS*GRAVITY*math.sin(math.radians(25))
    V=1/6
    G2=TOTAL_RATIO/FIRST_RATIO
    for Re in (10.,25.):
        for Ri in (0.,15.):
            Pw=V*(H-Re-Ri)
            limit=ETA1*r/G2*(H-Re-Ri)
            for Tb in (0.,.60):
                Pb=Tb*G2*V/r
                D=ETA1*Pw-Pb
                Pm=-ETA1*D if D>=0 else -D/ETA1
                power.append(dict(external_drag_N=Re,internal_drag_N=Ri,brush_Nm=Tb,
                    wheel_power_W=Pw,brush_power_W=Pb,zero_motor_power_brush_Nm=limit,
                    signed_motor_power_W=Pm))
    assert all(x["signed_motor_power_W"]>0 for x in power if x["brush_Nm"]==.60)
    assert all(x["signed_motor_power_W"]<0 for x in power if x["brush_Nm"]==0)
    write("descent_power_v21.csv",power)
    print("PASS V21:",len(rows),"step torque thresholds;",len(valid),"contact/traction intervals;",
          "wheel mismatch",math.degrees(angle),"deg;",len(power),"descent power cases.")

if __name__=="__main__":
    main()
