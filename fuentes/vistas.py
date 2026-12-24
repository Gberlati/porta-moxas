"""Vistas de producto desde las mallas de FreeCAD. Blender 5, en segundo plano."""
import bpy as b, sys, os
from mathutils import Vector
from math import pi
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=1480
scene.render.resolution_y=1120
scene.render.resolution_percentage=100
scene.world=b.data.worlds.new('Estudio')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.68,.71,.8,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def mat(name,col,met=0,r=.4,noise=0):
    m=b.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;t=m.node_tree.links
    p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Metallic'].default_value=met
    p.inputs['Roughness'].default_value=r
    if noise:
        a=n.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=220
        c=n.new('ShaderNodeBump');c.inputs['Strength'].default_value=noise;c.inputs['Distance'].default_value=.17
        t.new(a.outputs['Fac'],c.inputs['Height']);t.new(c.outputs['Normal'],p.inputs['Normal'])
    return m
band_trim=mat('Borde',(.94,.49,.128),.64,.32,.1)
stone=mat('Caliza',(.52,.44,.362),0,.7,.2)
sand=mat('Arena',(.55,.365,.18),0,.88,1.5)
paper=mat('Papel',(.84,.71,.49),0,.58,.15)
herb=mat('Artemisa',(.18,.11,.045),0,.8,.8)
band=mat('Faja',(.48,.045,.022),.15,.35)
def obj():return b.context.object
def item(n,loc,m,angle=0,accent=0):
    path=next(Path('modelos/Imprimir').glob(n+'*.stl')) if n[0]=='0' else Path('/tmp/moxa-fc')/(n+'.stl')
    b.ops.wm.stl_import(filepath=str(path.resolve()))
    o=obj();o.location=loc;o.rotation_euler.x=angle;o.data.materials.append(m)
    if accent:
        o.data.materials.append(gold)
        for f in o.data.polygons:
            if f.center.z>accent+.0001:f.material_index=1
    mod=o.modifiers.new('Brillo de canto','BEVEL');mod.width=.12;mod.segments=3;mod.limit_method='ANGLE';mod.harden_normals=True
    return o
def cylinder(p,r,l,m,turn=True):
    b.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=l,location=p,rotation=(0,pi/2 if turn else 0,0));o=obj();o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
def roll(y,z,r):
    cylinder((0,y,z),r,200,paper)
    for x in [-100,100]:cylinder((x,y,z),r-.48,.2,herb)
    cylinder((69,y,z),r+.035,17,band)
    for x in [62,76]:cylinder((x,y,z),r+.075,.86,band_trim)
def light(p,sz,power,color):
    b.ops.object.light_add(type='AREA',location=p)
    l=obj();l.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler();l.data.size=sz;l.data.energy=power;l.data.color=color
def studio(target,vec,width):
    b.ops.mesh.primitive_plane_add(size=5000,location=(0,0,-.05));obj().data.materials.append(stone)
    light((-210,-220,360),240,3200000,(1,.89,.73))
    light((120,260,320),175,2300000,(1,.93,.8))
    light((300,-60,160),300,1100000,(.72,.88,1))
    b.ops.object.camera_add(location=Vector(target)+Vector(vec)*6)
    cam=obj();cam.rotation_euler=(-Vector(vec)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=width;cam.data.clip_end=5000;scene.camera=cam
scene.cycles.samples=7
scene.render.resolution_x=1050
scene.render.resolution_y=822
scene.view_settings.exposure=-.35
mats={
 'Marron':mat('Marrón',(.132,.047,.021),.06,.42,.1),
 'Beige':mat('Beige',(.76,.557,.316),.04,.42,.1),
 'Negro':mat('Negro',(.012,.013,.017),.11,.37,.1),
 'Plateado':mat('Plateado',(.55,.59,.65),.60,.31,.13),
 'Celeste':mat('Celeste',(.175,.53,.81),.06,.41,.1),
 'Amarillo':mat('Amarillo',(.96,.595,.014),.04,.40,.1)
}
combos=[('Marron','Amarillo'),('Negro','Plateado'),('Celeste','Negro'),('Negro','Amarillo')]
def cofre(a,c,s,covered):
    global gold
    gold=c
    item('01',(0,0,0),a)
    item('02',(0,-1.8-s,2.6),a)
    item('03',(0,-77-s,21.3),a,pi/2,17)
    item('05',(0,0,41),a)
    if s:
        for j,r in enumerate([15,9,12.5,15]):roll(-55.575-s+36.45*j,5+r,r)
    for x,n,m,accent in [(-55.3,'08',c,a),(55.3,'09',a,c)]:
        gold=accent
        item('07',(x,0,43.8),m)
        item(n,(x,-1.65,90),m,0,3.6)
    gold=c
    if covered:
        for y in (-35,35):item('06',(0,y,98.8),c)
        item('04',(0,0,121.8),a,0,4)
celadon=mat('Refractario',(.14,.32,.265),0,.35,.12)
for arg in sys.argv[sys.argv.index('--')+1:]:
    b.ops.object.select_all(action='SELECT');b.ops.object.delete()
    style=int(arg[0])-1 if arg[0].isdigit() else 0
    a,c=[mats[k] for k in combos[style]]
    gold=c
    kind='Cofre' if arg[0].isdigit() else arg
    scene.render.resolution_x,scene.render.resolution_y=(1080,864) if arg[0].isdigit() else (1420,1100)
    if kind=='Cofre':
        cofre(a,c,0,True)
        studio((0,-4,65),(86,-180,181),363)
    elif kind=='Abierto':
        cofre(a,c,76,True)
        studio((0,-41,57),(75,-180,166),408)
    elif kind=='Taller':
        scene.render.resolution_x,scene.render.resolution_y=1810,1270
        cofre(a,c,80,False)
        item('04',(241,34,0),a,0,4)
        for y in (-86,-158):item('06',(241,y,0),c)
        studio((117,-50,52),(48,-170,335),597)
    elif kind=='Interior':
        cofre(a,c,30,False)
        studio((0,-12,68),(57,-155,335),332)
    elif kind=='Guardado':
        cofre(a,c,0,False)
        for y in (-35,35):item('06',(0,y,98.8),c)
        studio((0,-4,65),(67,-188,305),340)
    elif kind=='Molde':
        for y in (-35,35):item('06',(0,y,0),c)
        studio((0,3,8),(100,-164,235),325)
    elif kind=='Frascos':
        for x,n,m,accent in [(-57,'08',c,a),(57,'09',a,c)]:
            gold=accent
            item('07',(x,0,0),m)
            item(n,(x,-63 if x<0 else -27,46.2),m,0,3.6)
        studio((0,-25,26),(69,-165,225),330)
    elif kind=='Detalle':
        item('04',(0,0,0),a,0,4)
        studio((0,0,3),(0,-1,200),244)
    elif kind=='Ceramica':
        scene.render.resolution_y=864
        item('Nube',(0,0,0),celadon)
        item('Luna',(184,0,0),celadon)
        cylinder((184,0,39),27.99,60,sand,False)
        roll(24,40,15)
        studio((55,0,29),(61,-191,166),403)
    scene.render.filepath=str(Path('vistas',arg+'.png').resolve())
    b.ops.render.render(write_still=True)
