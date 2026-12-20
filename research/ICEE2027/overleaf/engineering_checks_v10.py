"""Brush travel coupling, electrical envelope screen and local dynamic step test.
All motor constants and contact load partitions are explicit design scenarios.
"""
import numpy as np
from scipy.integrate import solve_ivp
from engineering_audit import M,g,r,eta,S,save
from design_window import G1,TC,PC,NMAX,window
G=30.; TB=.5; V=1/6
# hypothetical 24-V four-quadrant permanent-magnet machine, not a vendor motor
KT=KE=.1; R=.45; U=24.; ILIM=7.; omega_max=NMAX*2*np.pi/60

def motor_screen():
    rows=[]
    for rpm in [-1800,-1592,0,1592,1800]:
        omega=rpm*2*np.pi/60; cap=min(TC,PC/max(abs(omega),1e-9));
        for sign in [-1,1]:
            torque=sign*cap; current=torque/KT; volt=KE*omega+R*current
            rows.append(dict(rpm=rpm,torque_Nm=torque,current_A=current,voltage_V=volt,mech_W=torque*omega,terminal_W=volt*current,copper_W=R*current**2,feasible=bool(abs(volt)<=U and abs(current)<=ILIM+1e-9)))
    save('motor_screen_v10.csv',rows)
    return rows

def brush_screen():
    rows=[]
    # k_b is unknown actual brush-to-first-output speed ratio; test explicit design scenarios
    for k in [.5,1,1.5]:
        for v in [.15,1/6]:
            rpm=60*k*(G/G1)*v/(2*np.pi*r); turns=k*(G/G1)/(2*np.pi*r)
            rows.append(dict(belt_speed_ratio=k,travel_speed_m_s=v,brush_rpm=rpm,turns_per_m=turns,turns_over_28p8m=turns*28.8))
    save('brush_kinematics.csv',rows)
    return rows

def step_screen():
    # local planar corner pivot, W=local supported weight, P=assisting force from other wheels
    # torque at that wheel allocated as fraction 0.5 of shared-drive transmitted force equivalent
    Ct=eta*G*(TC-S*TB/(G1*np.sqrt(eta)))/(S*r)-15
    tau_max=.5*Ct*r
    rows=[]
    for lam in [.25,.5,.75]:
        for mu in [.6,.8,1.]:
            for P in [0.,15.,30.,45.]:
                W=lam*M*g; mass=W/g; phi0=np.arccos((r-.01)/r); J=mass*r*r+.5*.5*r*r # assumed 0.5 kg rotating wheel
                pmin=max(0.,W*(np.sin(phi0)-mu*np.cos(phi0))/(np.cos(phi0)+mu*np.sin(phi0)))
                # smooth rest-to-rest cubic progress over 1 s; torque computed from dynamic inverse model
                # no claim of a full vehicle or actual step crossing; checks existence for this local motion
                t=np.linspace(0,1,1001);theta=phi0*(3*t*t-2*t**3); w=phi0*(6*t-6*t*t); a=phi0*(6-12*t);phi=phi0-theta
                tau=J*a+r*(W*np.sin(phi)-P*np.cos(phi));N=W*np.cos(phi)+P*np.sin(phi)-mass*r*w*w
                Ft=mass*r*a-P*np.cos(phi)+W*np.sin(phi)
                util=np.max(np.abs(Ft)/np.maximum(mu*N,1e-12));peakT=np.max(np.abs(tau));ok=bool(np.min(N)>0 and util<=1 and peakT<=tau_max)
                rows.append(dict(load_fraction=lam,mu=mu,hub_push_N=P,initial_min_push_N=pmin,peak_torque_Nm=peakT,allocated_torque_Nm=tau_max,peak_friction_util=util,min_normal_N=np.min(N),local_feasible=ok))
    save('step_contact_v10.csv',rows);return rows

if __name__=='__main__':
    print('Motor:',motor_screen());print('Brush:',brush_screen()); rows=step_screen();print('Step feasible:',sum(x['local_feasible'] for x in rows),'/',len(rows));print([x for x in rows if x['load_fraction']==.5 and x['mu']==.8])
