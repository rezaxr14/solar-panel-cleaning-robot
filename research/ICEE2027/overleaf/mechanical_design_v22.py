"""Step geometry/load design map and involute contact-pressure analysis."""
from pathlib import Path
import csv
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from gear_screen_v20 import gear_pair
from obstacle_screen_v20 import MASS, GRAVITY, WHEEL_RADIUS, ETA, ETA1, TOTAL_RATIO, FIRST_RATIO, DESIGN_FACTOR, INTERNAL_RESISTANCE_N, RESERVE, EQUIVALENT_INERTIA_FACTOR

ROOT=Path(__file__).resolve().parent
FIG=ROOT/"figures"

def write(name,rows):
    with (ROOT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def step(load,mu,height,samples=2001):
    r,m,g=WHEEL_RADIUS,MASS,GRAVITY
    grade=math.radians(25)
    phi0=math.acos(1-height/r)
    s=np.linspace(0,1,samples)
    phi=phi0*(1-3*s*s+2*s*s*s)
    omega=phi0*(6*s-6*s*s)
    acc=phi0*(6-12*s)
    c,sn=np.cos(phi),np.sin(phi)
    ft0=load*m*(r*acc+g*np.sin(grade+phi))
    n0=load*m*(g*np.cos(grade+phi)-r*omega**2)
    fa0=(1-load)*m*(g*math.sin(grade)+r*(c*acc+sn*omega**2))+10
    cap=RESERVE*mu*(1-load)*m*g*math.cos(grade)
    tau0=EQUIVALENT_INERTIA_FACTOR*load*m*r*r*acc+r*ft0
    lo,hi=0.,math.inf
    impossible=False
    def bound(k,b):
        nonlocal lo,hi,impossible
        k,b=np.broadcast_arrays(k,b)
        impossible |= bool(np.any((abs(k)<1e-12)&(b<0)))
        pos,neg=k>1e-12,k< -1e-12
        if pos.any(): hi=min(hi,float(np.min(b[pos]/k[pos])))
        if neg.any(): lo=max(lo,float(np.max(b[neg]/k[neg])))
    bound(-sn,n0-1e-6)
    for z in (-1.,1.):
        bound(-z*c-RESERVE*mu*sn,RESERVE*mu*n0-z*ft0)
        bound(z*np.ones_like(s),cap-z*fa0)
    assert np.min(fa0)>0
    feasible=not impossible and lo<=hi
    Q=float(np.max(abs(tau0-r*c*lo)+r*abs(fa0+lo))) if feasible else math.nan
    tm=DESIGN_FACTOR/(ETA*TOTAL_RATIO)*(Q/RESERVE+r*INTERNAL_RESISTANCE_N)+DESIGN_FACTOR*.60/(FIRST_RATIO*ETA1)
    if feasible:
        assert np.min(n0+lo*sn)>0
        assert np.max(abs(ft0-lo*c)-RESERVE*mu*(n0+lo*sn))<1e-7
        assert np.max(abs(fa0+lo)-cap)<1e-7
    return dict(load_fraction=load,mu=mu,height_mm=round(1000*height,9),duration_s=1.,drag_N=10.,
                contact_feasible=feasible,assist_N=lo,motor_loaded_Nm=tm,passes_floor=feasible and tm<=.7)

def mesh(zp,zg,module,width,stage):
    a=math.radians(20)
    rp,rg=module*zp/2,module*zg/2
    up,ug=rp*math.sin(a),rg*math.sin(a)
    approach=math.sqrt((rg+module)**2-(rg*math.cos(a))**2)-ug
    recess=math.sqrt((rp+module)**2-(rp*math.cos(a))**2)-up
    pb=math.pi*module*math.cos(a)
    cr=(approach+recess)/pb
    left,right=recess-pb,pb-approach
    assert 1<cr<2 and -approach<left<right<recess
    assert up-approach>0 and ug-recess>0
    row=gear_pair("mesh",stage,zg/zp,zp,zg,module,width,2.39,.6,1.)
    E=210000/(2*(1-.3**2))
    Fn=row["mesh_normal_N"]
    def p(x):
        R=(up+x)*(ug-x)/(up+ug)
        return np.sqrt(Fn*E/(math.pi*width*R))
    pitch=float(p(0))
    single=max(float(p(left)),float(p(right)))
    tip=max(float(p(-approach)),float(p(recess)))
    bend=row["mesh_tangential_N"]/(width*module*math.pi*(.154-.912/zg))
    assert math.isclose(pitch,row["pitch_hertz_MPa"],rel_tol=1e-10)
    x=np.linspace(-approach,recess,1001)
    share=np.where((x>=left)&(x<=right),1.,.5)
    return dict(stage=stage,gear_teeth=zg,motor_Nm=2.39,contact_ratio=cr,
        approach_mm=approach,recess_mm=recess,single_start_mm=left,single_end_mm=right,
        pitch_MPa=pitch,single_max_MPa=single,full_load_endpoint_MPa=tip,driven_gear_bending_MPa=bend),x,p(x),p(x)*np.sqrt(share)

def main():
    loads=np.arange(10,44)/100
    heights=np.arange(2,16)
    rows=[step(float(l),mu,h/1000) for mu in (.6,.8,1.) for h in heights for l in loads]
    write("step_design_v22.csv",rows)
    for l,mu,h,tm in ((.10,.8,10,.676339568),(.25,.8,10,.748066403),(.25,.8,2,.675709159)):
        assert abs(step(l,mu,h/1000,4001)["motor_loaded_Nm"]-tm)<1e-5
    valid=[r for r in rows if r["mu"]==.8 and r["height_mm"]==10 and r["passes_floor"]]
    assert [round(r["load_fraction"],2) for r in valid]==[.10,.11,.12,.13,.14]
    assert not any(r["contact_feasible"] for r in rows if r["mu"]==.6 and r["height_mm"]==10)
    for a in rows:
        b=step(a["load_fraction"],a["mu"],a["height_mm"]/1000,4001)
        assert a["contact_feasible"]==b["contact_feasible"]
        assert a["passes_floor"]==b["passes_floor"]
        if a["contact_feasible"]:
            assert abs(a["motor_loaded_Nm"]-b["motor_loaded_Nm"])<1e-4
    plt.rcParams.update({"font.size":9,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42})
    fig,ax=plt.subplots(figsize=(3.45,2.8),layout="constrained")
    grid=np.array([2 if a["passes_floor"] else 1 if a["contact_feasible"] else 0 for a in rows if a["mu"]==.8]).reshape(len(heights),len(loads))
    colors=["#d7dce0","#e7ad55","#287c82"]
    ax.pcolormesh(np.r_[loads-.005,loads[-1]+.005],np.r_[heights-.5,heights[-1]+.5],grid,
        cmap=ListedColormap(colors),norm=BoundaryNorm([-.5,.5,1.5,2.5],3))
    ax.plot(.25,10,"ko",ms=4,label="Original case")
    ax.plot(.10,10,"k^",ms=5,label="Redistributed load")
    ax.set(xlabel="Local supported-mass fraction",ylabel="Step height (mm)",xticks=[.1,.2,.3,.4])
    handles=[Patch(color=c,label=t) for c,t in zip(colors,["Contact/traction limited","Motor torque limited","Passes 0.70 N m"])]
    ax.legend(handles=handles+ax.get_legend_handles_labels()[0],fontsize=6.5,loc="upper right",frameon=True)
    fig.savefig(FIG/"step_design_v22.pdf")
    plt.close(fig)
    data=[]
    fig,axes=plt.subplots(2,1,figsize=(3.45,3.8),layout="constrained")
    for i,(zp,zg,mod,b,stage) in enumerate(((18,90,1,30,1),(18,108,2,40,2),(18,126,2,40,2))):
        row,x,full,shared=mesh(zp,zg,mod,b,stage)
        data.append(row)
        if i==1: continue
        ax=axes[0 if i==0 else 1]
        ax.plot(x,full,ls="--",lw=1,color="#777777",label="Full load on one pair")
        ax.plot(x,shared,lw=1.5,color="#287c82",label="Ideal equal sharing")
        ax.axvspan(row["single_start_mm"],row["single_end_mm"],color="#e7ad55",alpha=.24,label="Single-pair interval")
        ax.axvline(0,lw=.8,color="black",ls=":")
        ax.set(ylabel="Pressure (MPa)",title=f"Stage {stage}: {zp}/{zg} teeth")
    axes[-1].set_xlabel("Distance from pitch point (mm)")
    axes[0].legend(frameon=False,fontsize=6.7)
    fig.savefig(FIG/"mesh_contact_v22.pdf")
    plt.close(fig)
    assert abs(data[0]["single_max_MPa"]-499.942588)<1e-4
    assert abs(data[2]["single_max_MPa"]-443.812758)<1e-4
    write("mesh_contact_v22.csv",data)
    print("PASS V22:",len(rows),"step design points,",len(data),"involute meshes")

if __name__=="__main__":
    main()
