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
def run_plant_headroom(t,xr,vr,ar,params,mode,lag,noise,kp,kd,model_lag=.02,delay_s=0., varying=False, scale_error=0., ki=3000., filter_bw=80., observer_bw=35., anchor_spacing=0., anchor_error=.0001, preview_s=.03, adapt_gain=5., uphill_preview_s=.03):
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
                j=min(n-1,i+int(round(preview_s/dt))); drj=np.sign(vr[j]) if abs(vr[j])>1e-5 else np.sign(ar[j]); jd=min(n-1,i+int(round(uphill_preview_s/dt))); du=np.sign(vr[jd]) if abs(vr[jd])>1e-5 else np.sign(ar[jd]); drj=1. if gradehat>=20. and abs(vr[i])<=.01 and du>0. else drj; cmd=Hhat+Rhat*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas)-dhat)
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



from pathlib import Path
from validate_shared_retime_v15 import capacities
ROOT=Path(__file__).resolve().parent

def main():
    p,*_=capacities(35.,5.,.6)
    params=np.vstack((np.array(ROB),np.random.default_rng(2027).uniform(
        [0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(32,6))))
    H=m*g*np.sin(np.deg2rad(25)); C=.97*.8*.75*m*g*np.cos(np.deg2rad(25))
    assert abs(C-H-25-3.81127248)<1e-6
    rise=.03*np.log((C-H+25)/(C-H-25))
    assert abs(rise-.079425596)<1e-8
    results=[];detail=[]
    oldv,olda=analyze.V[0],analyze.A[0]
    try:
        analyze.V[0]=.14
        for alim in (.08,.04,.02):
            analyze.A[0]=alim
            plan=certified_run(40,1,p,step=.05)
            for dt in (.001,.002):
                t,x,v,a=exact_reference(plan,dt)
                for preview in (.03,.08):
                    for condition,lag,noise,delay,var in (
                        ("Nominal",.02,.00002,0.,False),
                        ("Combined",.03,.00005,.002,True)):
                        # Fixed original gains. No selection using evaluation cases.
                        out=run_plant_headroom(t,x,v,a,params,1,lag,noise,900,65,.03,
                            delay,var,.0005,0.,65,65,.25,.0001,.03,5.,preview)
                        row=dict(accel_limit=alim,uphill_preview_s=preview,dt=dt,
                            condition=condition,duration_s=t[-1],peak_mm=float(out[:,0].max()),
                            worst_rms_mm=float(out[:,1].max()),pass_1mm=int((out[:,0]<=1).sum()),
                            max_speed=float(out[:,3].max()))
                        results.append(row);print("headroom",row,flush=True)
                        for i,(q,o) in enumerate(zip(params,out)):
                            detail.append(dict(accel_limit=alim,uphill_preview_s=preview,dt=dt,
                                condition=condition,case=i,grade_deg=q[0],mu=q[1],beta=q[2],
                                Re=q[3],Ri=q[4],Tm=q[5],peak_mm=o[0],rms_mm=o[1],
                                max_speed=o[3]))
    finally: analyze.V[0],analyze.A[0]=oldv,olda
    write_csv("force_headroom_v25.csv",results);write_csv("force_headroom_cases_v25.csv",detail)
    assert len(results)==24 and len(detail)==2304
    base=next(z for z in results if z["accel_limit"]==.08 and z["uphill_preview_s"]==.03 and z["dt"]==.001 and z["condition"]=="Combined")
    assert abs(base["peak_mm"]-1.367216)<.005 and base["pass_1mm"]==80
    lines=[r"\begin{table}[t]",r"\centering",
        r"\caption{Force-headroom and uphill-preview sensitivity (96 combined-stress cases)}",
        r"\label{tab:headroom25}",r"\scriptsize",
        r"\begin{tabular}{@{}rrrrrrr@{}}\toprule",
        r"$A_x$ & Preview & Time & \multicolumn{2}{c}{Peak (mm)} & \multicolumn{2}{c}{Passes}\\",
        r"(m/s$^2$) & (ms) & (s) & 1 ms & 2 ms & 1 ms & 2 ms\\\midrule"]
    for alim in (.08,.04,.02):
        for pv in (.03,.08):
            q=[next(z for z in results if z["accel_limit"]==alim and z["uphill_preview_s"]==pv and z["dt"]==dt and z["condition"]=="Combined") for dt in (.001,.002)]
            lines.append(f'{alim:.2f} & {pv*1000:.0f} & {q[0]["duration_s"]:.1f} & {q[0]["peak_mm"]:.3f} & {q[1]["peak_mm"]:.3f} & {q[0]["pass_1mm"]} & {q[1]["pass_1mm"]}'+r"\\")
    lines.extend([r"\bottomrule\end{tabular}",r"\end{table}"])
    candidates=[]
    for alim in (.08,.04,.02):
        for pv in (.03,.08):
            q=[z for z in results if z["accel_limit"]==alim and z["uphill_preview_s"]==pv]
            if all(z["pass_1mm"]==96 and z["max_speed"]<=1/6 for z in q):
                candidates.append((q[0]["duration_s"],alim,pv,max(z["peak_mm"] for z in q)))
    if candidates:
        tt,aa,pv,pe=min(candidates)
        lines.append(f"The shortest evaluated setting satisfying the 1-mm target in all nominal and combined cases at both resolutions uses $A_x={aa:.2f}$ m/s$^2$ and {pv*1000:.0f}-ms uphill preview. "
            +f"Its duration is {tt:.1f} s and worst peak is {pe:.3f} mm. "
            +f"Relative to the 234.490-s reference, the duration increases by {100*(tt/234.49017837756298-1):.1f} percent.")
    else:
        q=min([z for z in results if z["condition"]=="Combined" and z["dt"]==.001],key=lambda z:z["peak_mm"])
        lines.append(f"No evaluated setting satisfies the 1-mm target across both resolutions. At 1 ms, the smallest combined-stress maximum is {q['peak_mm']:.3f} mm "
            +f"with {q['pass_1mm']} of 96 passes and duration {q['duration_s']:.1f} s.")
    (ROOT/"force_headroom_results_v25.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("PASS V25 headroom study",candidates,flush=True)

if __name__=="__main__":main()
