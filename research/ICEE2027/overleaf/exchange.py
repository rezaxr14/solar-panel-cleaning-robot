"""Adaptive polynomial constraint generation on a fixed path-rate grid.
Run: python exchange.py. All results conditional; no hardware measurements.
"""
from certify import *
from scipy.sparse import vstack

def extremizers(p):
    roots=P.polyroots(P.polyder(p)); y=np.array([0.,1.]+[float(z.real) for z in roots if abs(z.imag)<1e-9 and 0<z.real<1]); v=P.polyval(y,p)
    return y[np.argmin(v)],y[np.argmax(v)],min(v),max(v)

def exchange_phase(pieces,clock=1.,tol=1e-6,rounds=12):
    n=len(pieces)+1; h=np.array([p[0] for p in pieces]); M,b,lim=constraints(pieces,clock)
    lower=0.; upper=float('inf'); best=None; history=[]; cuts=0
    def add(i,j,y,kind):
        dt,cs,lo,hi,_=pieces[i]; c=cs[j]; q=np.polyval(c,y); qp=np.polyval(np.polyder(c),y)/dt; v=np.array([1-y,y]); a=qp*v+q*np.array([-1,1])/(2*dt)
        if kind==0:return q*q*v/V[j]**2
        if kind==1:return a/hi[j]
        return a/lo[j]
    for it in range(rounds):
        def lp(c):
            z=linprog(c,A_ub=M,b_ub=b,bounds=lim,method='highs'); assert z.success,z.message; return z.x
        w=lp(-np.ones(n)); w=(1-1e-8)*w+1e-8*min(clock,1/phase_cap(pieces)**2)
        for _ in range(50):
            grad=gradient(w,h);v=lp(grad);gap=max(0.,grad@(w-v))
            if gap<1e-9*max(1,timecost(w,h)):break
            ls=minimize_scalar(lambda z:timecost((1-z)*w+z*v,h),bounds=(0,.999999),method='bounded',options={'xatol':1e-10})
            if ls.fun>=timecost(w,h)-1e-12:break
            w=(1-ls.x)*w+ls.x*v
        J=timecost(w,h); grad=gradient(w,h); v=lp(grad); lower=max(lower,J-max(0,grad@(w-v)))
        rows=[]; ids=[]; k=1.
        for i,(dt,cs,lo,hi,_) in enumerate(pieces):
            wp=np.array([w[i],w[i+1]-w[i]])
            for j,c in enumerate(cs):
                p=c[::-1]; vel=P.polymul(P.polymul(p,p),wp); _,yv,_,vm=extremizers(vel)
                ap=P.polyadd(P.polymul(P.polyder(p)/dt,wp),p*wp[1]/(2*dt)); yl,yh,al,ah=extremizers(ap)
                for ratio,y,kind in [(vm/V[j]**2,yv,0),(ah/hi[j],yh,1),(al/lo[j],yl,2)]:
                    k=max(k,np.sqrt(max(0.,ratio)))
                    if ratio>1+tol:rows.extend(add(i,j,y,kind));ids.extend([i,i+1])
        k*=1+1e-9; cand=J*k
        if cand<upper:upper=cand;best=w/k**2
        history.append(dict(iteration=it,lower=lower,upper=upper,gap_pct=100*(upper-lower)/lower,cuts=cuts,raw_factor=k))
        if not rows:break
        count=len(rows)//2; C=coo_matrix((rows,(np.repeat(np.arange(count),2),ids)),shape=(count,n)).tocsr(); M=vstack([M,C],format='csr'); b=np.r_[b,np.ones(count)];cuts+=count
    k,_,_=audit(pieces,best); assert k<1+1e-7 and upper>=lower-1e-5
    return best,history

def exchange_run(T,sx=1.,step=.025,params=ROB):
    start=time.perf_counter(); out=[]; hist=[]
    for u,p in phase_data(T,sx,params,step):
        w,h=exchange_phase(p);out.append((u,p,w));hist.append(h)
    low=sum(h[-1]['lower'] for h in hist);up=sum(timecost(w,np.diff(u)) for u,p,w in out)
    return dict(T=T,scale=sx,step=step,optimized=up,lower=low,gap_pct=100*(up-low)/low,rounds=max(len(h) for h in hist),cuts=sum(h[-1]['cuts'] for h in hist),runtime=time.perf_counter()-start,out=out,history=hist)

if __name__=='__main__':
    from shared_retime import transformed
    shared_params=transformed(30.,5.,.5)
    rows=[]
    for T,s,h in [(40,1,.2),(40,1,.1),(40,1,.05),(40,1,.025),(28,1,.025),(47,1,.025),(28,.1,.025)]:
        r=exchange_run(T,s,h,params=shared_params);d={k:v for k,v in r.items() if k not in ('out','history')};rows.append(d);print(d,flush=True)
    write_csv('exchange.csv',rows)
    prev=np.genfromtxt(ROOT/'certificate_grid_v14.csv',delimiter=',',names=True); a=[r for r in rows if r['T']==40 and r['scale']==1]
    plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(1,2,figsize=(7.05,2.35),layout='constrained');ax[0].plot(prev['step'],prev['upper'],'--s',label='One-shot / inner',color='#b57642');ax[0].plot([r['step'] for r in a],[r['optimized'] for r in a],'-o',label='Adaptive cuts',color='#20577d');ax[0].plot(prev['step'],prev['lower'],':',label='Initial lower bound',color='#287a65');ax[0].set(xscale='log',xlabel='Max. source interval (s)',ylabel='Duration (s)');ax[0].invert_xaxis();ax[0].legend(frameon=False,fontsize=7)
    ax[1].plot(prev['step'],prev['relative_gap_pct'],'--s',label='One-shot / inner',color='#b57642');ax[1].plot([r['step'] for r in a],[max(r['gap_pct'],1e-7) for r in a],'-o',label='Adaptive cuts',color='#20577d');ax[1].set(xscale='log',yscale='log',xlabel='Max. source interval (s)',ylabel='Numerical bracket width (%)');ax[1].invert_xaxis()
    for a in ax:a.grid(alpha=.2,which='both')
    fig.savefig(F/'exchange.pdf');plt.close(fig)
