from feedback_v16 import *
from validate_shared_retime_v15 import capacities
p,*_=capacities(35.,5.,.6)
oldv=analyze.V[0];olda=analyze.A[0];analyze.V[0]=.14;analyze.A[0]=.08
try:d=certified_run(40,1,p,step=.05)
finally:analyze.V[0]=oldv;analyze.A[0]=olda
# Independent calibration set of 12 randomly sampled interiors, separate from test seed 2027.
rng=np.random.default_rng(281);train=rng.uniform([0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(12,6));t,x,v,a=exact_reference(d,.002)
rows=[]
for kp,kd,ki,bw in [(100,20,100,35),(225,30,200,35),(400,40,500,50),(625,50,1000,60),(900,65,3000,80),(400,25,400,80),(625,35,800,100),(225,20,100,100),(900,35,900,120)]:
    out=run_plant(t,x,v,a,train,3,.02,.00002,kp,kd,.03,0.,False,0.,ki,bw)
    row=dict(kp=kp,kd=kd,ki=ki,bw=bw,peak_mm=out[:,0].max(),max_speed=out[:,3].max(),score=out[:,0].max()+1000*max(0,out[:,3].max()-1/6));rows.append(row);print(row,flush=True)
write_csv('pid_tuning_v16.csv',rows);best=min(rows,key=lambda r:r['score']);print('best',best,flush=True)
rng=np.random.default_rng(2027);params=np.vstack((np.array(ROB),rng.uniform([0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(32,6))))
rows=[]
for dt,lag,noise,delay,var,scale in [(.001,.02,.00002,0.,False,0.),(.002,.02,.00002,0.,False,0.),(.001,.03,.00005,.002,True,0.),(.001,.02,.00002,0.,False,.0001),(.001,.02,.00002,0.,False,.0005)]:
    t,x,v,a=exact_reference(d,dt);out=run_plant(t,x,v,a,params,3,lag,noise,best['kp'],best['kd'],.03,delay,var,scale,best['ki'],best['bw'])
    row=dict(dt=dt,lag=lag,noise=noise,delay=delay,varying=var,scale_error=scale,mode=3,duration_s=t[-1],peak_mm=out[:,0].max(),rms_mm=out[:,1].max(),pass_1mm=int((out[:,0]<=1).sum()),max_speed=out[:,3].max(),max_shaft_rpm=out[:,4].max());rows.append(row);print(row,flush=True)
write_csv('pid_tuned_v16.csv',rows)
