"""Encoder-only velocity observer, disturbance estimation, bounded force control.
Reduced longitudinal model, not a hardware or contact experiment. Parameters are design scenarios.
"""
import numpy as np
from numba import njit
from analyze import ROB,m,g,r,G,eta,S,write_csv
import analyze
from shared_retime import transformed
from certify import certified_run
from speed_headroom import exact_reference
from coupled_tracking import G_CAD,G1,TB,Q
from design_window import PC,NMAX
G_CAD=35.; G1=5.; TB=.6; Q=2*np.pi*r/(G_CAD*2**17)
PC=750.

@njit
def run_plant(t,xr,vr,ar,params,mode,lag,noise,kp,kd,model_lag=.02,delay_s=0., varying=False, scale_error=0., ki=3000., filter_bw=80.):
    dt=t[1]-t[0]; n=len(t); out=np.zeros((len(params),7)); alpha=1-np.exp(-dt/lag); alphahat=1-np.exp(-dt/model_lag); delay_n=int(round(delay_s/dt))
    for k in range(len(params)):
        al,mu,beta,Re,Ri,Ti=params[k]; H=m*g*np.sin(al*np.pi/180); Ctr=mu*beta*m*g*np.cos(al*np.pi/180)
        # measured grade has a small deterministic calibration bias; force reconstructed from lag model
        gradehat=al+.15*np.sin(1.7*k+.3); Hhat=m*g*np.sin(gradehat*np.pi/180)
        last_meas=0.; hist=np.zeros(n); xx=0.;vv=0.;xh=0.;vh=0.;dhat=0.;F=H;Fhat=Hhat; Rhat=17.5; integ=0.;peak=0.;ss=0.;sat=0.;vmax=0.;energy=0.;peakshaft=0.
        for i in range(n):
            Rt=Re if not varying else 17.5+(Re-17.5)*np.cos(2*np.pi*t[i]/11.)
            Bt=TB if not varying else .475+.125*np.cos(2*np.pi*t[i]/7.+.3*k)
            om=abs(vv)*G_CAD/r;T=min(Ti,PC/max(om,1e-9));C=max(0.,min(Ctr,eta*G_CAD*(T-S*Bt/(G1*np.sqrt(eta)))/(S*r)-Ri))
            # encoder quantization and deterministic additive position noise; no true v or F feedback
            hist[i]=xx; meas=Q*np.round(((1+scale_error)*hist[max(0,i-delay_n)]+noise*np.sin(2*np.pi*37*t[i]+.41*k))/Q)
            # first-order timestamp compensation for a known encoder delay
            meas+=vh*delay_s if mode!=3 else 0.
            if mode==3:
                # filtered backward difference independent of assumed friction/force
                raw=(meas-last_meas)/dt if i else 0.
                vh+=(1-np.exp(-dt*filter_bw))*(raw-vh)
                last_meas=meas
                meas+=vh*delay_s
                Rhat=17.5;dhat=0.
            elif mode==0:
                # legacy position-based velocity observer
                vh+=dt*(Fhat-Hhat-15*np.sign(vh))/m
                xh+=dt*vh; eobs=meas-xh;xh+=min(.9,70*dt)*eobs;vh+=1200*dt*eobs
            elif mode==2:
                # matched-bandwidth second-order observer with fixed 17.5-N drag model
                eobs=meas-xh; bw=35.
                xh+=dt*(vh+2*bw*eobs)
                sg=np.sign(vh) if abs(vh)>.001 else 0.
                fric=17.5*sg if sg!=0 else min(17.5,max(-17.5,Fhat-Hhat))
                vh+=dt*((Fhat-Hhat-fric)/m+bw*bw*eobs)
                Rhat=17.5;dhat=0.
            else:
                # third-order extended-state observer for acceleration disturbance
                eobs=meas-xh; bw=35.
                xh+=dt*(vh+3*bw*eobs)
                sg=np.sign(vh) if abs(vh)>.001 else 0.
                fric=Rhat*sg if sg!=0 else min(Rhat,max(-Rhat,Fhat-Hhat))
                vh+=dt*((Fhat-Hhat-fric)/m+dhat+3*bw*bw*eobs)
                dhat=min(2.,max(-2.,dhat+dt*bw**3*eobs))
                if abs(vh)>.025:
                    newR=min(25.,max(10.,Rhat-dt*5*m*dhat*np.sign(vh))); delta=newR-Rhat; Rhat=newR; dhat=min(2.,max(-2.,dhat+delta*np.sign(vh)/m))
            e=xr[i]-xx;peak=max(peak,abs(e));ss+=e*e;vmax=max(vmax,abs(vv));peakshaft=max(peakshaft,om*60/(2*np.pi))
            if i==n-1:break
            dr=np.sign(vr[i]) if abs(vr[i])>1e-5 else np.sign(ar[i])
            if mode==0:cmd=Hhat+15*dr+m*(ar[i]+12*(vr[i]-vh)+16*(xr[i]-meas)+32*integ)
            elif mode==2 or mode==3:
                j=min(n-1,i+int(model_lag/dt));drj=np.sign(vr[j]) if abs(vr[j])>1e-5 else np.sign(ar[j]);cmd=Hhat+17.5*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas)+(m*ki*integ if mode==3 else 0.))
            else:
                # projected disturbance feedforward blends near reversals with last resistance magnitude
                j=min(n-1,i+int(model_lag/dt)); drj=np.sign(vr[j]) if abs(vr[j])>1e-5 else np.sign(ar[j]); cmd=Hhat+Rhat*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas)-dhat)
            # conservative design envelope estimated using the derated torque floor, not true plant capacity
            Ch=max(0.,min(.97*.8*.75*m*g*np.cos((max(0.,gradehat+.15))*np.pi/180),.97*(eta*G_CAD*(min(.7,PC/max(abs(vh)*G_CAD/r,1e-9))-S*TB/(G1*np.sqrt(eta)))/(S*r)-15)))
            # velocity governor changes demanded force only (no clipping of v). Reserve for estimate error.
            rawcmd=cmd
            if mode!=0:
                vg=.152
                ff=Hhat+(Rhat if mode==1 else 17.5)*dr-m*dhat
                lo=ff-m*30*(vg+vh);hi=ff+m*30*(vg-vh)
                cmd=min(hi,max(lo,cmd))
            target=min(Ch,max(-Ch,cmd));sat+=abs(cmd-target)>1e-8
            if mode==3:
                integ+=dt*((xr[i]-meas)+10.*(target-rawcmd)/(m*ki))
                integ=min(.01,max(-.01,integ))
            Fhat+=alphahat*(target-Fhat)
            F+=alpha*(target-F);F=min(C,max(-C,F))
            old=vv;net=F-H
            if abs(old)<1e-12:vv=np.sign(net)*max(abs(net)-Rt,0.)*dt/m
            else:
                vv=old+dt*(net-Rt*np.sign(old))/m
                if old*vv<0 and abs(net)<=Rt:vv=0.
            xx+=dt*(old+vv)/2
            # positive mechanical shaft energy estimate, includes referred brush and internal drag, no claim of electrical energy
            shaft=(abs(F)+Ri)*r/(G_CAD*eta)+Bt/(G1*np.sqrt(eta))
            energy+=shaft*abs((old+vv)/2)*G_CAD/r*dt
        out[k]=np.array([peak*1000,np.sqrt(ss/n)*1000,100*sat/n,vmax,peakshaft,abs(xr[-1]-xx)*1000,energy])
    return out


def main():
    from validate_shared_retime_v15 import capacities
    p,*_=capacities(35.,5.,.6)
    oldv=analyze.V[0];olda=analyze.A[0];analyze.V[0]=.14;analyze.A[0]=.08
    try:d=certified_run(40,1,p,step=.05)
    finally:analyze.V[0]=oldv;analyze.A[0]=olda
    rng=np.random.default_rng(2027);params=np.vstack((np.array(ROB),rng.uniform([0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(32,6))))
    rows=[]
    for dt,lag,noise,delay,var,scale in [(.001,.02,.00002,0.,False,0.),(.002,.02,.00002,0.,False,0.),(.001,.03,.00005,.002,True,0.),(.001,.02,.00002,0.,False,.0001),(.001,.02,.00002,0.,False,.0005)]:
        t,x,v,a=exact_reference(d,dt)
        for mode in [1]:
            out=run_plant(t,x,v,a,params,mode,lag,noise,900.,65.,.03,delay,var,scale)
            row=dict(dt=dt,lag=lag,noise=noise,delay=delay,varying=var,scale_error=scale,mode=mode,duration_s=t[-1],peak_mm=out[:,0].max(),rms_mm=out[:,1].max(),pass_1mm=int((out[:,0]<=1).sum()),max_speed=out[:,3].max(),max_shaft_rpm=out[:,4].max());rows.append(row);print(row,flush=True)
    write_csv('observer_v16.csv',rows)
if __name__=='__main__':main()
