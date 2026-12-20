"""Create cropped publication images from the original PICS directory."""
from pathlib import Path
import sys
from PIL import Image
root=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else root/'../../PICS'
for name,out,box in [('09','cad_assembly',(65,100,1620,600)),('06','cad_drivetrain',(140,195,1860,600)),('19','cad_gearbox',None),('30','cad_side',None)]:
    im=Image.open(src/(name+'.png')).convert('RGB')
    if box: im=im.crop(box)
    im.thumbnail((1500,900)); im.save(root/'figures'/(out+'.png'),optimize=True)
