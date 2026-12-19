import numpy as np
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
X=[0,4.8,0,0,4.8,0,0,4.8,0,0,0]; Z=[0,0,0,3,3,3,6,6,6,3,0]
DATA={28:([0,3,6,8,11,14,16,19,22,24,28],X,Z),40:([0,6,8,10,16,18,20,26,28,30,40],X,Z),47:([0,12,17,19,25,27,29,33,39,41,43,45,47],[0,9.3,0,0,4.7,0,0,4.7,9.3,4.7,0,0,0],[0,0,0,3,3,3,6,6.1,6.1,6,6,3,0])}
V=1/6; A=1.0

def curves(T,rest=True):
 t,x,z=DATA[T]; tt=[0,32.7,33,33.3,40,40.85,41,41.15,45,47] if T==47 else [0,T]; th=[0,0,2,0,0,0,-2,0,0,0] if T==47 else [0,0]
 out=[]
 for u,y in [(t,x),(t,z),(tt,th)]:
  p=PchipInterpolator(u,y)
  if rest:
   d=p.derivative()(u); d[[0,-1]]=0
   p=CubicHermiteSpline(u,y,d)
  out.append(p)
 return out
