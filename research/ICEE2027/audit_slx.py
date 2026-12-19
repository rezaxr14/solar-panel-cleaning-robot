"""Inspect the published SLX without MATLAB; no dynamics simulation is implied.
Usage: python audit_slx.py [path/to/Assem1.slx]
"""
import sys, zipfile, hashlib, json
from pathlib import Path
from xml.etree import ElementTree as ET
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'MATLAB'/'Assem1.slx'
raw=p.read_bytes(); report={'git_blob_sha1':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(),'scenarios':[],'contact_name_matches':[]}
with zipfile.ZipFile(p) as z:
    for name in z.namelist():
        if name.startswith('simulink/systems/') and name.endswith('.xml'):
            s=z.read(name)
            if any(x in s for x in (b'Spatial Contact Force',b'SpatialContactForce',b'Coulomb',b'Friction Force')):report['contact_name_matches'].append(name)
    for sid in (3705,3715,4331):
        name=f'simulink/systems/system_{sid}.xml'; root=ET.fromstring(z.read(name)); blocks=[]; lines=[]
        for b in root.findall('Block'):
            pp={v.get('Name'):v.text for v in b.iter('P')}; src=pp.get('SourceBlock','') or ''
            if b.get('BlockType')=='FromWorkspace' or 'Simulink-PS' in src or 'sm_lib/Joints/' in src:
                keep=['VariableName','SourceBlock','Unit','FilteringAndDerivatives','MotionActuationMode','TorqueActuationMode','SenseTorqueForce','PositionTargetValueUnits']
                blocks.append({'sid':b.get('SID'),'name':b.get('Name'),'parameters':{k:pp[k] for k in keep if k in pp}})
        for line in root.findall('Line'):
            ports=[(p.get('Name'),p.text) for p in line.iter('P') if p.get('Name') in ('Src','Dst')]
            if any(any((s or '').startswith(b['sid']+'#') for b in blocks) for _,s in ports):lines.append(ports)
        report['scenarios'].append({'xml':name,'blocks':blocks,'connections':lines})
print(json.dumps(report,indent=2))
