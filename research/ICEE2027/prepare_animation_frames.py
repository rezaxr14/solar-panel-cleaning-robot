"""Extract illustrative CAD frames from the supplied original videos (not measurements).
Usage: python prepare_animation_frames.py /path/to/Animations
"""
from pathlib import Path
import sys,cv2
from PIL import Image
ROOT=Path(__file__).resolve().parent

def get_frame(path,seconds):
    cap=cv2.VideoCapture(str(path));cap.set(cv2.CAP_PROP_POS_MSEC,seconds*1000)
    ok,frame=cap.read();cap.release()
    if not ok:raise ValueError(f'Cannot extract {path} at {seconds}s')
    return Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))

def main(folder):
    # fixed crop around the assembly, excluding software UI; do not alter components.
    g=get_frame(folder/'Gear Box Assem ani.mp4',15.5)
    g=g.crop((480,100,1160,598));g.save(ROOT/'figures'/'gear_animation.jpg',quality=94)
    b=get_frame(folder/'pully_belt mechanisim.mp4',5.8)
    b=b.crop((25,420,1890,920));b.thumbnail((1500,800));b.save(ROOT/'figures'/'belt_animation.jpg',quality=93)
if __name__=='__main__':main(Path(sys.argv[1]))
