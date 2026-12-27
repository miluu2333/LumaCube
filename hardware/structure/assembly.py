from face import *
doc=A.newDocument('LumaR5')
objects=[]
def add(name,solid):
    obj=doc.addObject('Part::Feature',name)
    obj.Shape=solid
    objects.append(obj)
    return obj
add('Front',front)
add('Rear',rear)
add('Tray',tray)
check(tray,frame,'tray')
# Modules are fitted directly onto the tray using 1 mm insulating tape.
nano=box(-22.5,2,1,45,18,12)
wifi=box(-20,-19,1,24,19,8)
cap470=cyl(5,1,16,12,-11)
junction=box(19,-18,1,8,15,7)
for name,s in [('Nano',nano),('ESP32C3',wifi),('Capacitor',cap470),('WireJunction',junction)]:
    check(s,frame,name)
    add(name,s)
faceParts=[('Board',board),('Baffle',grid),('Guide',guide)]
lenses=[moved(tile,x,y) for x,y in locations if x or y]
for lens in lenses:
    faceParts.append(('Lens',lens))
    check(lens,grid,'lens')
check(grid,guide,'central diffuser')
for ref,pads in pcb.items():
    if ref.startswith('LED'):
        x,y=[sum(a)/len(a) for a in zip(*(pos(p) for p in pads))]
        faceParts.append((ref,box(x-2.7,y-2.5,0,5.4,5,1.6)))
    elif ref.startswith(('D','C')):
        x,y=[sum(a)/len(a) for a in zip(*(pos(p) for p in pads))]
        w,h,z=(3.8,1.9,1.4) if ref.startswith('D') else (1.8,1,1)
        faceParts.append((ref,box(x-w/2,y-h/2,0,w,h,z)))
for i,x in enumerate((-10.16,10.16)):
    key=box(x-3,-3,0,6,6,3.45).fuse(cyl(1.75,3.45,6.05,x))
    faceParts.append(('Key'+str(i),key))
    cap=(left,right)[i]
    faceParts.append(('Cap'+str(i),cap))
    for k in [grid,guide]:
        check(key,k,'switch')
    for h in (0,.2,.4):
        travel=moved(cap,0,0,-h)
        for k in [grid,guide,*lenses]:
            check(travel,k,'stroke')
        check(travel,moved(key,0,0,-h),'socket')
    for p in pcb['SW'+str(i+1)]:
        a,b=pos(p)
        faceParts.append(('Pin',cyl(.34,-3.7,3.7,a,b)))
leads=box(-8.9,-30.75,-5,17.8,2.54,3.4)
faceParts.append(('Wires',leads))
for ref,s in faceParts[11:]:
    check(grid,s,ref)
    check(guide,s,ref)
groups=[]
for k,(n,r,u) in enumerate(axes):
    group=[]
    for name,s in faceParts:
        solid=pose(s,n,r,u,38.4)
        group.append(solid)
        add('URFDLB'[k]+'_'+name,solid)
    check(Part.makeCompound(group),frame,'face '+str(k))
    check(Part.makeCompound(group),tray,'tray '+str(k))
    group=Part.makeCompound(group)
    check(feed,group,'diagonal cable')
    for other in groups:check(other,group,'adjacent panels')
    groups.append(group)
check(feed,tray,'feed')
doc.recompute()
doc.saveAs(str(Path('Luma_R5.FCStd').resolve()))
Part.export(objects,str(Path('Luma_R5.step').resolve()))
shape=Part.read(str(Path('Luma_R5.step').resolve()))
assert shape.isValid()
print('STEP',len(shape.Solids),shape.BoundBox)
A.closeDocument(doc.Name)
doc=A.openDocument(str(Path('Luma_R5.FCStd').resolve()))
assert len(doc.Objects)==len(objects)
for f in 'URFDLB':
    lenses=[o.Shape.Solids[0].CenterOfMass for o in doc.Objects if o.Name.startswith(f+'_Lens')]
    assert len(lenses)==8
    assert min((a-b).Length for i,a in enumerate(lenses) for b in lenses[i+1:])>26.7
    print(f, '8 unique lens centers confirmed')
print('FCStd reopened',len(doc.Objects))
