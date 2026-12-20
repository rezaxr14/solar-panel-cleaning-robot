"""Conditional shared-drive reduced longitudinal tracking study.
Position is quantized using the selected 17-bit motor encoder; velocity and realized wheel force are ideal observations.
Motor torque/power ratings and force lag are design assumptions, not measurements.
"""
import numpy as np
from numba import njit
from pathlib import Path
import matplotlib.pyplot as plt
from analyze import ROB,m,g,r,G,eta,S,write_csv
from certify import certified_run
from track import reference
from shared_retime import transformed
from design_window import PC
G_CAD=30.; G1=5.; TB=.5; Q=2*np.pi*r/(G_CAD*2**17)
@njit
def simulate(t,xr,vr,ar,params,observer,lag):
    dt=t[1]-t[0]; n=len(t); out=np.zeros((len(params),7))
    for k in range(len(params)):
        al,mu,beta,Re,Ri,Ti=params[k]; H=m*g*np.sin(al*np.pi/180); Ctr=mu*beta*m*g*np.cos(al*np.pi/180)
        xx=0.;vv=0.;integ=0.;F=0.;Rhat=15.;peak=0.;ss=0.;sat=0.;util=0.;vmax=0.;work=0.
        for i in range(n):
            om=abs(vv)*G_CAD/r; T=min(Ti,PC/max(om,1e-9)); C=max(0.,min(Ctr,eta*G_CAD*(T-S*TB/(G1*np.sqrt(eta)))/(S*r)-Ri))
            err=xr[i]-Q*np.round(xx/Q); e=xr[i]-xx; dr=0. if abs(vr[i])<1e-6 else np.sign(vr[i]);
            cmd=H+(Rhat if observer else 15.)*dr+m*(ar[i]+12*(vr[i]-vv)+16*err+32*integ)
            target=min(C,max(-C,cmd)); saturated=abs(cmd-target)>1e-8; sat+=saturated
            if not saturated or (cmd-target)*err<0:integ+=dt*err
            F=target if lag==0 else F+(1-np.exp(-dt/lag))*(target-F)
            F=min(C,max(-C,F)); peak=max(peak,abs(e));ss+=e*e;util=max(util,abs(cmd)/max(C,1e-9));vmax=max(vmax,abs(vv))
            if i==n-1:break
            old=vv; net=F-H
            if abs(old)<1e-12:vv=np.sign(net)*max(abs(net)-Re,0.)*dt/m
            else:
                vv=old+dt*(net-Re*np.sign(old))/m
                if old*vv<0 and abs(net)<=Re:vv=0.
            xx+=dt*(old+vv)/2; work+=max(0.,F*(old+vv)/2)*dt
            if observer and abs(old)>.015 and old*vv>0:
                Rinst=np.sign(old)*(F-H-m*(vv-old)/dt); Rinst=min(25.,max(10.,Rinst));Rhat+=(1-np.exp(-dt/.1))*(Rinst-Rhat)
        out[k]=np.array([peak*1000,np.sqrt(ss/n)*1000,100*sat/n,util,vmax,work,abs(xr[-1]-xx)*1000])
    return out

def main():
    p=transformed(G_CAD,G1,TB);p=[(a,.97*mu,b,R,I,.97*T+.03*I*S*r/(eta*G)) for a,mu,b,R,I,T in p]
    d=certified_run(40,1,p,step=.05); ref=reference(d);rows=[];summ=[];plotdata=[]
    for dt in [.004,.002]:
        t=np.linspace(0,ref[-1,0],int(np.ceil(ref[-1,0]/dt))+1);x,v,a=[np.interp(t,ref[:,0],ref[:,j]) for j in [1,2,3]]
        for lag in [0.,.02]:
            for obs in [False,True]:
                out=simulate(t,x,v,a,np.array(ROB),obs,lag)
                for p0,rr in zip(ROB,out):rows.append(dict(dt=dt,lag_s=lag,observer=obs,alpha=p0[0],mu=p0[1],beta=p0[2],Re=p0[3],Ri=p0[4],Ti=p0[5],peak_mm=rr[0],rms_mm=rr[1],sat_pct=rr[2],peak_util=rr[3],vmax_m_s=rr[4],positive_wheel_work_J=rr[5],terminal_mm=rr[6]))
                row=dict(dt=dt,lag_s=lag,observer=obs,duration_s=d['optimized'],worst_peak_mm=out[:,0].max(),worst_rms_mm=out[:,1].max(),saturated_vertices=int((out[:,2]>0).sum()),worst_sat_pct=out[:,2].max(),max_util=out[:,3].max(),vertices_meet_1mm=int((out[:,0]<=1).sum()),max_speed=out[:,4].max(),worst_terminal_mm=out[:,6].max());summ.append(row);print(row,flush=True)
                if dt==.002 and lag==.02:plotdata.append((obs,out))
    write_csv('coupled_tracking_vertices.csv',rows);write_csv('coupled_tracking_summary.csv',summ)
    plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(1,2,figsize=(7.05,2.35),layout='constrained')
    for obs,out in plotdata:
        col='#20577d' if obs else '#b05c2a';lab='Drag observer' if obs else 'Fixed drag FF';ax[0].plot(np.arange(1,len(out)+1),np.sort(out[:,0]),label=lab,color=col);ax[1].plot(np.arange(1,len(out)+1),np.sort(out[:,1]),label=lab,color=col)
    for a0,lab in zip(ax,['Peak error (mm)','RMS error (mm)']):a0.set(xlabel='Rank among 64 vertices',ylabel=lab);a0.grid(alpha=.2);a0.legend(frameon=False,fontsize=7)
    fig.savefig(Path(__file__).parent/'figures/coupled_tracking.pdf');plt.close(fig)
if __name__=='__main__':main()
