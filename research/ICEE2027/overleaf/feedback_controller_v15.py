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

@njit
def run_plant(t,xr,vr,ar,params,mode,lag,noise,kp,kd,model_lag=.02,delay_s=0.):
    dt=t[1]-t[0]; n=len(t); out=np.zeros((len(params),7)); alpha=1-np.exp(-dt/lag); alphahat=1-np.exp(-dt/model_lag); delay_n=int(round(delay_s/dt))
    for k in range(len(params)):
        al,mu,beta,Re,Ri,Ti=params[k]; H=m*g*np.sin(al*np.pi/180); Ctr=mu*beta*m*g*np.cos(al*np.pi/180)
        # measured grade has a small deterministic calibration bias; force reconstructed from lag model
        gradehat=al+.15*np.sin(1.7*k+.3); Hhat=m*g*np.sin(gradehat*np.pi/180)
        hist=np.zeros(n); xx=0.;vv=0.;xh=0.;vh=0.;dhat=0.;F=H;Fhat=Hhat; Rhat=17.5; integ=0.;peak=0.;ss=0.;sat=0.;vmax=0.;energy=0.;peakshaft=0.
        for i in range(n):
            om=abs(vv)*G_CAD/r;T=min(Ti,PC/max(om,1e-9));C=max(0.,min(Ctr,eta*G_CAD*(T-S*TB/(G1*np.sqrt(eta)))/(S*r)-Ri))
            # encoder quantization and deterministic additive position noise; no true v or F feedback
            hist[i]=xx; meas=Q*np.round((hist[max(0,i-delay_n)]+noise*np.sin(2*np.pi*37*t[i]+.41*k))/Q)
            # first-order timestamp compensation for a known encoder delay
            meas+=vh*delay_s
            if mode==0:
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
            elif mode==2:
                j=min(n-1,i+int(model_lag/dt));drj=np.sign(vr[j]) if abs(vr[j])>1e-5 else np.sign(ar[j]);cmd=Hhat+17.5*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas))
            else:
                # projected disturbance feedforward blends near reversals with last resistance magnitude
                j=min(n-1,i+int(model_lag/dt)); drj=np.sign(vr[j]) if abs(vr[j])>1e-5 else np.sign(ar[j]); cmd=Hhat+Rhat*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas)-dhat)
            # conservative design envelope estimated using the derated torque floor, not true plant capacity
            Ch=max(0.,min(.97*.8*.75*m*g*np.cos((max(0.,gradehat+.15))*np.pi/180),.97*(eta*G_CAD*(min(.7,PC/max(abs(vh)*G_CAD/r,1e-9))-S*TB/(G1*np.sqrt(eta)))/(S*r)-15)))
            # velocity governor changes demanded force only (no clipping of v). Reserve for estimate error.
            if mode!=0:
                vg=.152
                ff=Hhat+(Rhat if mode==1 else 17.5)*dr-m*dhat
                lo=ff-m*30*(vg+vh);hi=ff+m*30*(vg-vh)
                cmd=min(hi,max(lo,cmd))
            target=min(Ch,max(-Ch,cmd));sat+=abs(cmd-target)>1e-8
            if mode==0 and (abs(cmd-target)<1e-8 or (cmd-target)*(xr[i]-meas)<0):integ+=dt*(xr[i]-meas)
            Fhat+=alphahat*(target-Fhat)
            F+=alpha*(target-F);F=min(C,max(-C,F))
            old=vv;net=F-H
            if abs(old)<1e-12:vv=np.sign(net)*max(abs(net)-Re,0.)*dt/m
            else:
                vv=old+dt*(net-Re*np.sign(old))/m
                if old*vv<0 and abs(net)<=Re:vv=0.
            xx+=dt*(old+vv)/2
            # positive mechanical shaft energy estimate, includes referred brush and internal drag, no claim of electrical energy
            shaft=(abs(F)+Ri)*r/(G_CAD*eta)+TB/(G1*np.sqrt(eta))
            energy+=shaft*abs((old+vv)/2)*G_CAD/r*dt
        out[k]=np.array([peak*1000,np.sqrt(ss/n)*1000,100*sat/n,vmax,peakshaft,abs(xr[-1]-xx)*1000,energy])
    return out

def main():
    p=transformed(G_CAD,G1,TB);p=[(a,.97*mu,b,R,I,.97*T+.03*I*S*r/(eta*G)) for a,mu,b,R,I,T in p]
    oldv=analyze.V[0];olda=analyze.A[0];analyze.V[0]=.14;analyze.A[0]=.08
    try:d=certified_run(40,1,p,step=.05)
    finally:analyze.V[0]=oldv;analyze.A[0]=olda
    rng=np.random.default_rng(2027); interior=rng.uniform([0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(32,6));params=np.vstack((np.array(ROB),interior));rows=[];sums=[]
    for dt in [.002,.001]:
        t,x,v,a=exact_reference(d,dt)
        for mode in [2,1]:
            out=run_plant(t,x,v,a,params,mode,.02,.00002,900.,65.,.03,0.)
            for j,z in enumerate(out):rows.append(dict(dt=dt,mode=mode,case=j,peak_mm=z[0],rms_mm=z[1],sat_pct=z[2],vmax=z[3],shaft_rpm=z[4],terminal_mm=z[5],shaft_energy_J=z[6]))
            for name,sub in [('vertices',out[:64]),('interior',out[64:])]:
                row=dict(dt=dt,mode=mode,test=name,duration_s=t[-1],max_peak_mm=sub[:,0].max(),max_rms_mm=sub[:,1].max(),peak_1mm_pass=int((sub[:,0]<=1).sum()),max_speed=sub[:,3].max(),speed_exceed=int((sub[:,3]>1/6).sum()),max_shaft_rpm=sub[:,4].max(),max_terminal_mm=sub[:,5].max(),max_abs_shaft_work_J=sub[:,6].max());sums.append(row);print(row,flush=True)
    write_csv('feedback_v15_summary.csv',sums);write_csv('feedback_v15_vertices.csv',rows)
if __name__=='__main__':main()
