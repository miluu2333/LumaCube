from shell import *
# Front surface of PCB is z=0, shell lip at 11.2.
pitch=26.8
tile_width=25.2
locations=[((i%3-1)*pitch,(1-i//3)*pitch) for i in range(9)]
def moved(s,x,y,z=0):
    t=s.copy()
    t.translate(V(x,y,z))
    return t
def crown(s,z,r):
    return s.makeFillet(r,[e for e in s.Edges if e.BoundBox.ZMin>z-.001])
# Two-stage wall keeps the original PCB ledge and opens towards the lens.
lower=rounded(71.4,0,4.4,2.3).cut(square(68.8,-.1,4.7))
upper=rounded(83.2,4.4,5.2,5.2).cut(rounded(68.8,4.3,5.5,2.7))
grid=lower.fuse(upper)
for t in (-pitch/2,pitch/2):
    grid=grid.fuse(box(t-.6,-34.6,0,1.2,69.2,9.6))
    grid=grid.fuse(box(-34.6,t-.6,0,69.2,1.2,9.6))
grid=grid.removeSplitter()
for x in (-10.16,10.16):
    grid=grid.cut(box(x-4.5,-3.7,-.1,9,7.4,4.15))
    grid=grid.cut(box(x-2.7,-9.1,-.1,5.4,3,2.2))
grid=grid.cut(box(-10,-36,-.1,20,7.5,2.3)).removeSplitter()
# The shallow ledge closes the four-way gaps and supports the lens edges.
ledge=rounded(83.2,8.4,1.2,5.2)
openings=[moved(rounded(21.8,8.3,1.5,3.4),x,y) for x,y in locations if x or y]
openings.append(square(25.6,8.3,1.5))
grid=grid.fuse(cut(ledge,openings)).removeSplitter()
# All eight translucent panels have a smooth rounded top.
tile=crown(rounded(tile_width,9.6,2.2,4.3),11.8,.85)
# Hidden anti-rotation ribs flank a collar on the underside of each key.
def key(sign):
    x=sign*6.55
    s=box(x-6.05,-12.6,9.5,12.1,25.2,1.5)
    s=s.makeFillet(4.25,[e for e in s.Edges if e.BoundBox.ZLength>1.4 and abs(e.CenterOfMass.x)>10])
    s=s.makeFillet(1.1,[e for e in s.Edges if e.BoundBox.ZLength>1.4 and abs(e.CenterOfMass.x)<1])
    s=crown(s,11,.5)
    post=cyl(2.34,6.4,3.1,sign*10.16).cut(cyl(1.92,6.3,3.3,sign*10.16))
    ribs=[box(sign*7-1.2,y-0.65,6.4,2.4,1.3,3.1) for y in (-7.6,7.6)]
    s=fuse(s,[post,*ribs])
    # Engraved arc and triangular point, fill in a contrasting colour after printing.
    a=cyl(3.15,10.6,.6).cut(cyl(2.31,10.5,.8)).cut(box(0,0,10.4,4,4,1))
    pts=[V(0,4,10.6),V(2.1,2.73,10.6),V(0,1.46,10.6),V(0,4,10.6)]
    a=a.fuse(Part.Face(Part.makePolygon(pts)).extrude(V(0,0,.6)))
    if sign==1:a=a.mirror(V(),V(1,0,0))
    return s.cut(moved(a,x,0)).removeSplitter()
left=key(-1)
right=key(1)
# A thin milky guide under the split keys also diffuses the central emitter.
guide=rounded(25.1,6.8,1.4,1.25)
for sign in (-1,1):
    guide=guide.cut(cyl(2.72,6.7,1.6,sign*10.16))
    for y in (-7.6,7.6):
        guide=guide.cut(box(sign*7-1.55,y-1,6.7,3.1,2,1.6))
grid=fuse(grid,[box(-4,y,5.6,8,1.45,1.2) for y in (-12.9,11.45)])
board=square(68.58,-1.6,1.6)
geo=json.loads((Path('geo.json') if Path('geo.json').exists() else Path('../geo.json')).read_text(encoding='utf8'))
pcb={p['ref']:p['pads'] for p in geo['footprints']}
def pos(p):
    return tuple((a-1350)*.0254 for a in p['boardAt'])
for ref in ('J1','SW1','SW2'):
    for pad in pcb[ref]:
        x,y=pos(pad)
        board=board.cut(cyl(.508 if ref=='J1' else .55,-1.7,1.8,x,y))
for name,s in [('Front',front),('Rear',rear),('Tray',tray),('Baffle',grid),('Lens',tile),('Guide',guide),('CW',left),('CCW',right)]:
    export(name,s)
