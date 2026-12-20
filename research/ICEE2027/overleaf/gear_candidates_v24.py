"""Contact demand for the three candidate second-stage gears."""
from pathlib import Path
import csv
from mechanical_design_v22 import mesh
ROOT=Path(__file__).resolve().parent
def main():
    rows=[]
    for z in (126,136,144):
        row,*_=mesh(18,z,2,40,2)
        rows.append(row)
    for row,expected in zip(rows,(443.812758,442.276199,441.193194)):
        assert abs(row["single_max_MPa"]-expected)<1e-5
    for row,expected in zip(rows,(1178.8033,1197.9482,1212.1701)):
        assert abs(row["full_load_endpoint_MPa"]-expected)<1e-3
    with (ROOT/"gear_candidates_v24.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print("PASS V24 candidate mesh geometry",rows,flush=True)
if __name__=="__main__":main()
