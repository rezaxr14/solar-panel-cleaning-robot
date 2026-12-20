"""Preliminary tooth stress and simultaneous wheel/assist torque screen.
Material and pressure angle are design assumptions; no fatigue or multibody qualification.
"""
import csv, math, re, zipfile, sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from analyze import m,g,r,eta,S
ROOT=Path(__file__).resolve().parent
rho=.97; E=210000.; nu=.3; alpha0=np.deg2rad(20); K=1.5

def save(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def face_widths(source):
    """Extract axial vertex spans from either the original MATLAB STEP folder or its ZIP archive."""
    rows=[]
    source=Path(source)
    for name in ['Pinion 1','Gear 1','Pinion 2','Gear 2']:
        member='MATLAB/'+name+'_Default_sldprt.STEP'
        if source.is_dir():
            candidates=[source/member, source/'MATLAB'/(name+'_Default_sldprt.STEP')]
            step_path=next((x for x in candidates if x.exists()),None)
            if step_path is None:
                raise FileNotFoundError(f'Missing STEP geometry: {member} under {source}')
            raw=step_path.read_bytes()
        else:
            with zipfile.ZipFile(source) as z:
                raw=z.read(member)
        text=raw.decode(errors='replace')
        pts={k:tuple(map(float,t.split(','))) for k,t in re.findall(r'#(\d+)\s*=\s*CARTESIAN_POINT\s*\(\s*[^,]*,\s*\(([^)]+)\)',text) if len(t.split(','))==3}
        refs=re.findall(r'VERTEX_POINT\s*\(\s*[^,]*,\s*#(\d+)\s*\)',text)
        a=np.array([pts[k] for k in refs if k in pts]);rad=np.hypot(a[:,0],a[:,1]);b=a[rad>.85*rad.max()]
        rows.append(dict(part=name,axial_vertex_span_mm=np.ptp(b[:,2])))
    save('gear_face_widths_v17.csv',rows)
    return [round(x['axial_vertex_span_mm'],5) for x in rows]

def gear(zp,zg,mod,width,torque):
    rp=mod*zp/2;rg=mod*zg/2;Ft=K*1000*torque/rp; Fn=Ft/np.cos(alpha0)
    # Lewis factor for standard 20 degree full-depth involute, module convention
    Y=np.pi*(.154-.912/zp)
    bend=Ft/(width*mod*Y)
    equivR=np.sin(alpha0)*rp*rg/(rp+rg); equivE=E/(2*(1-nu**2))
    hertz=np.sqrt(Fn*equivE/(np.pi*width*equivR))
    contact=(np.sqrt((rp+mod)**2-(rp*np.cos(alpha0))**2)+np.sqrt((rg+mod)**2-(rg*np.cos(alpha0))**2)-(rp+rg)*np.sin(alpha0))/(np.pi*mod*np.cos(alpha0))
    return Ft,bend,hertz,contact

def gears(widths):
    rows=[]
    for T in [.7,2.39,8.36]:
        for stage,zp,zg,mod,b,t in [(1,18,90,1,min(widths[:2]),T),(2,18,126,2,min(widths[2:]),5*np.sqrt(eta)*T)]:
            for fraction in [.5,1.]:
                vals=gear(zp,zg,mod,b*fraction,t)
                rows.append(dict(motor_torque_Nm=T,stage=stage,pinion_teeth=zp,gear_teeth=zg,module_mm=mod,assumed_effective_width_mm=b*fraction,dynamic_load_factor=K,pinion_torque_Nm=t,mesh_tangential_N=vals[0],lewis_MPa=vals[1],pitch_hertz_MPa=vals[2],contact_ratio=vals[3]))
    save('gear_strength_v17.csv',rows);return rows

def step_screen(G,Tb,torque,grade,lam,mu,duration,ns=2001,external_drag=25.):
    # Prescribed local wheel pivot; remaining wheels support complementary load.
    # Constant hub assistance P and same motor torque budget for both branches.
    # A linear interval intersection over all sampled states.
    a=np.deg2rad(grade); phi0=np.arccos((r-.01)/r); s=np.linspace(0,1,ns)
    phi=phi0*(1-3*s*s+2*s**3);om=phi0*(6*s-6*s*s)/duration;acc=phi0*(6-12*s)/duration**2
    mass=lam*m; W=mass*g; ax=r*(np.cos(phi)*acc+np.sin(phi)*om**2)
    f0=mass*r*acc+W*np.sin(a+phi);f1=-np.cos(phi)
    n0=W*np.cos(a+phi)-mass*r*om**2;n1=np.sin(phi)
    tau0=.25*r*r*acc+r*f0; tau1=r*f1
    # Nonlocal wheels provide hub assist, uphill motion, and the full external drag allowance.
    assist0=(1-lam)*m*(g*np.sin(a)+ax)+external_drag;assist1=1.
    assistcap=rho*mu*(1-lam)*m*g*np.cos(a)
    totalcap=rho*r*(eta*G*(torque-S*Tb/(5*np.sqrt(eta)))/(S*r)-15.)
    lo=0.;hi=1e6
    def constrain(b,c): # b*P <= c
        nonlocal lo,hi
        b,c=np.broadcast_arrays(b,c)
        if np.any((np.abs(b)<1e-12)&(c<0)):lo=1.;hi=0.;return
        pos=b>1e-12;neg=b< -1e-12
        if pos.any():hi=min(hi,float(np.min(c[pos]/b[pos])))
        if neg.any():lo=max(lo,float(np.max(c[neg]/b[neg])))
    constrain(-n1,n0-1e-6)
    for sign in [-1,1]:
        constrain(sign*f1-rho*mu*n1,rho*mu*n0-sign*f0)
        constrain(sign*assist1,assistcap-sign*assist0)
        for sign2 in [-1,1]:
            constrain(sign*tau1+sign2*r*assist1,totalcap-sign*tau0-sign2*r*assist0)
    feasible=hi>=lo and hi>=0
    return dict(ratio=G,brush_Nm=Tb,motor_Nm=torque,grade_deg=grade,load_fraction=lam,mu=mu,duration_s=duration,external_drag_N=external_drag,samples=ns,assist_lower_N=lo,assist_upper_N=hi,feasible=feasible,total_wheel_torque_cap_Nm=totalcap)

def main():
    widths=face_widths(sys.argv[1]) if len(sys.argv)>1 else [30.,30.,40.,40.]
    rows=gears(widths)
    step=[step_screen(G,Tb,T,grade,lam,mu,d) for G,Tb in [(30,.5),(35,.6)] for T in [.7,2.39] for grade in [0,25] for lam in [.25,.5,.75] for mu in [.6,.8,1.] for d in [.5,1.,2.]]
    for x in step:
        y=step_screen(x['ratio'],x['brush_Nm'],x['motor_Nm'],x['grade_deg'],x['load_fraction'],x['mu'],x['duration_s'],4001)
        assert x['feasible']==y['feasible']
    save('step_shared_v17.csv',step)
    recovery=[step_screen(35,Tb,T,25,lam,mu,d,external_drag=R) for Tb in [.6,0.] for T in [.7,2.39] for R in [10.,17.5,25.] for lam in [.25,.5,.75] for mu in [.6,.8,1.] for d in [.5,1.,2.]]
    save('step_recovery_v17.csv',recovery)
    for z in recovery:
        if z['motor_Nm']==.7 and z['load_fraction']==.25 and z['mu']==.8 and z['duration_s']==1.:print('step recovery',z)
    for G in [30,35]:
        for T in [.7,2.39]:
            for a in [0,25]:
                sub=[z for z in step if z['ratio']==G and z['motor_Nm']==T and z['grade_deg']==a]; print(G,T,a,sum(x['feasible'] for x in sub),len(sub))
    for z in rows:
        if z['assumed_effective_width_mm'] in [15,20]:print(z)
    plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(1,2,figsize=(7.05,2.5),layout='constrained')
    for stage in [1,2]:
        q=[z for z in rows if z['stage']==stage and z['assumed_effective_width_mm']==([15,20][stage-1])];ax[0].plot([z['motor_torque_Nm'] for z in q],[z['lewis_MPa'] for z in q],'o-',label=f'Stage {stage}');ax[1].plot([z['motor_torque_Nm'] for z in q],[z['pitch_hertz_MPa'] for z in q],'o-',label=f'Stage {stage}')
    for a,l in zip(ax,['Lewis bending stress (MPa)','Pitch-point contact pressure (MPa)']):a.set(xlabel='Motor shaft torque (N m)',ylabel=l);a.grid(alpha=.2);a.legend(frameon=False)
    fig.savefig(ROOT/'figures'/'gear_strength_v17.pdf');plt.close(fig)
if __name__=='__main__':main()
