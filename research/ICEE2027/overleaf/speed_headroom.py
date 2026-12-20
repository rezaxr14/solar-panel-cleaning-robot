"""V9: exact time inversion and reserved-speed tracking experiment.
No actual velocity is clipped. Force model and observer from V8 are unchanged.
A speed reserve is an offline sensitivity study, not a hard feedback guarantee.
"""
from pathlib import Path
import numpy as np
import analyze
from certify import certified_run
from source_paths import curves
from coupled_tracking import simulate, G_CAD, G1, TB
from shared_retime import transformed
from design_window import NMAX
from analyze import ROB, m, g, r, G, eta, S, write_csv

V_DES=1/6

def exact_reference(d,dt):
    """Exact physical-time inverse in each affine squared-rate cell.
    At shared boundaries use the outgoing polynomial (last endpoint incoming).
    The cubic path and its one-sided acceleration are evaluated analytically.
    """
    pieces=[]; start=0.
    for u,ps,w in d['out']:
        for i,(h,c,lo,hi,s) in enumerate(ps):
            dur=2*h/(np.sqrt(w[i])+np.sqrt(w[i+1])); pieces.append((start,dur,u[i],h,w[i],w[i+1],c[0])); start+=dur
    t=np.linspace(0,start,int(np.ceil(start/dt))+1)
    ends=np.cumsum([p[1] for p in pieces]); ids=np.minimum(np.searchsorted(ends,t,side='right'),len(pieces)-1)
    arr=np.array([p[:6] for p in pieces]); arr=arr[ids]; tau=t-arr[:,0]; h=arr[:,3]; w0=arr[:,4]; w1=arr[:,5]
    slope=(w1-w0)/h; du=tau*np.sqrt(w0)+.25*slope*tau*tau; y=np.clip(du/h,0,1); w=np.maximum(w0+slope*du,0)
    co=np.array([p[6] for p in pieces])[ids]; qp=(co[:,0]*y+co[:,1])*y+co[:,2]; qpp=(2*co[:,0]*y+co[:,1])/h
    p=curves(d['T'])[0]; x=p(arr[:,2]+h*y)*d['scale']; v=qp*np.sqrt(w); a=qpp*w+.5*qp*slope
    assert np.all(np.isfinite(a)) and abs(t[-1]-d['optimized'])<1e-7 and abs(v[-1])<1e-8
    return t,x,v,a

def run():
    p=transformed(G_CAD,G1,TB); p=[(a,.97*mu,b,R,I,.97*T+.03*I*S*r/(eta*G)) for a,mu,b,R,I,T in p]
    rows=[]; summaries=[]; original=analyze.V[0]
    try:
        for reserve in [0.,.03,.05,.08,.10]:
            analyze.V[0]=V_DES*(1-reserve)
            d=certified_run(40,1,p,step=.05)
            for dt in [.002,.001]:
                t,x,v,a=exact_reference(d,dt); assert np.max(abs(v))<=analyze.V[0]+1e-8
                # same controller and mechanical vertices as V8; no velocity clipping
                out=simulate(t,x,v,a,np.array(ROB),True,.02)
                for p0,rr in zip(ROB,out): rows.append(dict(speed_reserve=reserve,dt=dt,alpha=p0[0],mu=p0[1],beta=p0[2],Re=p0[3],Ri=p0[4],Ti=p0[5],peak_mm=rr[0],rms_mm=rr[1],sat_pct=rr[2],peak_util=rr[3],vmax_m_s=rr[4],positive_wheel_work_J=rr[5],terminal_mm=rr[6]))
                row=dict(speed_reserve=reserve,dt=dt,duration_s=t[-1],ref_max_m_s=np.max(abs(v)),worst_peak_mm=out[:,0].max(),worst_rms_mm=out[:,1].max(),saturated_vertices=int((out[:,2]>0).sum()),max_speed=out[:,4].max(),speed_violation_vertices=int((out[:,4]>V_DES+1e-8).sum()),shaft_speed_violation_vertices=int((out[:,4]*G_CAD/r*60/(2*np.pi)>NMAX+1e-8).sum()),vertices_meet_1mm=int((out[:,0]<=1).sum()),worst_terminal_mm=out[:,6].max()); summaries.append(row); print(row,flush=True)
    finally: analyze.V[0]=original
    write_csv('speed_headroom_vertices.csv',rows);write_csv('speed_headroom_summary.csv',summaries)
if __name__=='__main__':run()
