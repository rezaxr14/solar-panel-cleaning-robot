from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch, Polygon
from source_paths import DATA, curves
from validate_shared_retime_v15 import reserve_params
from exchange import exchange_run
ROOT=Path(__file__).resolve().parent; FIG=ROOT/'figures'; FIG.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})

# Fig. 2: inclined-plane free-body and branch-specific gearbox torque flow.
fig,ax=plt.subplots(1,2,figsize=(7.05,2.45),layout='constrained')
a=ax[0];a.set_aspect('equal');a.axis('off')
alpha=np.deg2rad(25);t=np.array([np.cos(alpha),np.sin(alpha)]);n=np.array([-np.sin(alpha),np.cos(alpha)])
base=np.array([.25,.25]);end=base+3.5*t
a.plot([base[0]-.15,end[0]+.2],[base[1]-.15*t[1]/t[0],end[1]],lw=2,color='.25')
center=base+1.65*t+.43*n
corners=[center-.8*t-.18*n,center+.8*t-.18*n,center+.8*t+.18*n,center-.8*t+.18*n]
a.add_patch(Polygon(corners,closed=True,fill=False,lw=1.4))
for off in [-.52,.52]:
    wc=center+off*t-.20*n;a.add_patch(Circle(wc,.14,fill=False,lw=1.3))
# Longitudinal traction, resistance, gravity and normal load.
a.add_patch(FancyArrowPatch(center+.05*n,center+.92*t+.05*n,arrowstyle='->',mutation_scale=10,lw=1.2));a.text(*(center+.95*t+.05*n),r'$F_x$',va='center')
a.add_patch(FancyArrowPatch(center-.05*n,center-.68*t-.05*n,arrowstyle='->',mutation_scale=10,lw=1.1));a.text(*(center-.82*t-.05*n),r'$R_e$',ha='right')
a.add_patch(FancyArrowPatch(center+.35*t+.1*n,center+.35*t-.62*np.array([0.,1.]),arrowstyle='->',mutation_scale=10,lw=1.1));a.text(*(center+.38*t-.67*np.array([0.,1.])),r'$mg$',ha='left')
a.add_patch(FancyArrowPatch(center-.3*t-.1*n,center-.3*t+.58*n,arrowstyle='->',mutation_scale=10,lw=1.1));a.text(*(center-.35*t+.63*n),r'$N$',ha='right')
a.text(.35,.05,r'$\alpha=25^\circ$')
a.text(.15,2.15,'(a) Longitudinal force balance',fontsize=8)
a.set_xlim(-.05,4.3);a.set_ylim(-.05,2.45)

b=ax[1];b.axis('off')
def box(x,y,w,h,label):
    rect=Rectangle((x,y),w,h,fill=False,lw=1.2);b.add_patch(rect);b.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=8)
box(.05,1.05,.88,.58,'Servo motor\n$T_m,\;\omega_m$')
box(1.35,1.05,.78,.58,'Stage 1\n$G_1,\;\eta_1$')
box(2.65,1.05,.78,.58,'Stage 2\n$G_2,\;\eta_2$')
box(4.0,1.05,.82,.58,'Drive wheels\n$F_x$')
box(1.35,.10,1.10,.52,'Brushes\n$T_b$')
for x1,x2 in [(.93,1.35),(2.13,2.65),(3.43,4.0)]:
    b.add_patch(FancyArrowPatch((x1,1.34),(x2,1.34),arrowstyle='->',mutation_scale=10,lw=1.1))
b.add_patch(FancyArrowPatch((1.75,1.05),(1.90,.62),arrowstyle='->',mutation_scale=10,lw=1.1))
b.text(.05,2.15,'(b) Shared-drive torque allocation',fontsize=8)
b.set_xlim(-.05,4.95);b.set_ylim(-.05,2.45)
fig.savefig(FIG/'shared_drive_v15.pdf');plt.close(fig)

# Fig. 5: workspace reference and angular motion.
fig,ax=plt.subplots(1,2,figsize=(7.05,2.5),layout='constrained')
for T,style,label in [(40,'-','40-s reference'),(47,'--','47-s reference')]:
    q=curves(T);u=np.linspace(0,T,1500);x=q[0](u);z=q[1](u)
    ax[0].plot(x,z,style,lw=1.2,label=label)
    ax[0].scatter(DATA[T][1],DATA[T][2],s=10)
ax[0].set(xlabel='$x$ (m)',ylabel='$z$ (m)',title='Workspace path');ax[0].grid(alpha=.2);ax[0].legend(frameon=False,fontsize=7)
q=curves(47);u=np.linspace(0,47,1200)
ax[1].plot(u,q[2](u),lw=1.2)
ax[1].axhline(0,color='.4',lw=.7)
ax[1].set(xlabel='Source time $u$ (s)',ylabel=r'$\theta$ (deg)',title='Auxiliary angular reference',xlim=(30,43));ax[1].grid(alpha=.2)
fig.savefig(FIG/'path_reference_v15.pdf');plt.close(fig)

# Fig. 6: adaptive exchange convergence under the V15 reserved force envelope.
params=reserve_params(30.,5.,.5);steps=[.2,.1,.05,.025];data=[]
for h in steps:
    r=exchange_run(40,1.,h,params=params)
    data.append(r);print('exchange',h,r['optimized'],r['lower'],r['gap_pct'],r['cuts'],r['runtime'],flush=True)
fig,ax=plt.subplots(1,2,figsize=(7.05,2.35),layout='constrained')
ax[0].plot(steps,[d['optimized'] for d in data],'-o',label='Feasible upper bound')
ax[0].plot(steps,[d['lower'] for d in data],':s',label='Numerical lower bound')
ax[0].set(xscale='log',xlabel='Maximum source interval $h$ (s)',ylabel='Retimed duration (s)',title='Grid refinement');ax[0].invert_xaxis();ax[0].legend(frameon=False,fontsize=7)
ax[1].plot(steps,[max(d['gap_pct'],1e-7) for d in data],'-o')
ax[1].set(xscale='log',yscale='log',xlabel='Maximum source interval $h$ (s)',ylabel='Bracket width (%)',title='Numerical optimality bracket');ax[1].invert_xaxis()
for a in ax:a.grid(alpha=.2,which='both')
fig.savefig(FIG/'exchange_v15.pdf');plt.close(fig)
