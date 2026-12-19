"""Vector engineering schematics based on repository CAD views PICS/04, 06, 09, and analytical models. Not dimensioned CAD exports."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, Arc, FancyArrowPatch
from scipy.interpolate import PchipInterpolator
D=Path(__file__).resolve().parent/'figures'; D.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'pdf.fonttype':42,'axes.labelsize':8,'legend.fontsize':7,'axes.spines.top':False,'axes.spines.right':False})
ink='#1d2833'; steel='#cbd3da'; blue='#175a88'; light='#dbe9f2'; orange='#a64c22'; gray='#637381'
def rect(ax,x,y,w,h,fc=steel,ec=ink,lw=.8):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=fc,edgecolor=ec,lw=lw,zorder=3))
def circle(ax,x,y,r,fc=steel,ec=ink,lw=.8): ax.add_patch(Circle((x,y),r,facecolor=fc,edgecolor=ec,lw=lw,zorder=4))
def call(ax,label,xy,xytext,ha='center'):
    ax.annotate(label,xy,xytext=xytext,ha=ha,va='center',fontsize=7.4,color=ink,arrowprops=dict(arrowstyle='-',color=gray,lw=.7,shrinkA=2,shrinkB=2),zorder=10)
def setup(ax,xlim,ylim): ax.set(xlim=xlim,ylim=ylim,aspect='equal');ax.axis('off')
# Two technical elevation views derived from the CAD images (not scale drawings).
fig,axs=plt.subplots(2,1,figsize=(7.12,3.10),layout='constrained')
a=axs[0];setup(a,(-.7,12.8),(-.65,2.15))
rect(a,.3,.15,10.7,1.22,'#e6eaed');rect(a,.15,.03,.7,1.46,steel);rect(a,10.65,.03,.7,1.46,'#d3b5a5');rect(a,11.35,.35,.92,.78,light)
for i in range(6):a.plot([11.43+i*.13]*2,[.41,1.07],color=blue,lw=.6,zorder=5)
for i in range(7):
    rect(a,2.0+i*.9,.92,.81,.34,blue)
    for k in (1,2,3):a.plot([2+i*.9+k*.2025]*2,[.92,1.26],lw=.28,color='white',zorder=4)
rect(a,5.44,.43,.89,.22,'#a9c8c8');circle(a,5.63,.54,.075,ink);circle(a,6.14,.54,.075,ink)
for x in [.45,10.95]:circle(a,x,.05,.20,gray);circle(a,x,.05,.07,'white')
rect(a,-.12,.51,.30,.44,'#d3b5a5');rect(a,.12,-.23,.28,.20,gray)
call(a,'Auxiliary side mechanism',(.18,.65),(.2,1.87),ha='left');call(a,'PV auxiliary module',(5.4,1.13),(5.7,1.86));call(a,'Drive motor',(11.8,.8),(12.35,1.86),ha='right');call(a,'Stereo camera',(5.88,.53),(6.5,-.38));call(a,'Wheel',(.45,.05),(1.45,-.38));a.text(-.55,1.83,'(a)',weight='bold',color=ink)
a=axs[1];setup(a,(-.7,12.8),(-.8,2.1))
# shafts / brushes
for yy in [.33,1.08]:
    rect(a,.75,yy-.055,10.2,.11,gray)
    rect(a,1.12,yy-.115,9.05,.23,'#b8c1c8')
    for x in np.arange(1.16,10.15,.16):a.plot([x-.035,x+.035],[yy-.20,yy+.20],lw=.6,color=gray,zorder=5)
for xx in [1.05,10.23]:rect(a,xx,.10,.18,1.20,'#a9c8c8')
for x,y,r in [(10.91,1.08,.37),(11.22,.44,.24),(10.91,.44,.17)]:
    circle(a,x,y,r,'#c5cbd1');circle(a,x,y,r*.25,'white')
    for angle in np.linspace(0,2*np.pi,22,endpoint=False):a.plot([x+(r-.035)*np.cos(angle),x+(r+.02)*np.cos(angle)],[y+(r-.035)*np.sin(angle),y+(r+.02)*np.sin(angle)],color=ink,lw=.55,zorder=5)
rect(a,11.55,.09,.78,.54,light);rect(a,11.35,.29,.20,.11,gray)
circle(a,.45,.26,.24,steel);circle(a,.45,.26,.075,'white');rect(a,.03,.75,.40,.32,'#d3b5a5');rect(a,.4,-.05,.32,.15,gray)
call(a,'Side-wheel assembly',(.45,.26),(.1,-.50),ha='left');call(a,'Dual roller brushes',(5.7,1.1),(5.5,1.75));call(a,'Two-stage gear set',(10.95,1.05),(11.7,1.75));call(a,'Brush supports',(10.3,.18),(9.35,-.50));call(a,'Main motor',(11.94,.33),(12.48,-.50),ha='right');a.text(-.55,1.75,'(b)',weight='bold',color=ink)
fig.savefig(D/'mechanical_layout.pdf');plt.close(fig)
# Free-body and obstacle geometry
fig,axs=plt.subplots(1,2,figsize=(7.12,2.05),layout='constrained')
a=axs[0];setup(a,(-.5,5.3),(-.35,3.15));alpha=np.deg2rad(25);e=np.array([np.cos(alpha),np.sin(alpha)]);n=np.array([-np.sin(alpha),np.cos(alpha)])
O=np.array([.2,.05]);C=O+2.45*e+.62*n
P=lambda s,h: O+s*e+h*n
poly=np.array([P(1.35,.28),P(3.55,.28),P(3.55,1.05),P(1.35,1.05)])
a.plot(*np.array([P(0,0),P(5,0)]).T,color=ink,lw=1.4);a.plot([O[0],2.0],[O[1],O[1]],color=gray,lw=.7,ls=':');a.add_patch(Arc(O,1.9,1.9,theta1=0,theta2=25,color=ink,lw=.8));a.text(1.3,.28,r'$\alpha=25^\circ$',fontsize=8)
a.add_patch(Polygon(poly,fc=light,ec=ink,lw=.9,zorder=2));
for s in [1.65,3.25]:circle(a,*P(s,.22),.22,'#cbd3da')
def arrow(a,p,q,label,off=(0,0),color=blue):
    p=np.array(p);q=np.array(q);a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=11,color=color,lw=1.2,zorder=8));a.text(*(q+np.array(off)),label,ha='center',va='center',color=color,fontsize=8,zorder=9)
arrow(a,C,C+np.array([0,-1.15]),r'$mg$',(.28,-.05),orange);arrow(a,C,C+1.2*n,r'$N$',(-.15,.12));arrow(a,P(3.2,.25),P(4.65,.25),r'$F_x$',(.04,.22));arrow(a,P(1.65,.25),P(.40,.25),r'$R$',(-.02,.23),orange);circle(a,*C,.045,ink);a.text(-.35,2.91,'(a) Inclined travel',weight='bold',fontsize=8)
a=axs[1];setup(a,(-.4,5.2),(-.45,3.25));r=1.0;h=r/3;d=np.sqrt(2*r*h-h*h);C=np.array([1.7,1.0]);K=C+np.array([d,h-r]);a.plot([.05,K[0],K[0],4.8],[0,0,h,h],color=ink,lw=1.4);a.fill_between([K[0],4.8],[-.15,-.15],[h,h],color=steel,alpha=.6);circle(a,*C,r,light);circle(a,*C,.055,ink);circle(a,*K,.05,orange);a.plot([C[0],K[0]],[C[1],K[1]],ls='--',color=gray,lw=.9,zorder=7);a.text(2.11,.77,r'$r$',fontsize=9,zorder=8);arrow(a,C,C+[0,-.72],r'$W$',(-.24,0),orange);a.plot([C[0],C[0]],[C[1],2.52],color=gray,ls=':',lw=.7);a.plot([K[0],K[0]],[h,2.52],color=gray,ls=':',lw=.7);a.annotate('',(C[0],2.36),(K[0],2.36),arrowprops={'arrowstyle':'<->','lw':.8,'color':ink});a.text((C[0]+K[0])/2,2.48,r'$d$',ha='center');a.annotate('',(4.45,0),(4.45,h),arrowprops={'arrowstyle':'<->','lw':.8,'color':ink});a.text(4.62,h/2,r'$h$',va='center');call(a,'Step corner',K,(3.72,1.13));a.text(-.25,2.94,'(b) Wheel at first contact',weight='bold',fontsize=8)
fig.savefig(D/'mechanics.pdf');plt.close(fig)
