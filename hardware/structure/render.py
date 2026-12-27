import bpy,math,sys
from mathutils import Matrix, Vector
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=1180
scene.render.resolution_y=980
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
bg=scene.world.node_tree.nodes['Background']
def material(name,color,glow=0,rough=.34):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Emission Color'].default_value=(*color,1)
    shader.inputs['Emission Strength'].default_value=glow
    shader.inputs['Roughness'].default_value=rough
    return m
def import_file(name):
    bpy.ops.wm.stl_import(filepath=str(Path('parts',name+'.stl').resolve()))
    obj=bpy.context.object
    for p in obj.data.polygons: p.use_smooth=max(abs(t) for t in p.normal)<.9995
    mod=obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    mod.keep_sharp=True
    obj.data.materials.append(ink)
    return obj
def instance(obj,mat,transform):
    t=obj.copy()
    t.material_slots[0].link='OBJECT'
    t.material_slots[0].material=mat
    t.matrix_world=transform
    scene.collection.objects.link(t)
    return t
ink=material('Graphite',(.016,.019,.023),0,.48)
cream=material('Chalk',(.79,.77,.70),0,.46)
charcoal=material('Charcoal',(.028,.033,.043),0,.43)
pale=material('Parchment',(.72,.71,.65),0,.53)
dark=material('Studio grey',(.025,.029,.037),0,.61)
aqua=[(.72,.91,1),(.99,.028,.011),(.002,.62,.29),(.99,.19,.009),(.86,.63,.02),(.016,.20,.89)]
sorbet=[(1,.92,.72),(.98,.15,.115),(.045,.79,.57),(1,.38,.058),(.99,.78,.08),(.08,.44,.92)]
lamps=[[material(str(i)+str(j),c,g,.28) for j,c in enumerate(colors)] for i,(colors,g) in enumerate([(aqua,1.0),(sorbet,.46)])]
parts={name:import_file(name) for name in ['Front','Rear','Baffle','Lens','CW','CCW']}
basis=[((0,1,0),(1,0,0),(0,0,-1)),((1,0,0),(0,0,-1),(0,1,0)),((0,0,1),(1,0,0),(0,1,0)),((0,-1,0),(1,0,0),(0,0,1)),((-1,0,0),(0,0,1),(0,1,0)),((0,0,-1),(-1,0,0),(0,1,0))]
panels=[]
housing=[parts['Front'],parts['Rear']]
for k,(n,r,u) in enumerate(basis):
    rot=Matrix((r,u,n)).transposed().to_4x4()
    rot.translation=Vector(n)*38.4
    housing.append(instance(parts['Baffle'],ink,rot))
    for i in range(9):
        x,y=(i%3-1)*26.8,(1-i//3)*26.8
        if i!=4:panels.append((k,i,instance(parts['Lens'],lamps[0][k],rot@Matrix.Translation((x,y,0)))))
    for key in ['CW','CCW']:
        t=instance(parts[key],lamps[0][k],rot)
        panels.append((k,4,t))
        # The paint goes into the recessed curved arrow, including its point.
        t.data.materials.append(ink) if len(t.data.materials)==1 else None
        for poly in t.data.polygons:
            if abs(poly.center.z-10.6)<.002 and abs(poly.normal.z)>.99: poly.material_index=1
for name in ['Baffle','Lens','CW','CCW']:bpy.data.objects.remove(parts[name],do_unlink=True)
bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,-50.22,0),rotation=(math.pi/2,0,0))
floor=bpy.context.object
floor.data.materials.append(dark)
bpy.ops.object.camera_add(location=(195,163,305))
cam=bpy.context.object
view=cam.location.normalized()
right=Vector((0,1,0)).cross(view).normalized()
cam.rotation_euler=Matrix((right,view.cross(right),view)).transposed().to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=212
scene.camera=cam
lights=[]
for pos,power,size in [((-170,230,130),950000,175),((180,80,215),370000,156),((85,130,-180),1500000,140),((-70,45,280),210000,65)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    obj=bpy.context.object
    obj.data.shape='DISK'
    obj.data.size=size
    obj.rotation_euler=(-obj.location).to_track_quat('-Z','Y').to_euler()
    lights.append((obj,power))
state=list(range(6))
# Generate a legal scramble for the lit demo.
import json
cycles=json.loads((Path('turns.js') if Path('turns.js').exists() else Path('../../turns.js')).read_text().split('=')[1].split(';')[0])
tiles=[i//9 for i in range(54)]
for f in [1,0,2,1,4,4,5]:
    for a,b,c,d in cycles[f]: tiles[a],tiles[b],tiles[c],tiles[d]=tiles[d],tiles[a],tiles[b],tiles[c]
for j,name in enumerate(['Ink','Milk']):
    bg.inputs[0].default_value=(.67,.7,.76,1)
    bg.inputs[1].default_value=.19 if j==0 else .52
    for obj,power in lights: obj.data.energy=power*(.53 if j==0 else .95)
    for obj in housing: obj.material_slots[0].material=[charcoal,cream][j]
    for k,i,obj in panels:
        c=tiles[k*9+i] if j==0 else k
        obj.material_slots[0].material=lamps[j][c]
    floor.material_slots[0].material=[dark,pale][j]
    scene.render.filepath=str(Path(name+'.png').resolve())
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(name+'.blend').resolve()))
    bpy.ops.render.render(write_still=True)
