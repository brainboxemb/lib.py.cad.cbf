"""Try steps in MitCAD.

---
id: PROBE-MIRROR-90
question: Does it work?
program: mitcad
version: 0.98.0
conclusion: >-
  Temporary.
---
"""
out=[]
def print(*a): out.append(" ".join(map(str,a)))
import math,sys
from cbf import *
from cbf.backends import MitCad as SolidCraft
V=math.pi
def go(t,m,h=None,show=0):
    try:
        with SolidCraft() as c:
            cs=c.translate(m.node)
            if show:
                for x in cs: print("    ",x.name,str({})[:150])
            c.send(cs); print(t,[round(x.volume,3) for x in c.measure()],h and round(h,3))
    except CbfError as e: print(t,type(e).__name__,str(e)[:300])
p=Box(100,40,10)
hole=Hole(this.top,d=5,at=(-40,0),head=Countersink(10))
rim=Chamfer(1,Edges.between(this.bottom,hole.side))
f=p+hole+rim
H=V*6.25*10+V*((125-2.5**3)/3-6.25*2.5); RIM=V*((3.5**3-2.5**3)/3-6.25)

from cbf.backends import Command
size=Parameter(6); far=Parameter(-30); deep=Parameter(30)
def params(t,m,*changes):
    try:
        with SolidCraft() as c:
            c.send(c.translate(m.node)); f=[[round(x.volume,2) for x in c.measure()]]
            for n,v in changes:
                try:
                    c.design.run(Command("set_parameter",{"name":n,"value":v})); f.append([round(x.volume,2) for x in c.measure()])
                except Exception as e: f.append(str(e)[:250])
            print(t,f)
    except CbfError as e: print(t,type(e).__name__,str(e)[:300])
def work():
    go("one",f,40000-H-RIM)
    go("row",f.pattern([hole,rim],Linear(5,x=20)),40000-5*(H+RIM))
    go("both",f.mirror([hole,rim],Plane.YZ),40000-2*(H+RIM))
    go("after",(p+hole).pattern(hole,Linear(5,x=20)).chamfer(1,Edges.between(p.bottom,hole.side)),40000-5*(H+RIM))
    go("aftermirror",(p+hole).mirror(hole,Plane.YZ).chamfer(1,Edges.between(p.bottom,hole.side)),40000-2*(H+RIM))
    d=p.hole(this.top,d=5,at=(-40,0)); go("drilled",d.pattern(d,Linear(5,x=20)),40000-5*V*62.5)
    go("rim top",(p+hole)+Chamfer(.5,Edges.between(this.top,hole.side)))
    go("whole mirror",((p.copy().at(x=60)+hole).mirror(Plane.YZ)).chamfer(1,Edges.between(this.bottom,hole.side)),40000-H-RIM)
    go("moved",((p+hole).at(x=60).rotate(z=90)).chamfer(1,Edges.between(this.bottom,hole.side)),40000-H-RIM)
    ear=Box(10,40,30).at(x=-40,z=15); boss=Box(5,16,16).at(x=-47.5,z=15); bore=Box(30,8,8).at(x=-45,z=15)
    b=Box(100,40,10).at(z=-5)+ear; b=b+boss; b=b-bore
    go("clevis",b.mirror([ear,boss,bore],Plane.YZ),40000+2*(12000+1280-15*64))
    for bad in (lambda:p-hole,lambda:hole+rim,lambda:p+hole+hole,lambda:f.pattern(rim,Linear(2,x=3)),lambda:p+rim,lambda:p.mirror([hole],Plane.YZ),lambda:f.mirror([],Plane.YZ), lambda:f.mirror(hole,3)):
        try: bad(); print("no error")
        except CbfError as e: print("-",e)
    c=Cylinder(d=6,h=20).at(x=-20)
    go("short",p-c-c.mirror(Plane.YZ),40000-2*V*90)
    with Sketch(p.top) as s: Outline(-28,-15).right(14).up(5).left(8).up(9).left(6).close()
    o=s.extrude(through_all=True); go("L",p-o-o.mirror(Plane.YZ),40000-2*1240)

    go("lone L",p-o.mirror(Plane.YZ),40000-1240)
    go("miss",p-Box(5,5,5).at(x=300)-Cylinder(d=6,h=20),40000-V*90)
    bar=Box(100,20,10)
    params("out",bar-Cylinder(d=6,h=20).at(x=far)-Cylinder(d=6,h=20),("far","-200"),("far","-30"))
    params("pieces",bar-Box(5,50,deep).at(x=-30,z=15)-Box(5,50,50).at(x=0)-Cylinder(d=6,h=20).at(x=30),("deep","30"),("deep","50"),("deep","20"),("deep","50"))
    params("pieces2",bar-Box(5,50,Parameter(50) if 0 else deep).at(x=-30,z=0)-Box(5,50,50).at(x=0)-Cylinder(d=6,h=20).at(x=30),("deep","5"),("deep","30"))
EXPECTED={"all":""}
def observe():
    work()
    return {"all":" | ".join(out).replace("\n"," ")}
