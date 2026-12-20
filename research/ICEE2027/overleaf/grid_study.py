"""Grid refinement for the 40 s reference; run after certify.py."""
from certify import *
from shared_retime import transformed
if __name__=='__main__':
 params=transformed(30.,5.,.5)
 rows=[bracket(40,1,step=h,params=params) for h in [.2,.1,.05,.025,.0125]]
 write_csv('certificate_grid_v14.csv',rows)
