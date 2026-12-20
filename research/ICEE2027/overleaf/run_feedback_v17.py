from feedback_v17 import *
from validate_shared_retime_v15 import capacities

def main():
    p,*_=capacities(35.,5.,.6)
    ov=analyze.V[0];oa=analyze.A[0];analyze.V[0]=.14;analyze.A[0]=.08
    try:d=certified_run(40,1,p,step=.05)
    finally:analyze.V[0]=ov;analyze.A[0]=oa
    rng=np.random.default_rng(281);train=rng.uniform([0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(12,6)); t,x,v,a=exact_reference(d,.002)
    tune=[]
    for mode,choices in [(3,[(100,20,100,35),(225,30,200,35),(400,40,500,50),(625,50,1000,60),(900,65,3000,80),(400,25,400,80),(625,35,800,100),(225,20,100,100),(900,35,900,120),(225,20,1000,100),(400,35,2000,100),(900,65,6000,120)]),(1,[(kp,kd,0,bw) for kp,kd in [(400,40),(625,50),(900,65)] for bw in [25,35,50,65]])]:
        for kp,kd,ki,bw in choices:
            outs=[run_plant(t,x,v,a,train,mode,lag,noise,kp,kd,.03,delay,var,0.,ki,bw,bw) for lag,noise,delay,var in [(.02,.00002,0.,False),(.03,.00005,.002,True)]]
            peak=max(z[:,0].max() for z in outs);vm=max(z[:,3].max() for z in outs)
            row=dict(mode=mode,kp=kp,kd=kd,ki=ki,bw=bw,score=peak+1000*max(0,vm-1/6),peak_mm=peak,max_speed=vm);tune.append(row);print('tune',row,flush=True)
    write_csv('tuning_v17.csv',tune)
    best={mode:min([z for z in tune if z['mode']==mode],key=lambda z:z['score']) for mode in [1,3]};print('best',best,flush=True)
    rng=np.random.default_rng(2027);params=np.vstack((np.array(ROB),rng.uniform([0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(32,6))))
    rows=[]
    for dt,lag,noise,delay,var,scale,spacing in [(.001,.02,.00002,0.,False,0.,0.),(.002,.02,.00002,0.,False,0.,0.),(.001,.03,.00005,.002,True,0.,0.),(.001,.02,.00002,0.,False,.0005,0.),(.001,.02,.00002,0.,False,.0005,.25),(.001,.03,.00005,.002,True,.0005,.25),(.002,.03,.00005,.002,True,.0005,.25)]:
        t,x,v,a=exact_reference(d,dt)
        for mode in [1,3]:
            z=best[mode];out=run_plant(t,x,v,a,params,mode,lag,noise,z['kp'],z['kd'],.03,delay,var,scale,z['ki'],z['bw'],z['bw'],spacing)
            row=dict(dt=dt,lag=lag,noise=noise,delay=delay,varying=var,scale_error=scale,anchor_spacing=spacing,mode=mode,duration_s=t[-1],peak_mm=out[:,0].max(),rms_mm=out[:,1].max(),pass_1mm=int((out[:,0]<=1).sum()),max_speed=out[:,3].max(),max_shaft_rpm=out[:,4].max());rows.append(row);print('test',row,flush=True)
    write_csv('feedback_v17.csv',rows)
if __name__=='__main__':main()
