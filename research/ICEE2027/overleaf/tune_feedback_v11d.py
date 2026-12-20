from feedback_v11 import *
oldv=analyze.V[0];olda=analyze.A[0];analyze.V[0]=.15;analyze.A[0]=.1
try:p=planning_params();d=certified_run(40,1,p,step=.05)
finally:analyze.V[0]=oldv;analyze.A[0]=olda
t,x,v,a=exact_reference(d,.002);params=np.array([ROB11[i] for i in [38,45,60,63]])
rows=[]
for kp in [2500.,3000.,3500.,4000.]:
 for kd in [200.,250.,300.]:
  for ml in [.01,.02,.03,.04,.05]:
   out=run_plant_v11(t,x,v,a,params,1,.02,.00002,kp,kd,ml,0.,35.,0.)
   row=dict(kp=kp,kd=kd,model_lag=ml,worst_peak_mm=out[:,0].max(),pass_1mm=int((out[:,0]<=1).sum()),case38=out[0,0],case45=out[1,0],case60=out[2,0],case63=out[3,0])
   rows.append(row);print(row,flush=True)
with open(ROOT/'tune_feedback_v11d.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
