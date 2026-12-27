import FreeCAD as A, Part, MeshPart, json, math
from pathlib import Path
V=A.Vector
P=Path('parts')
P.mkdir(exist_ok=True)
def box(x,y,z,a,b,c):
    return Part.makeBox(a,b,c,V(x,y,z))
def square(size,z,h):
    return box(-size/2,-size/2,z,size,size,h)
def rounded(size,z,h,r):
    s=square(size,z,h)
    return s.makeFillet(r,[e for e in s.Edges if e.BoundBox.ZLength>h-.001])
def cyl(r,z,h,x=0,y=0):
    return Part.makeCylinder(r,h,V(x,y,z))
def fuse(s,items):
    return s.fuse(items).removeSplitter()
def cut(s,items):
    return s.cut(items).removeSplitter()
def export(name,s):
    assert len(s.Solids)==1 and s.isValid(),name
    path=P/name
    s.exportStep(str(path.with_suffix('.step')))
    t=Part.read(str(path.with_suffix('.step')))
    assert t.isValid() and len(t.Solids)==1
    mesh=MeshPart.meshFromShape(Shape=s,LinearDeflection=.045,AngularDeflection=.15,Relative=False)
    assert mesh.isSolid(),name
    mesh.write(str(path.with_suffix('.stl')))
    print(name,round(s.Volume,1),s.BoundBox,flush=True)
def pose(s,n,r,u,dist):
    t=s.copy()
    t.Placement=A.Placement(V(*n)*dist,A.Rotation(V(*r),V(*u),V(*n),'ZXY')).multiply(s.Placement)
    return t
def check(a,b,label):
    v=a.common(b).Volume
    assert v<.001,(label,v)
axes=[((0,1,0),(1,0,0),(0,0,-1)),((1,0,0),(0,0,-1),(0,1,0)),((0,0,1),(1,0,0),(0,1,0)),((0,-1,0),(1,0,0),(0,0,1)),((-1,0,0),(0,0,1),(0,1,0)),((0,0,-1),(-1,0,0),(0,1,0))]
# The front and back halves join on the middle plane, with a common tray.
frame=square(99.2,-49.6,99.2)
frame=frame.makeFillet(7.8,frame.Edges)
cuts=[]
for n,r,u in axes:
    cuts.extend([pose(square(62,-.5,52),n,r,u,0),pose(rounded(72,0,14,2.4),n,r,u,36.8),pose(rounded(84,0,9,5.4),n,r,u,42.5)])
frame=cut(frame,cuts)
# A diagonal bore enters the void between three rounded panel corners.
feed=Part.makeCylinder(1.95,45,V(-51,-51,-51),V(1,1,1))
frame=frame.cut(feed).removeSplitter()
# Four adhesive seats on the rear half. Taper-free vertical pillars print against the corner posts.
supports=[box(x-3,y-3,-10,6,6,8) for x in (-29,29) for y in (-29,29)]
frame=fuse(frame,supports)
front=frame.common(square(103,0,51)).removeSplitter()
rear=frame.common(square(103,-51,51)).removeSplitter()
# A vented carrier plate, with two elongated cable passages.
tray=rounded(60,-2,2,2)
tray=cut(tray,[box(-21,-25,-3,42,4,4),box(-21,21,-3,42,4,4),
               box(-27,-14,-3,3,28,4),box(24,-14,-3,3,28,4)])
