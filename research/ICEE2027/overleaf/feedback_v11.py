"""V11 encoder-only tracking model using the A6M60 400 W servo envelope.
Corrects V10's double application of the brush-torque reduction: the plant receives
raw motor torque limits and subtracts the brush load exactly once. Reduced-order
simulation only; not a hardware or multibody experiment.
"""
from pathlib import Path
import csv, math
import numpy as np
from numba import njit
import analyze
from analyze import m,g,r,G,eta,S
from shared_retime import transformed
from certify import certified_run
from speed_headroom import exact_reference
from coupled_tracking import G_CAD,G1,TB
from motor_selection_v11 import MOTOR

ROOT=Path(__file__).resolve().parent
KT=MOTOR['torque_constant_Nm_A']; PC=MOTOR['rated_power_W']; TC=MOTOR['rated_torque_Nm']; NR=MOTOR['rated_speed_rpm']; NMAX=MOTOR['max_speed_rpm']
ENC_COUNTS=2**MOTOR['encoder_bits']; Q=2*np.pi*r/(G_CAD*ENC_COUNTS)
ETA1=np.sqrt(eta)
# 64 vertices: 32 mechanical vertices times 10%-derated and nominal motor torque.
ROB11=[(al,mu,beta,re,ri,ti) for al in [0,25] for mu in [.8,1.] for beta in [.75,.9]
       for re in [10,25] for ri in [0,15] for ti in [.9*TC,TC]]

def planning_params():
    old=analyze.ROB
    try:
        analyze.ROB=ROB11
        p=transformed(G_CAD,G1,TB)
    finally:
        analyze.ROB=old
    # 3% reserve is applied to net motor force and traction in the path constraints.
    return [(a,.97*mu,b,re,ri,.97*T+.03*ri*S*r/(eta*G_CAD)) for a,mu,b,re,ri,T in p]

@njit(cache=True)
def run_plant_v11(t,xr,vr,ar,params,mode,lag,noise,kp,kd,model_lag=.02,delay_s=0.,bw=35.,filter_tau=0.):
    dt=t[1]-t[0]; n=len(t); out=np.zeros((len(params),12))
    alpha_lag=1-np.exp(-dt/lag); alphahat=1-np.exp(-dt/model_lag); delay_n=int(round(delay_s/dt))
    for k in range(len(params)):
        al,mu,beta,Re,Ri,Ti=params[k]; H=m*g*np.sin(al*np.pi/180); Ctr=mu*beta*m*g*np.cos(al*np.pi/180)
        gradehat=al+.15*np.sin(1.7*k+.3); Hhat=m*g*np.sin(gradehat*np.pi/180)
        hist=np.zeros(n); xx=0.;vv=0.;xh=0.;vh=0.;dhat=0.;F=H;Fhat=Hhat;Rhat=17.5;integ=0.;meas_f=0.
        peak=0.;peak_time=0.;ss=0.;sat=0.;vmax=0.;rpmmax=0.;energy=0.;regen=0.;regen_peak=0.;tdesignmax=0.;idesignmax=0.;terminal=0.
        for i in range(n):
            om=abs(vv)*G_CAD/r; rpm=om*60/(2*np.pi)
            # Continuous torque/power envelope; impose the manufacturer's absolute speed limit.
            Tlim=min(Ti,PC/max(om,1e-9)) if rpm<=NMAX else 0.
            # Brush load is subtracted once, at the first-stage output.
            Cmotor=eta*G_CAD*(Tlim-S*TB/(G1*np.sqrt(eta)))/(S*r)-Ri
            C=max(0.,min(Ctr,Cmotor))
            hist[i]=xx
            meas=Q*np.round((hist[max(0,i-delay_n)]+noise*np.sin(2*np.pi*37*t[i]+.41*k))/Q)
            meas+=vh*delay_s
            if filter_tau>0.:
                meas_f+=(1-np.exp(-dt/filter_tau))*(meas-meas_f)
            else:
                meas_f=meas
            if mode==0 or mode==2:
                vh+=dt*(Fhat-Hhat-15*np.sign(vh))/m
                xh+=dt*vh; eobs=meas_f-xh; xh+=min(.9,70*dt)*eobs; vh+=1200*dt*eobs
            else:
                eobs=meas_f-xh; bw=bw
                xh+=dt*(vh+3*bw*eobs)
                sg=np.sign(vh) if abs(vh)>.001 else 0.
                fric=Rhat*sg if sg!=0 else min(Rhat,max(-Rhat,Fhat-Hhat))
                vh+=dt*((Fhat-Hhat-fric)/m+dhat+3*bw*bw*eobs)
                dhat=min(2.,max(-2.,dhat+dt*bw**3*eobs))
                if abs(vh)>.025:
                    newR=min(25.,max(10.,Rhat-dt*5*m*dhat*np.sign(vh))); delta=newR-Rhat; Rhat=newR; dhat=min(2.,max(-2.,dhat+delta*np.sign(vh)/m))
            e=xr[i]-xx
            if abs(e)>peak: peak=abs(e); peak_time=t[i]
            ss+=e*e;vmax=max(vmax,abs(vv));rpmmax=max(rpmmax,rpm)
            if i==n-1:break
            dr=np.sign(vr[i]) if abs(vr[i])>1e-5 else np.sign(ar[i])
            j=min(n-1,i+int(model_lag/dt));drj=np.sign(vr[j]) if abs(vr[j])>1e-5 else np.sign(ar[j])
            if mode==0:
                cmd=Hhat+15*dr+m*(ar[i]+12*(vr[i]-vh)+16*(xr[i]-meas_f)+32*integ)
            elif mode==2:
                cmd=Hhat+15*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas_f))
            else:
                cmd=Hhat+Rhat*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas_f)-dhat)
            if mode!=0:
                vg=.163
                ff=Hhat+(Rhat if mode==1 else 15.)*drj-(m*dhat if mode==1 else 0.)
                lo=ff-m*30*(vg+vh);hi=ff+m*30*(vg-vh)
                cmd=min(hi,max(lo,cmd))
            # Controller force bound includes the same 3% reserve as the planner.
            grade_upper=max(0.,gradehat+.15)*np.pi/180
            Ctr_hat=.97*.8*.75*m*g*np.cos(grade_upper)
            Tctrl=min(TC,PC/max(abs(vh)*G_CAD/r,1e-9))
            Cmotor_hat=.97*(eta*G_CAD*(Tctrl-S*TB/(G1*np.sqrt(eta)))/(S*r)-15.)
            Ch=max(0.,min(Ctr_hat,Cmotor_hat))
            target=min(Ch,max(-Ch,cmd));sat+=abs(cmd-target)>1e-8
            if mode==0 and (abs(cmd-target)<1e-8 or (cmd-target)*(xr[i]-meas_f)<0):integ+=dt*(xr[i]-meas_f)
            Fhat+=alphahat*(target-Fhat)
            F+=alpha_lag*(target-F);F=min(C,max(-C,F))
            old=vv; net=F-H
            if abs(old)<1e-12: vv=np.sign(net)*max(abs(net)-Re,0.)*dt/m
            else:
                vv=old+dt*(net-Re*np.sign(old))/m
                if old*vv<0 and abs(net)<=Re:vv=0.
            xx+=dt*(old+vv)/2
            # Factored shaft torque and signed mechanical power for the brake-energy screen.
            sv=np.sign(vv) if abs(vv)>1e-6 else np.sign(vr[i])
            tau=S*(r*(F+Ri*sv)/(G_CAD*eta)+TB*sv/(G1*ETA1))
            om_signed=G_CAD*vv/r; pmech=tau*om_signed
            tdesignmax=max(tdesignmax,abs(tau)); idesignmax=max(idesignmax,abs(tau)/KT)
            energy+=max(0.,pmech)*dt; regen+=max(0.,-pmech)*dt; regen_peak=max(regen_peak,max(0.,-pmech))
        terminal=abs(xr[-1]-xx)*1000
        out[k]=np.array([peak*1000,np.sqrt(ss/n)*1000,100*sat/n,vmax,rpmmax,terminal,energy,regen,regen_peak,tdesignmax,idesignmax,peak_time])
    return out

def main():
    oldv=analyze.V[0];olda=analyze.A[0]
    analyze.V[0]=.15;analyze.A[0]=.1
    try:
        p=planning_params(); d=certified_run(40,1,p,step=.05)
    finally:
        analyze.V[0]=oldv;analyze.A[0]=olda
    t,x,v,a=exact_reference(d,.001)
    params=np.array(ROB11)
    rows=[];summaries=[]
    for mode in [2,1]:
        out=run_plant_v11(t,x,v,a,params,mode,.02,.00002,3000.,250.)
        for j,z in enumerate(out):
            rows.append(dict(mode=mode,case=j,peak_mm=z[0],rms_mm=z[1],sat_pct=z[2],vmax_m_s=z[3],shaft_rpm=z[4],terminal_mm=z[5],motoring_energy_J=z[6],regenerative_energy_J=z[7],peak_regen_W=z[8],peak_factored_torque_Nm=z[9],peak_factored_current_A=z[10],peak_time_s=z[11]))
        row=dict(mode=mode,duration_s=t[-1],cases=len(out),worst_peak_mm=out[:,0].max(),worst_rms_mm=out[:,1].max(),pass_1mm=int((out[:,0]<=1).sum()),max_speed_m_s=out[:,3].max(),speed_exceed=int((out[:,3]>1/6+1e-8).sum()),max_shaft_rpm=out[:,4].max(),max_terminal_mm=out[:,5].max(),max_regen_W=out[:,8].max(),max_regen_energy_J=out[:,7].max(),max_factored_torque_Nm=out[:,9].max(),max_factored_current_A=out[:,10].max())
        summaries.append(row);print(row,flush=True)
    with (ROOT/'feedback_v11_vertices.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (ROOT/'feedback_v11_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(summaries[0]));w.writeheader();w.writerows(summaries)
    # Held-out lag/noise/delay stress, 32 vertices + 32 deterministic interior samples.
    rng=np.random.default_rng(2027)
    interior=rng.uniform([0,.8,.75,10,0,.9*TC],[25,1,.9,25,15,TC],size=(32,6))
    stress_params=np.vstack((params,interior)); stress=[]
    for lag,noise,delay in [(.015,.00002,0.),(.025,.00002,0.),(.03,.00002,0.),(.02,.00005,.002),(.025,.00005,.002)]:
        out=run_plant_v11(t,x,v,a,stress_params,1,lag,noise,3000.,250.,.02,delay)
        row=dict(plant_lag_ms=1000*lag,noise_um=1e6*noise,encoder_delay_ms=1000*delay,cases=len(out),worst_peak_mm=out[:,0].max(),worst_rms_mm=out[:,1].max(),pass_1mm=int((out[:,0]<=1).sum()),speed_exceed=int((out[:,3]>1/6+1e-8).sum()),max_speed_m_s=out[:,3].max(),max_shaft_rpm=out[:,4].max(),max_regen_W=out[:,8].max(),max_regen_energy_J=out[:,7].max(),max_factored_torque_Nm=out[:,9].max(),max_factored_current_A=out[:,10].max())
        stress.append(row);print(row,flush=True)
    with (ROOT/'stress_feedback_v11.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(stress[0]));w.writeheader();w.writerows(stress)
    return d

if __name__=='__main__': main()
