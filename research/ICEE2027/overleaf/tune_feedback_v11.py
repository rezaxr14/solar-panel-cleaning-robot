from feedback_v11 import *
oldv=analyze.V[0];olda=analyze.A[0];analyze.V[0]=.15;analyze.A[0]=.1
try:
    p=planning_params();d=certified_run(40,1,p,step=.05)
finally: analyze.V[0]=oldv;analyze.A[0]=olda
t,x,v,a=exact_reference(d,.002)
ids=[38,45,52,53,60,63,37,62]
params=np.array(ROB11)[ids]
rows=[]
for bw in [18.,22.,26.,30.,35.]:
 for kp in [400.,600.,800.]:
  for kd in [35.,45.,55.]:
   for filt in [0.,.005,.01]:
    out=run_plant_v11(t,x,v,a,params,1,.02,.00002,kp,kd,.02,0.,bw,filt)
    rows.append(dict(bw=bw,kp=kp,kd=kd,filter_tau=filt,worst_peak_mm=out[:,0].max(),worst_rms_mm=out[:,1].max(),max_speed=out[:,3].max(),pass_1mm=int((out[:,0]<=1).sum()),peak_current=out[:,10].max()))
    print(rows[-1],flush=True)
with open(ROOT/'tune_feedback_v11.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
