"""Grid refinement for the 40 s reference; run after certify.py."""
from certify import *
if __name__=='__main__':
 rows=[bracket(40,1,step=h) for h in [.2,.1,.05,.025,.0125]]
 write_csv('certificate_grid.csv',rows)
