"""Publication figures from original SolidWorks exports and analytical model.
No synthetic robot geometry: Fig. 1 uses PICS/09, PICS/21, cad_gearbox.png and the
four original STEP tooth profiles with their Simscape assembly transforms.
"""
from pathlib import Path
import xml.etree.ElementTree as ET
import subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch, Arc, ConnectionPatch, Circle
from matplotlib.collections import PolyCollection, LineCollection
from PIL import Image
import cadquery as cq

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":8, "pdf.fonttype":42,
                     "axes.spines.top":False, "axes.spines.right":False})
INK="#18232c"; BLUE="#205b7c"; ORANGE="#a34e24"; GRAY="#62727d"

def clean(ax):
    ax.set_axis_off()
def photo(ax, file, crop):
    im=Image.open(REPO/"PICS"/file).convert("RGB").crop(crop)
    ax.imshow(im, interpolation="antialiased")
    clean(ax)
    return im
def label(ax, text, xy, xytext, ha="center"):
    ax.annotate(text, xy=xy, xytext=xytext, ha=ha, va="center", fontsize=8,
                color=INK, arrowprops=dict(arrowstyle="-",lw=.75,color=INK),
                bbox=dict(fc="white",ec="none",pad=1.0),annotation_clip=False)
def panel(ax, text):
    ax.text(0,1.0,text,transform=ax.transAxes,ha="left",va="bottom",
            fontsize=9,fontweight="bold",color=INK)

# Read local transforms within the original gearbox subassembly.
xml=ET.parse(REPO/"MATLAB"/"Assem1.xml")
for node in xml.iter():
    node.tag=node.tag.split("}")[-1]
box=next(e for e in xml.iter("Instance") if e.get("name")=="Gear Box Assem-1")
names=("Pinion 1","Gear 1","Pinion 2","Gear 2")
poses={}
for name in names:
    node=next(e for e in box.iter("Instance") if e.get("name")==name+"-1")
    T=node.find("Transform")
    R=np.fromstring(T.findtext("Rotation"),sep=" ").reshape(3,3)
    p=1000*np.fromstring(T.findtext("Translation"),sep=" ")
    assert np.allclose(R.T@R,np.eye(3),atol=1e-7)
    assert np.allclose(R[:,2],[0,0,1],atol=1e-7)
    poses[name]=(R,p)
assert abs(np.linalg.norm(poses["Gear 1"][1][:2]-poses["Pinion 1"][1][:2])-54)<.01
assert abs(np.linalg.norm(poses["Gear 2"][1][:2]-poses["Pinion 2"][1][:2])-126)<.01
assert np.allclose(poses["Gear 1"][1][:2],poses["Pinion 2"][1][:2],atol=.01)
assert abs(poses["Gear 1"][1][2]-poses["Pinion 2"][1][2])>30

def gear_face(name):
    solid=cq.importers.importStep(str(REPO/"MATLAB"/(name+"_Default_sldprt.STEP"))).val()
    expected={"Pinion 1":10,"Gear 1":46,"Pinion 2":20,"Gear 2":110}[name]
    width={"Pinion 1":30,"Gear 1":30,"Pinion 2":40,"Gear 2":40}[name]
    # A gear may have a recessed tooth rim, so the largest-area end face
    # can belong to the hub. Take the actual mid-width section first.
    # The STEP part origin and face widths are checked against the solid.
    bounds=solid.BoundingBox()
    assert bounds.zmin < width/2 < bounds.zmax, (name,bounds.zmin,bounds.zmax)
    section=cq.Workplane("XY").newObject([solid]).section(width/2).val()
    def outer_radius(f):
        bb=f.BoundingBox()
        return max(bb.xlen,bb.ylen)/2
    def valid(f):
        return f.geomType()=="PLANE" and abs(f.normalAt().z)>.999 and abs(outer_radius(f)-expected)<.6
    candidates=[f for f in section.Faces() if valid(f)]
    source="mid-width section"
    if not candidates:
        # Exact planar tooth-rim face is the fallback, never the hub.
        candidates=[f for f in solid.Faces() if valid(f)]
        source="tooth-rim end face"
    assert candidates, (name,expected,[(round(outer_radius(f),3),round(f.Area(),3))
                           for f in solid.Faces() if f.geomType()=="PLANE"])
    face=max(candidates,key=lambda f:f.Area())
    assert len(face.outerWire().Edges())>10, (name,"missing tooth perimeter")
    print(f"{name}: {source}; outer radius {outer_radius(face):.3f} mm; "
          f"{len(face.outerWire().Edges())} perimeter edges",flush=True)
    return face

def xy(v,name,origin):
    R,p=poses[name]
    arr=np.array([q.toTuple() for q in v])@R.T+p
    arr=arr-origin
    return np.column_stack((-arr[:,1],arr[:,0]))

def draw_gear(ax,name,origin,color):
    face=gear_face(name)
    verts,tri=face.tessellate(.025)
    pts=xy(verts,name,origin)
    ax.add_collection(PolyCollection(pts[np.asarray(tri,dtype=int)],facecolor=color,
                                   edgecolors="none",antialiased=False))
    outlines=[]
    for wire in face.Wires():
        for edge in wire.Edges():
            vv,_=edge.sample(.025)
            outlines.append(xy(vv,name,origin))
    ax.add_collection(LineCollection(outlines,colors=INK,linewidths=.38))
    p=poses[name][1]-origin
    ax.plot(-p[1],p[0],"+",color=BLUE,ms=5,mew=.7,zorder=10)

def gear_pair(ax,pinion,gear,stage,teeth,distance):
    origin=poses[pinion][1]
    draw_gear(ax,gear,origin,"#d5d9dc")
    draw_gear(ax,pinion,origin,"#a8c0ce")
    rp={"Pinion 1":10,"Pinion 2":20}[pinion]
    rg={"Gear 1":46,"Gear 2":110}[gear]
    ax.set(xlim=(-rp-7,distance+rg+7),ylim=(-rg-9,rg+11),aspect="equal")
    clean(ax)
    ax.set_title(f"Stage {stage}: {teeth} teeth",fontsize=8,pad=2,color=INK)
    # Shaft spacing is reported in the manuscript; omit it here to keep the
    # gearbox inset uncluttered and avoid crowding the lower border.

def rasterize_pdf(path, dpi=240):
    stem=Path("/tmp/icee2027_original_schematic")
    subprocess.run(["pdftoppm","-f","1","-singlefile","-png","-r",str(dpi),
                    str(path),str(stem)],check=True,capture_output=True)
    png=stem.with_suffix(".png")
    assert png.is_file(), png
    return Image.open(png).convert("RGB")

def fig1():
    # Keep the original schematic and original CAD drivetrain image. The
    # completed-robot render is deliberately not included in this figure.
    fig=plt.figure(figsize=(7.05,5.95),facecolor="white")

    schematic=rasterize_pdf(FIG/"alternatives"/"fig1_v2_schematic.pdf")
    a=fig.add_axes([.025,.535,.95,.45])
    a.imshow(schematic,interpolation="antialiased")
    clean(a)
    # Tight callout around the three gears in schematic panel (b). Its left
    # edge begins beyond the brush-support plate; the brushes are not boxed.
    a.add_patch(Rectangle((.8146,.1582),.0743,.2391,transform=a.transAxes,
                          fill=False,ec="black",lw=1.35,zorder=20))
    a.annotate("",xy=(.925,.255),xytext=(.8889,.255),xycoords="axes fraction",
               arrowprops=dict(arrowstyle="-|>",color="black",lw=1.25),
               annotation_clip=False)

    drivetrain=Image.open(FIG/"cad_drivetrain.png").convert("RGB")
    b=fig.add_axes([.035,.27,.93,.26])
    b.imshow(drivetrain,interpolation="antialiased")
    clean(b)
    # Tight CAD callout around the gear train only. The green brush-support
    # plate is deliberately outside the rectangle; the arrow points to motor.
    b.add_patch(Rectangle((.7880,.1775),.0941,.6494,transform=b.transAxes,
                          fill=False,ec="black",lw=1.35,zorder=20))
    b.annotate("",xy=(.985,.50),xytext=(.8821,.50),xycoords="axes fraction",
               arrowprops=dict(arrowstyle="-|>",color="black",lw=1.2),
               annotation_clip=False)

    # Retain the original oblique gearbox view and add the two actual STEP
    # face sections, each rendered in its own axial mesh plane.
    fig.add_artist(Rectangle((.025,.025),.95,.22,transform=fig.transFigure,
                             fill=False,ec="black",lw=1.05,zorder=15))
    fig.text(.5,.232,"Gearbox detail",ha="center",va="center",
             fontsize=8.5,fontweight="bold",color=INK)
    side=fig.add_axes([.055,.045,.22,.16])
    side.imshow(Image.open(FIG/"cad_gearbox.png").convert("RGB").crop((145,65,730,780)),
                interpolation="antialiased")
    clean(side)
    side.set_title("Original oblique view",fontsize=7.5,pad=2,color=INK)
    c=fig.add_axes([.33,.045,.28,.16])
    d=fig.add_axes([.65,.045,.29,.16])
    gear_pair(c,"Pinion 1","Gear 1",1,"18/90",54)
    gear_pair(d,"Pinion 2","Gear 2",2,"18/108",126)
    # Link the gearbox in the CAD assembly to the enlarged detail panel.
    p=ConnectionPatch(xyA=(.835,.1775),coordsA=b.transAxes,
                      xyB=(.84,.245),coordsB=fig.transFigure,
                      color="black",lw=.9,clip_on=False)
    fig.add_artist(p)
    fig.savefig(FIG/"robot_cad_v27.pdf",dpi=300)
    fig.savefig(FIG/"robot_cad_v27_preview.png",dpi=190)
    plt.close(fig)


def arrow(ax, start, end, text=None, at=None, color=INK, lw=1.25):
    ax.add_patch(FancyArrowPatch(start,end,arrowstyle="-|>",mutation_scale=10,
                                lw=lw,color=color,zorder=10,shrinkA=0,shrinkB=0))
    if text:
        ax.text(*at,text,color=color,ha="center",va="center",fontsize=8.5,zorder=12,
                bbox=dict(fc="white",ec="none",pad=.7))

def fig2():
    fig=plt.figure(figsize=(3.42,3.65),facecolor="white")
    a=fig.add_axes([.035,.47,.93,.45])
    a.set(xlim=(-.70,4.95),ylim=(-.70,2.85),aspect="equal");clean(a)
    panel(a,"(a) Longitudinal force balance")
    angle=np.deg2rad(25)
    t=np.array([np.cos(angle),np.sin(angle)])
    n=np.array([-np.sin(angle),np.cos(angle)])
    O=np.array([.35,.08]); P=lambda s,h: O+s*t+h*n
    a.plot(*np.array([P(-.05,0),P(4.45,0)]).T,lw=1.6,color=INK)
    a.plot([O[0],O[0]+1.05],[O[1],O[1]],ls=":",lw=.75,color=GRAY)
    a.add_patch(Arc(O,1.25,1.25,theta1=0,theta2=25,color=INK,lw=.85))
    a.text(O[0]+.62,O[1]-.22,r"$\alpha=25^\circ$",fontsize=8.5,color=INK)

    # The robot body now spans most of the inclined panel, consistent with
    # the full-width brush assembly. Two visible wheels are shown in side view.
    body=np.array([P(.12,.29),P(4.02,.29),P(4.02,.76),P(.12,.76)])
    a.add_patch(Polygon(body,closed=True,facecolor="#e6edf1",
                        edgecolor=INK,lw=1.05,zorder=4))
    for s in (.58,3.62):
        a.add_patch(Circle(P(s,.17),.18,facecolor="white",
                           edgecolor=INK,lw=1.0,zorder=5))
        a.add_patch(Circle(P(s,.17),.035,facecolor=INK,
                           edgecolor=INK,lw=.5,zorder=6))

    C=P(2.08,.53)
    a.plot(*C,"o",ms=3.2,color=INK,zorder=8)
    a.text(*(C+np.array([.08,.10])),"COM",fontsize=6.5,color=GRAY)
    # Weight is vertical; normal is perpendicular to the panel; traction
    # and resistance are exactly parallel and point in opposite directions.
    arrow(a,C,C+np.array([0,-.88]),r"$mg$",C+np.array([.20,-.78]))
    arrow(a,P(2.08,.29),P(2.08,1.20),r"$N$",P(2.08,1.36))
    arrow(a,P(3.62,0),P(4.42,0),r"$F_x$",P(4.20,.36),BLUE,1.35)
    arrow(a,P(.58,0),P(-.24,0),r"$R_e$",P(-.05,.35),ORANGE,1.35)

    z=fig.add_axes([.035,.045,.93,.38]);z.set(xlim=(0,4.6),ylim=(0,2.35));clean(z)
    panel(z,"(b) Shared-drive torque allocation")
    def block(x,y,w,h,text,fc="#f1f5f7"):
        z.add_patch(Rectangle((x,y),w,h,fc=fc,ec=INK,lw=.9))
        z.text(x+w/2,y+h/2,text,ha="center",va="center",fontsize=7.8,color=INK)
    block(.05,1.42,1.20,.66,"Servo motor\n"+r"$T_m,\omega_m$")
    block(1.67,1.42,1.20,.66,"Stage 1\n"+r"$G_1,\eta_1$")
    block(3.29,1.42,1.20,.66,"Stage 2\n"+r"$G_2,\eta_2$")
    block(1.67,.25,1.20,.68,"Two brushes\n"+r"$T_b$","#f8ede6")
    block(3.29,.25,1.20,.68,"Drive wheels\n"+r"$r,\ F_x$","#e5eef4")
    arrow(z,(1.25,1.75),(1.67,1.75),color=BLUE)
    arrow(z,(2.87,1.75),(3.29,1.75),color=BLUE)
    arrow(z,(2.27,1.42),(2.27,.93),color=ORANGE)
    arrow(z,(3.89,1.42),(3.89,.93),color=BLUE)
    z.text(.07,.82,"Motor torque\nfeeds both\nbranches.",fontsize=7.5,
           ha="left",va="top",color=GRAY)
    z.text(2.27,.06,"Brush take-off",ha="center",fontsize=7,color=ORANGE)
    z.text(3.89,.06,"Traction branch",ha="center",fontsize=7,color=BLUE)
    fig.savefig(FIG/"shared_drive_v27.pdf")
    fig.savefig(FIG/"shared_drive_v27_preview.png",dpi=210)
    plt.close(fig)


if __name__=="__main__":
    fig1()
    fig2()
    print("PASS V27: original schematic, one enlarged CAD drivetrain, rightward gearbox callouts, actual STEP sections, full-span force diagram.",flush=True)
