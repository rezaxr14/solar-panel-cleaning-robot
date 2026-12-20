"""Conditional shared-drive retiming. Torque floor is hypothetical, not catalog motor rating."""
import numpy as np
import analyze
from exchange import exchange_run
from engineering_audit import motor_required,save

def transformed(G,G1,Tb):
    return [(a,mu,b,R,I,G/25.3*(T-2.25*Tb/(G1*np.sqrt(.85)))) for a,mu,b,R,I,T in analyze.ROB]

def main():
    rows=[]
    for G,G1 in ((25.3,4.6),(30,5)):
        for Tb in (0,.25,.5,.6,.75,1.):
            p=transformed(G,G1,Tb)
            cap=min(analyze.capacity(q)[0] for q in p if q[0]==25)
            lo,hi=analyze.bounds(p,1)
            row=dict(G=G,G1=G1,brush_Nm=Tb,required_floor_Nm=motor_required(G,G1,Tb=Tb),worst_capacity_N=cap,uphill_accel_max_m_s2=hi,steady_uphill_feasible=bool(hi>0),duration_s=float('nan'),lower_s=float('nan'),gap_pct=float('nan'))
            if hi>1e-5:
                z=exchange_run(40,1.,.05,params=p); row.update(duration_s=z['optimized'],lower_s=z['lower'],gap_pct=z['gap_pct'])
            print(row,flush=True); rows.append(row)
    save('shared_retime.csv',rows)

def plot_margin():
    import matplotlib.pyplot as plt
    from pathlib import Path
    plt.rcParams.update({'font.size':8,'legend.fontsize':7,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(figsize=(3.43,2.38),layout='constrained'); B=np.linspace(0,1,401)
    for G,G1,color in [(25.3,4.6,'#a94e37'),(30,5,'#20577d')]:
        vals=[analyze.bounds(transformed(G,G1,Tb),1)[1] for Tb in B]
        ax.plot(B,vals,label=f'{G:g}:1',color=color)
        crit=(.7-motor_required(G,G1,Tb=0))*G1*np.sqrt(.85)/2.25
        ax.plot(crit,0,'o',color=color,ms=4)
        ax.annotate(f'{crit:.3f}',(crit,0),xytext=(0,7 if G==25.3 else -14),textcoords='offset points',ha='center',color=color,fontsize=7)
    ax.axhline(0,ls='--',color='0.35',lw=.8); ax.axvline(.5,ls=':',color='0.35',lw=.8)
    ax.set(xlabel='Aggregate first-stage brush torque (N m)',ylabel='Worst uphill acceleration (m/s²)',ylim=(-3.9,.6),xlim=(0,1)); ax.legend(frameon=False,loc='lower left'); ax.grid(alpha=.2)
    fig.savefig(Path(__file__).resolve().parent/'figures'/'shared_margin.pdf'); plt.close(fig)
if __name__=='__main__':
    main(); plot_margin()
