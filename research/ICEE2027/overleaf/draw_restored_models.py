"""Refined vector diagram; original V2 illustrations preserved unmodified."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Circle,FancyArrowPatch,Arc
out=Path(__file__).parent/'figures'/'mechanics_refined.pdf'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'pdf.fonttype':42})
ink='#1d2833'; blue='#175a88'; orange='#a64c22'; gray='#637381'; light='#dbe9f2'; steel='#cbd3da'
fig,ax=plt.subplots(1,2,figsize=(7.12,2.30),layout='constrained')
def setup(a,x,y): a.set(xlim=x,ylim=y,aspect='equal');a.axis('off')
def arrow(a,p,q,label,off=(0,0),col=blue):
 a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=11,color=col,lw=1.25,zorder=8)); a.text(*(np.array(q)+off),label,color=col,ha='center',va='center',zorder=10)
def dim(a,p,q,text,off=(0,0)):
 a.annotate('',q,p,arrowprops=dict(arrowstyle='<->',color=ink,lw=.8));a.text(*((np.array(p)+q)/2+off),text,ha='center',va='center',color=ink)
# Inclined planar free body.
a=ax[0];setup(a,(-.55,5.45),(-.38,3.35));a.text(-.48,3.18,'(a) Inclined longitudinal travel',weight='bold',color=ink)
al=np.deg2rad(25); e=np.array([np.cos(al),np.sin(al)]); n=np.array([-np.sin(al),np.cos(al)]); O=np.array([.05,.06]);p=lambda s,h:O+s*e+h*n
C=p(2.45,.67);a.plot(*np.array([p(0,0),p(5.5,0)]).T,color=ink,lw=1.5);a.plot([O[0],2.0],[O[1],O[1]],color=gray,ls=':',lw=.8);a.add_patch(Arc(O,1.8,1.8,theta1=0,theta2=25,color=ink));a.text(1.32,.27,r'$\alpha$',color=ink)
a.add_patch(Polygon([p(1.15,.38),p(3.7,.38),p(3.7,1.03),p(1.15,1.03)],fc=light,ec=ink,lw=.8,zorder=2))
for s in [1.55,3.3]:a.add_patch(Circle(p(s,.2),.2,fc=steel,ec=ink,lw=.8,zorder=3))
a.add_patch(Circle(C,.042,fc=ink,zorder=9));arrow(a,C,C+np.array([0,-1.2]),r'$mg$',(.25,-.04),orange);arrow(a,C,C+1.1*n,r'$N$',(-.12,.13));arrow(a,p(3.3,.07),p(4.95,.07),r'$F_x$',(.04,.22));arrow(a,p(1.55,.07),p(.35,.07),r'$R_e$',(-.12,.16),orange)
arrow(a,p(4.0,.85),p(4.85,.85),r'$+x$',(.03,.19),gray)
a.text(.10,-.24,r'$N\simeq mg\cos\alpha,\quad |F_x|\leq\mu\beta N$',fontsize=8,color=ink)
# Sharp-step moment balance in horizontal coordinates.
a=ax[1];setup(a,(-.3,5.5),(-.38,3.35));a.text(-.24,3.18,'(b) Wheel at sharp-step contact',weight='bold',color=ink)
r=1.;h=1/3;d=np.sqrt(2*r*h-h*h);C=np.array([1.9,1.]);K=C+np.array([d,h-r]);a.fill_between([K[0],5.1],[-.12,-.12],[h,h],color=steel,alpha=.75);a.plot([.05,K[0],K[0],5.1],[0,0,h,h],color=ink,lw=1.4)
a.add_patch(Circle(C,r,fc=light,ec=ink,lw=1.1,zorder=3));a.add_patch(Circle(C,.045,fc=ink,zorder=10));a.add_patch(Circle(K,.045,fc=orange,zorder=10));a.plot([C[0],K[0]],[C[1],K[1]],ls='--',color=gray,zorder=5);a.text(2.23,.77,r'$r$',zorder=8)
arrow(a,C,C+[0,-.77],r'$W$',(-.18,-.01),orange);arrow(a,C,C+[1.05,0],r'$P$',(.17,0));a.add_patch(FancyArrowPatch((1.32,1.54),(2.42,1.61),connectionstyle='arc3,rad=-.67',arrowstyle='-|>',mutation_scale=11,lw=1.25,color=blue,zorder=8));a.text(1.88,1.91,r'$\tau$',color=blue,ha='center')
a.plot([C[0],C[0]],[C[1]+.15,2.62],ls=':',color=gray,lw=.7);a.plot([K[0],K[0]],[K[1]+.05,2.62],ls=':',color=gray,lw=.7);dim(a,(C[0],2.50),(K[0],2.50),r'$d$',(0,.15));dim(a,(4.83,0),(4.83,h),r'$h$',(.24,0));dim(a,(4.35,h),(4.35,C[1]),r'$r-h$',(.28,0));a.annotate('Pivot',K,xytext=(3.08,.61),color=orange,arrowprops=dict(arrowstyle='-',color=gray,lw=.7),zorder=11)
a.text(.10,-.24,r'$d=\sqrt{2rh-h^2},\quad \tau+P(r-h)\geq Wd$',fontsize=8,color=ink)
fig.savefig(out);plt.close(fig)
