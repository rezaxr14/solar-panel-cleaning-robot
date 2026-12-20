"""Analytic steady-state gear ratio design window for a shared wheel/brush drive.
Motor limits are taken from the A6M80-750H2B1-M17 catalog candidate.
"""
import numpy as np
import matplotlib.pyplot as plt
from engineering_audit import M,g,r,eta,S,V,a,save,ROOT
G1=5.; eta1=np.sqrt(eta)
RE,RI=25.,15.; mu,beta=.8,.75
TC,PC,NMAX=2.39,750.,3000.
H=M*g*np.sin(a); C=mu*beta*M*g*np.cos(a)
# Uphill, positive drive: factored shaft torque A/G+B; mechanical power omega_w*(A+B*G)
def window(Tb,acc=0,tc=TC,pc=PC,nmax=NMAX):
    F=H+RE+M*acc; A=S*r*(F+RI)/eta; B=S*Tb/(G1*eta1); w=V/r
    lo=A/(tc-B) if tc>B else np.inf
    gp=(pc/w-A)/B if B>0 else (np.inf if pc>=w*A else -np.inf)
    hi=min(nmax*2*np.pi/60/w,gp)
    return lo,hi, F<=C and lo<=hi

def metrics(G,Tb,tc=TC,pc=PC,nmax=NMAX,traction_reserve=1.0):
    w=V/r; om=G*w; B=S*Tb/(G1*eta1)
    T=min(tc,pc/om); cap=min(traction_reserve*C,traction_reserve*(eta*G*(T-B)/(S*r)-RI))
    acc=(cap-H-RE)/M if om<=nmax*2*np.pi/60 else np.nan
    A=S*r*(H+RE+RI)/eta
    return acc, A/G+B, (A/G+B)*om, om*60/(2*np.pi)

def main():
    rows=[]
    for tb in [0,.25,.5,.6,.75,1.]:
        for acc in [0,.2]:
            lo,hi,ok=window(tb,acc)
            rows.append(dict(brush_Nm=tb,target_accel_m_s2=acc,min_ratio=lo,max_ratio=hi,feasible=ok,integer_second_stage_count=int(sum(ok and lo<=G1*z/18<=hi for z in range(72,145)))))
    save('design_window.csv',rows)
    ds=[]
    for z in range(72,145):
        G=G1*z/18
        for tb in [.25,.5,.6]:
            ac,t,p,n=metrics(G,tb)
            ds.append(dict(gear2_teeth=z,ratio=G,brush_Nm=tb,uphill_accel_m_s2=ac,required_Nm=t,required_W=p,input_rpm=n,feasible=bool(ac>=0),center_distance_mm=(18+z)))
    save('ratio_sweep.csv',ds)
    plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(1,2,figsize=(7.05,2.35),layout='constrained'); B=np.linspace(0,.8,401)
    for ac,col,ls in [(0,'#20577d','-'),(.2,'#b05c2a','--')]:
        L,U,OK=zip(*[window(b,ac) for b in B]); L=np.array(L); U=np.array(U); OK=np.array(OK)
        ax[0].plot(B,L,ls=ls,color=col,label=f'Lower, $a$={ac:g}');ax[0].plot(B,U,ls=ls,color=col,alpha=.7,label=f'Upper, $a$={ac:g}')
        ax[0].fill_between(B,L,U,where=OK,color=col,alpha=.10)
    ax[0].axhline(30,color='.35',ls=':');ax[0].axvline(.5,color='.5',ls=':');ax[0].set(xlabel='Brush torque (N m)',ylabel='Total reduction',ylim=(8,60));ax[0].legend(frameon=False,fontsize=6.5,ncol=2)
    Gs=np.linspace(20,40,401)
    for tb,col in [(.25,'#287a65'),(.5,'#20577d'),(.6,'#b05c2a')]:
        ax[1].plot(Gs,[metrics(G,tb,tc=.7,pc=750.,nmax=3000.,traction_reserve=.97)[0] for G in Gs],color=col,label=f'$T_b$={tb:g} N m')
    ax[1].axhline(0,color='.35',ls=':');ax[1].axhline(.1,color='.6',ls='--',label='Planner cap');ax[1].axvline(30,color='.35',ls=':',label='30:1 current');ax[1].axvline(35,color='.55',ls='--',label='35:1 redesign');ax[1].set(xlabel='Total reduction',ylabel='Available uphill acceleration (m/s²)',ylim=(-.15,.25),title='0.7-N m torque floor; 3% reserve');ax[1].legend(frameon=False,fontsize=6.5,loc='lower right')
    for a0 in ax:a0.grid(alpha=.2)
    fig.savefig(ROOT/'figures'/'design_window.pdf');plt.close(fig)
    for row in rows:print(row)
    print('30:1 at 0.5 N m',metrics(30,.5,tc=.7,pc=750.,traction_reserve=.97));print('30:1 at 0.6 N m',metrics(30,.6,tc=.7,pc=750.,traction_reserve=.97));print('35:1 at 0.6 N m',metrics(35,.6,tc=.7,pc=750.,traction_reserve=.97));print('rated design window',window(.5,.2))
if __name__=='__main__':main()
