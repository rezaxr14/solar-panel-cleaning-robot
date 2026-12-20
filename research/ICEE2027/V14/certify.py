"""A posteriori continuous-interval feasibility and same-grid optimality bracket.
Point constraints give an outer relaxation; exact extrema expose violations.
A uniform rate correction produces a certified feasible upper bound on time.
All results are conditional on the reduced force model and fixed spline grid.
"""
from analyze import *
from numpy.polynomial import polynomial as P

def constraints(pieces,clock=1.):
 n=len(pieces)+1; rr=[];cc=[];dd=[];bb=[]
 def add(i,b,d):
  rr.extend([len(bb)]*2);cc.extend([i,i+1]);dd.extend(b);bb.append(d)
 for i,(h,cs,lo,hi,sgn) in enumerate(pieces):
  for j,c in enumerate(cs):
   for y in (0.,.5,1.):
    p=np.polyval(c,y);pp=np.polyval(np.polyder(c),y)/h
    b=np.array([1-y,y]);add(i,p*p*b,V[j]**2)
    ab=pp*b+p*np.array([-1,1])/(2*h);add(i,ab,hi[j]);add(i,-ab,-lo[j])
 return coo_matrix((dd,(rr,cc)),shape=(len(bb),n)).tocsr(),np.array(bb),[(0,clock)]*n

def solve_relax(pieces,clock=1.):
 M,b,lim=constraints(pieces,clock);h=np.array([p[0] for p in pieces]);
 def lp(c):
  z=linprog(c,A_ub=M,b_ub=b,bounds=lim,method='highs');assert z.success,z.message;return z.x
 w=lp(-np.ones(len(lim)))
 if np.min(w)<=0: w=(1-1e-5)*w+1e-5*min(clock,1/phase_cap(pieces)**2)
 assert np.min(w)>0
 for _ in range(30):
  grad=gradient(w,h);v=lp(grad);gap=grad@(w-v)
  if gap<1e-8*max(1,timecost(w,h)):break
  ls=minimize_scalar(lambda l:timecost((1-l)*w+l*v,h),bounds=(0,.999999),method='bounded',options={'xatol':1e-10})
  if ls.fun>=timecost(w,h)-1e-10:break
  w=(1-ls.x)*w+ls.x*v
 grad=gradient(w,h);v=lp(grad);gap=max(0,grad@(w-v));assert np.max(M@w-b)<1e-7
 return w,gap

def extrema(poly):
 # polynomial coefficients in ascending order. Include stationary roots in the open cell.
 rr=P.polyroots(P.polyder(poly)); y=[0.,1.]+[float(z.real) for z in rr if abs(z.imag)<1e-9 and 0<z.real<1]
 v=P.polyval(y,poly);return min(v),max(v)

def audit(pieces,w):
 speed=0.;acc=0.; k=1.
 for i,(h,cs,lo,hi,sgn) in enumerate(pieces):
  a,b=w[i],w[i+1]; wp=np.array([a,b-a]);
  for j,c in enumerate(cs):
   p=c[::-1]; vel=P.polymul(P.polymul(p,p),wp); _,vm=extrema(vel)
   ap=P.polyadd(P.polymul(P.polyder(p)/h,wp),p*(b-a)/(2*h)); al,ah=extrema(ap)
   speed=max(speed,np.sqrt(max(0,vm))/V[j]);acc=max(acc,ah/hi[j],al/lo[j]);
 k=max(1.,speed,np.sqrt(acc))
 return k,speed,acc

def bracket(T,sx=1.,step=.025,clock=1.,params=ROB):
 start=time.perf_counter(); ph=phase_data(T,sx,params,step); btime=relax=lower=0.; K=1.;speed=acc=0.;bern_gap=0.;
 for u,p in ph:
  w,gap=solve_relax(p,clock); h=np.diff(u); v=timecost(w,h);relax+=v;lower+=v-gap
  k,sv,ac=audit(p,w);K=max(K,k);speed=max(speed,sv);acc=max(acc,ac)
  if clock==1.:
   wb,gb=optimize(p); btime+=timecost(wb,h);bern_gap+=gb
 upper=relax*K # common global dilation preserves path and all limits, including clock
 if clock==1.:upper=min(upper,btime)
 assert upper>=lower-1e-5
 return dict(T=T,scale=sx,step=step,clock=clock,bernstein=btime if clock==1 else float('nan'),relaxed=relax,lower=lower,upper=upper,relative_gap_pct=100*(upper-lower)/lower,peak_speed_ratio=speed,peak_acc_ratio=acc,correction=K,runtime=time.perf_counter()-start)

if __name__=='__main__':
 rows=[]
 for T in DATA:
  for s in (.1,1.):
   d=bracket(T,s);rows.append(d);print(d,flush=True)
 for cap in (1.,4.,100.):
  d=bracket(40,.01,clock=cap);rows.append(d);print(d,flush=True)
 write_csv('certificate.csv',rows)
 plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
 fig,ax=plt.subplots(1,2,figsize=(7.05,2.4),layout='constrained')
 for i,s in enumerate((.1,1.)):
  rs=[d for d in rows if d['scale']==s];x=np.arange(3)+(.16 if i else -.16);ax[0].bar(x,[100*(d['bernstein']/d['lower']-1) for d in rs],width=.3,label=f'{s:g} m/unit',color=['#45789c','#b57642'][i]);
 ax[0].set(xticks=np.arange(3),xticklabels=['28','40','47'],xlabel='Source duration (s)',ylabel='Bernstein excess above\nfixed-grid lower bound (%)');ax[0].legend(frameon=False)
 rs=[d for d in rows if d['scale']==.01];x=np.arange(len(rs));ax[1].bar(x,[d['upper'] for d in rs],color='#45789c',width=.6,label='Feasible upper bound');ax[1].scatter(x,[d['lower'] for d in rs],marker='_',s=180,color='#c55a31',label='Lower bound');ax[1].set(xticks=x,xticklabels=['1','2','10'],xlabel='Maximum source-clock rate',ylabel='Duration (s)');ax[1].legend(frameon=False,fontsize=7)
 for a in ax:a.grid(axis='y',alpha=.2)
 fig.savefig(F/'certificate.pdf');plt.close(fig)

def certified_run(T,sx=1.,params=ROB,step=.025,clock=1.):
 out=[];K=1.
 for u,p in phase_data(T,sx,params,step):
  w,gap=solve_relax(p,clock);k,_,_=audit(p,w);K=max(K,k);out.append((u,p,w))
 K*=1+1e-9 # numerical guard, not interval arithmetic
 out=[(u,p,w/K**2) for u,p,w in out]
 return dict(T=T,scale=sx,optimized=sum(timecost(w,np.diff(u)) for u,p,w in out),out=out)
