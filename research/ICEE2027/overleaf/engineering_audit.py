"""Phase-II catalog transcription + STEP geometry audit. No measured data.
Usage: python engineering_audit.py [path/to/MATLAB]
"""
from pathlib import Path
import re, sys, csv, math, hashlib
import numpy as np
import matplotlib.pyplot as plt
from collections import Counter
ROOT=Path(__file__).resolve().parent
M=28.01; g=9.81; r=.03; eta=.85; S=2.25; V=10/60; a=np.deg2rad(25)
# Phase II, Fig. 2-2, embedded image4.png; catalog torques in kgf cm.
ratios=[9,13.5,24,31.6,37,45,57,73.6,86,95,133,160,172,201,244,401,501,627]
raw={12:([380,255,145,110,93,76,60,47,40,36,26,21,20,17,14,9,7,5],[315,210,120,90,76,63,50,38,33,30,21,17,16,14,12,7,6,5],[.45,.6,1,1.2,1.4,1.6,2,2.7,3.1,3.5,4.3,5.2,5.6,6.6,8,10,10,10]),24:([555,370,210,160,135,111,88,68,58,53,38,31,29,25,21,12,10,8],[460,310,175,130,113,93,73,57,48,44,31,26,24,21,17,11,9,7],[.48,.63,1,1.3,1.5,1.7,2.1,2.9,3.3,3.7,4.6,5.6,6,7.1,8,10,10,10])}
def save(name,rows):
 with (ROOT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def audit_step(folder):
 rows=[]
 for name,rad in [('Wheel',30),('Pinion 1',10),('Gear 1',46),('Pinion 2',20),('Gear 2',110)]:
  p=folder/(name+'_Default_sldprt.STEP');data=p.read_bytes();s=data.decode(errors='replace')
  assert re.search(r'SI_UNIT\s*\(\s*\.MILLI\.\s*,\s*\.METRE\.\s*\)',s)
  radii={i:float(v) for i,v in re.findall(r'#(\d+)\s*=\s*CYLINDRICAL_SURFACE\s*\(\s*[^,]+,\s*#\d+,\s*([\d.E+-]+)\s*\)',s)}
  refs=re.findall(r'ADVANCED_FACE\s*\(\s*[^,]+,\s*\([^)]*\),\s*#(\d+)',s); counts=Counter(round(radii[i],6) for i in refs if i in radii)
  rows.append(dict(part=name,outer_cyl_radius_mm=rad,outer_cyl_faces=counts[rad],largest_cyl_radius_mm=max(counts),sha256=hashlib.sha256(data).hexdigest()))
 assert [x['outer_cyl_faces'] for x in rows]==[360,18,90,18,108]
 save('cad_geometry.csv',rows);return rows

def catalog():
 rows=[]
 for voltage,(nl,loaded,t) in raw.items():
  for k,n0,n,tk in zip(ratios,nl,loaded,t):
   T=tk*.0980665
   rows.append(dict(voltage=voltage,internal_ratio=k,no_load_rpm=n0,rated_rpm=n,rated_torque_Nm=T,rated_mech_W=T*n*2*np.pi/60,v0_report_m_min=2*np.pi*r*n0/25.3,v_rated_report_m_min=2*np.pi*r*n/25.3,v0_cad_m_min=2*np.pi*r*n0/30,v_rated_cad_m_min=2*np.pi*r*n/30))
 return rows

def motor_required(G,G1,Re=25,Ri=15,Tb=.5):
 # Shared shaft, factored wheel demand plus factored aggregate brush output torque.
 F=M*g*np.sin(a)+Re+Ri
 eta1=np.sqrt(eta)
 return S*(r*F/(G*eta)+Tb/(G1*eta1))

def main():
 folder=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'../../MATLAB'
 if folder.exists(): print(audit_step(folder))
 else: print('STEP files not found; catalog analysis still runs.')
 rows=catalog();save('motor_catalog.csv',rows)
 req=[]
 for G,G1 in [(25.3,4.6),(30,5)]:
  n=V*G/r*60/(2*np.pi)
  for Tb in (0,.25,.5,.75,1):
   T=motor_required(G,G1,Tb=Tb); req.append(dict(G=G,G1=G1,Tbrush_Nm=Tb,input_rpm=n,input_torque_Nm=T,input_mech_W=T*n*2*np.pi/60))
 save('shared_drive.csv',req)
 print('catalog highest no-load rpm',max(x['no_load_rpm'] for x in rows),'max rated mechanical W',max(x['rated_mech_W'] for x in rows))
 print('requirements',req)
 plt.rcParams.update({'font.size':8,'axes.labelsize':8,'legend.fontsize':7,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
 fig,ax=plt.subplots(1,2,figsize=(7.05,2.42),layout='constrained')
 for volt,col,mark in [(12,'#8b673d','s'),(24,'#20577d','o')]:
  rr=[x for x in rows if x['voltage']==volt];ax[0].scatter([x['rated_rpm'] for x in rr],[x['rated_torque_Nm'] for x in rr],label=f'{volt} V rated points',color=col,marker=mark,s=17)
 for G,G1,col,mark in [(25.3,4.6,'#a94e37','D'),(30,5,'#287a65','^')]:
  rr=[x for x in req if x['G']==G];n=rr[2]['input_rpm'];T=rr[2]['input_torque_Nm'];ax[0].scatter(n,T,marker=mark,color=col,s=38,label=f'{G:g}:1 required');ax[1].plot([x['Tbrush_Nm'] for x in rr],[x['input_mech_W'] for x in rr],marker=mark,color=col,label=f'{G:g}:1')
 ax[0].axvline(555,ls=':',color='.4');ax[0].text(585,.035,'555 rpm no-load\nceiling (catalog)',fontsize=7)
 ax[0].set(xlabel='Custom gearbox input speed (rpm)',ylabel='Torque (N m)',xlim=(0,1730),ylim=(0,1.15));ax[0].legend(frameon=False,loc='upper center',ncol=2)
 ax[1].axhline(max(x['rated_mech_W'] for x in rows),color='.4',ls=':',label='Highest catalog rated point');ax[1].set(xlabel='Aggregate brush output torque (N m)',ylabel='Factored input mechanical power (W)',ylim=(0,160));ax[1].legend(frameon=False)
 for a0 in ax:a0.grid(alpha=.2)
 fig.savefig(ROOT/'figures'/'motor_audit.pdf');plt.close(fig)
if __name__=='__main__':main()
