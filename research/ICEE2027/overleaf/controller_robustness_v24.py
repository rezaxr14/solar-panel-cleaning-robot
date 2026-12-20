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
def run_plant_v24(t,xr,vr,ar,params,mode,lag,noise,kp,kd,model_lag=.02,delay_s=0., varying=False, scale_error=0., ki=3000., filter_bw=80., observer_bw=35., anchor_spacing=0., anchor_error=.0001, preview_s=.03, adapt_gain=5.):
    dt=t[1]-t[0]; n=len(t); out=np.zeros((len(params),7)); alpha=1-np.exp(-dt/lag); alphahat=1-np.exp(-dt/model_lag); delay_n=int(round(delay_s/dt))
    for k in range(len(params)):
        al,mu,beta,Re,Ri,Ti=params[k]; H=m*g*np.sin(al*np.pi/180); Ctr=mu*beta*m*g*np.cos(al*np.pi/180)
        # measured grade has a small deterministic calibration bias; force reconstructed from lag model
        gradehat=al+.15*np.sin(1.7*k+.3); Hhat=m*g*np.sin(gradehat*np.pi/180)
        offset=0.; offset_target=0.; previous_x=0.; last_meas=0.; hist=np.zeros(n); xx=0.;vv=0.;xh=0.;vh=0.;dhat=0.;F=H;Fhat=Hhat; Rhat=17.5; integ=0.;peak=0.;ss=0.;sat=0.;vmax=0.;energy=0.;peakshaft=0.
        for i in range(n):
            Rt=Re if not varying else 17.5+(Re-17.5)*np.cos(2*np.pi*t[i]/11.)
            Bt=TB if not varying else .475+.125*np.cos(2*np.pi*t[i]/7.+.3*k)
            om=abs(vv)*G_CAD/r;T=min(Ti,PC/max(om,1e-9));C=max(0.,min(Ctr,eta*G_CAD*(T-S*Bt/(G1*np.sqrt(eta)))/(S*r)-Ri))
            # encoder quantization and deterministic additive position noise; no true v or F feedback
            hist[i]=xx
            # Ideal timestamped marker detector and encoder latch, with bounded marker coordinate error.
            if anchor_spacing>0 and i>0:
                marker=0.
                crossed=False
                if xx>previous_x and np.floor(xx/anchor_spacing)>np.floor(previous_x/anchor_spacing):
                    marker=np.floor(xx/anchor_spacing)*anchor_spacing;crossed=True
                elif xx<previous_x and np.ceil(xx/anchor_spacing)<np.ceil(previous_x/anchor_spacing):
                    marker=np.ceil(xx/anchor_spacing)*anchor_spacing;crossed=True
                if crossed:
                    latched=Q*np.round((1+scale_error)*marker/Q)
                    mark_report=marker+anchor_error*np.sin(1.7*marker/anchor_spacing+.41*k)
                    offset_target=mark_report-latched
            previous_x=xx
            offset+=(1-np.exp(-dt/.05))*(offset_target-offset)
            meas=Q*np.round(((1+scale_error)*hist[max(0,i-delay_n)]+noise*np.sin(2*np.pi*37*t[i]+.41*k))/Q)+offset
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
                eobs=meas-xh; bw=observer_bw
                xh+=dt*(vh+2*bw*eobs)
                sg=np.sign(vh) if abs(vh)>.001 else 0.
                fric=17.5*sg if sg!=0 else min(17.5,max(-17.5,Fhat-Hhat))
                vh+=dt*((Fhat-Hhat-fric)/m+bw*bw*eobs)
                Rhat=17.5;dhat=0.
            else:
                # third-order extended-state observer for acceleration disturbance
                eobs=meas-xh; bw=observer_bw
                xh+=dt*(vh+3*bw*eobs)
                sg=np.sign(vh) if abs(vh)>.001 else 0.
                fric=Rhat*sg if sg!=0 else min(Rhat,max(-Rhat,Fhat-Hhat))
                vh+=dt*((Fhat-Hhat-fric)/m+dhat+3*bw*bw*eobs)
                dhat=min(2.,max(-2.,dhat+dt*bw**3*eobs))
                if abs(vh)>.025:
                    newR=min(25.,max(10.,Rhat-dt*adapt_gain*m*dhat*np.sign(vh))); delta=newR-Rhat; Rhat=newR; dhat=min(2.,max(-2.,dhat+delta*np.sign(vh)/m))
            e=xr[i]-xx;peak=max(peak,abs(e));ss+=e*e;vmax=max(vmax,abs(vv));peakshaft=max(peakshaft,om*60/(2*np.pi))
            if i==n-1:break
            dr=np.sign(vr[i]) if abs(vr[i])>1e-5 else np.sign(ar[i])
            if mode==0:cmd=Hhat+15*dr+m*(ar[i]+12*(vr[i]-vh)+16*(xr[i]-meas)+32*integ)
            elif mode==2 or mode==3:
                j=min(n-1,i+int(round(preview_s/dt)));drj=np.sign(vr[j]) if abs(vr[j])>1e-5 else np.sign(ar[j]);cmd=Hhat+17.5*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas)+(ki*integ if mode==3 else 0.))
            else:
                # projected disturbance feedforward blends near reversals with last resistance magnitude
                j=min(n-1,i+int(round(preview_s/dt))); drj=np.sign(vr[j]) if abs(vr[j])>1e-5 else np.sign(ar[j]); cmd=Hhat+Rhat*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas)-dhat)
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


# Calibration and evaluation on the identical geometric and retimed reference.
from pathlib import Path
from validate_shared_retime_v15 import capacities
ROOT=Path(__file__).resolve().parent

def evaluate(ref,params,c,stress):
    kp,kd,bw,preview,adapt=c
    t,x,v,a=ref
    lag,noise,delay,vary,scale,spacing=stress
    return run_plant_v24(t,x,v,a,params,1,lag,noise,kp,kd,.03,delay,vary,
                         scale,0.,bw,bw,spacing,.0001,preview,adapt)

def summary(out):
    return dict(peak_mm=float(out[:,0].max()),rms_mm=float(out[:,1].max()),
                pass_1mm=int((out[:,0]<=1).sum()),max_speed=float(out[:,3].max()))

def main():
    p,*_=capacities(35.,5.,.6)
    ov,oa=analyze.V[0],analyze.A[0]
    analyze.V[0],analyze.A[0]=.14,.08
    try: plan=certified_run(40,1,p,step=.05)
    finally: analyze.V[0],analyze.A[0]=ov,oa
    assert abs(plan["optimized"]-234.490)<.01
    base=(900,65,65,.03,5.)
    candidates=[base,(900,65,65,.02,5.),(900,65,65,.04,5.),
        (1200,75,75,.03,5.),(1600,85,80,.03,5.),
        (1600,85,80,.04,10.),(2000,95,90,.03,5.),
        (1200,75,75,.025,12.),(1200,80,85,.035,12.),
        (2500,105,90,.03,10.),(900,65,85,.03,15.)]
    nominal=(.02,.00002,0.,False,.0005,.25)
    combined=(.03,.00005,.002,True,.0005,.25)
    train=np.random.default_rng(281).uniform([0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(12,6))
    cal=exact_reference(plan,.002)
    rows=[]
    for c in candidates:
        z=[summary(evaluate(cal,train,c,q)) for q in (nominal,combined)]
        score=max(x["peak_mm"] for x in z)+1000*max(0.,max(x["max_speed"] for x in z)-1/6)
        rows.append(dict(kp=c[0],kd=c[1],bw=c[2],preview_s=c[3],adapt_gain=c[4],score=score,
                         nominal_peak_mm=z[0]["peak_mm"],combined_peak_mm=z[1]["peak_mm"]))
        print("calibration",c,score,flush=True)
    write_csv("controller_tuning_v24.csv",rows)
    best=candidates[int(np.argmin([x["score"] for x in rows]))]
    params=np.vstack((np.array(ROB),np.random.default_rng(2027).uniform(
            [0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(32,6))))
    results=[]; detail=[]
    for dt in (.001,.002):
        rr=exact_reference(plan,dt)
        for label,condition in (("Nominal",nominal),("Combined",combined)):
            for name,c in (("Original",base),("Retuned",best)):
                out=evaluate(rr,params,c,condition)
                z=dict(dt=dt,condition=label,controller=name,duration_s=rr[0][-1],**summary(out))
                results.append(z); print("evaluation",z,flush=True)
                for i,(par,o) in enumerate(zip(params,out)):
                    detail.append(dict(dt=dt,condition=label,controller=name,case=i,
                        grade_deg=par[0],mu=par[1],beta=par[2],Re=par[3],Ri=par[4],Tm=par[5],
                        peak_mm=o[0],rms_mm=o[1],max_speed=o[3]))
    write_csv("controller_robustness_v24.csv",results)
    write_csv("controller_cases_v24.csv",detail)
    # Original integration should reproduce the historical test within numerical tolerance.
    original=next(x for x in results if x["dt"]==.001 and x["condition"]=="Combined" and x["controller"]=="Original")
    print("original cross-check",original,flush=True)
    # Report observed results, even if the independently selected gains do not improve them.
    bs=best
    txt=[r"\begin{table}[t]",r"\centering",
         r"\caption{Independent controller evaluation on the 234.490-s reference}",
         r"\label{tab:robust24}",r"\footnotesize",
         r"\begin{tabular}{@{}llrrrr@{}}\toprule",
         r"Step & Load & \multicolumn{2}{c}{Peak (mm)} & \multicolumn{2}{c}{Passes}\\",
         r"(ms) & & Original & Retuned & Original & Retuned\\\midrule"]
    for dt in (.001,.002):
        for label in ("Nominal","Combined"):
            old,new=[next(x for x in results if x["dt"]==dt and x["condition"]==label and x["controller"]==name) for name in ("Original","Retuned")]
            txt.append(f'{dt*1000:.0f} & {label} & {old["peak_mm"]:.3f} & {new["peak_mm"]:.3f} & {old["pass_1mm"]} & {new["pass_1mm"]}'+r"\\")
    txt.extend([r"\bottomrule\end{tabular}",r"\end{table}"])
    txt.append(f"The selected calibration parameters are $k_p={bs[0]}$, $k_d={bs[1]}$, $b={bs[2]}$, "
        +f"preview {bs[3]*1000:.0f} ms and adaptation gain {bs[4]:g}. "
        +r"Table~\ref{tab:robust24} reports the held-out results at two integration steps. "
        +"Both controllers use the same reference, force limits and marker model.")
    new=next(x for x in results if x["dt"]==.001 and x["condition"]=="Combined" and x["controller"]=="Retuned")
    txt.append(f"The retuned observer has a combined-stress worst peak of {new['peak_mm']:.3f} mm "
        +f"and {new['pass_1mm']} of 96 cases at or below 1 mm; the corresponding original values "
        +f"are {original['peak_mm']:.3f} mm and {original['pass_1mm']} of 96. "
        +"This comparison characterizes numerical sensitivity to the controller parameters.")
    (ROOT/"controller_results_v24.tex").write_text("\n".join(txt)+"\n",encoding="utf-8")
    print("PASS V24 controller evaluation",best,flush=True)

if __name__=="__main__": main()
