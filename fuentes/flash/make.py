from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from uuid import uuid4
import json,sys,io
import trimesh
import numpy as np
from PIL import Image,ImageDraw
t=Path(__file__).parent.resolve()
root=Path.cwd()
plates=[
 ('01_Loto',[(3,1,128,128)]),
 ('02_Brote',[(7,1,73,111),(9,1,181,111)]),
 ('03_Dunas',[(7,2,73,111),(8,2,181,111)]),
 ('04_Moldes',[(6,2,128,88),(6,2,128,168)]),
 ('05_Cajon',[(2,1,128,128)]),
 ('06_Caja',[(1,1,128,128)]),
 ('07_Taller',[(5,1,128,128)]),
 ('08_Dragon',[(4,1,128,109)])]
names=['','Caja','Cajon','Loto','Dragon','Taller','Molde','Bote','Dunas','Brote']
base=ZipFile(t/'start.3mf')
def config():
 d=json.load(open(t/'start.json'))
 skip='bed_exclude_area default_filament_profile first_layer_print_sequence grab_length other_layers_print_sequence wipe_tower_x wipe_tower_y'.split()
 for k,v in d.items():
  if isinstance(v,list) and len(v)==1 and k not in skip:d[k]=v*2
 d.update(filament_colour=['#753D23','#FFCF18'],filament_map=['1','2'],physical_extruder_map=['0','1'],filament_self_index=['1','2'],filament_map_mode='Manual',flush_volumes_matrix=['0','280','280','0']*4,filament_ids=['GFL99']*2,inherits_group=['']*4,different_settings_to_system=['']*4,wipe_tower_x=['34'],wipe_tower_y=['214'],default_print_profile='0.20mm Standard @FF C5',default_filament_profile=['Generic PLA @FF C5'])
 d.update(filament_colour_type=["1"]*2,filament_multi_colour=d["filament_colour"],filament_retract_lift_above=["nil"]*2,filament_retract_lift_below=["nil"]*2,filament_retract_lift_enforce=["nil"]*2,pellet_flow_coefficient=["0.4157"]*2,flush_volumes_vector=["140"]*4)
 return d
header=base.read('3D/3dmodel.model').decode().split(' <resources>')[0]
def meta(k,v):return f'<metadata key="{k}" value="{v}"/>\n'
def modelxml(i,m):
 v=''.join('<vertex x="%.9g" y="%.9g" z="%.9g"/>\n'%tuple(p) for p in m.vertices)
 f=''.join('<triangle v1="%d" v2="%d" v3="%d"/>\n'%tuple(q) for q in m.faces)
 return f'<object id="{i}" p:UUID="{uuid4()}" type="model"><mesh><vertices>\n{v}</vertices><triangles>\n{f}</triangles></mesh></object>\n'
def draw_mesh(canvas,m,x,y,color):
 # Proyección cenital a escala para vista de placa.
 draw=ImageDraw.Draw(canvas)
 pts=(m.vertices[:,:2]+[x,y])*[2,-2]+[0,512]
 for f in m.faces[m.face_normals[:,2]>.0001]:
  draw.polygon([tuple(j) for j in pts[f]],fill=color)
def create(n):
 name,items=plates[n-1]
 cfg=config()
 cfg['enable_prime_tower']='1' if any(i in (3,4,8,9) for i,c,x,y in items) else '0'
 top=header+' <resources>\n'
 build=f'<build p:UUID="{uuid4()}">\n'
 desc='<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
 plate='<plate>\n'+meta('plater_id',1)+meta('plater_name','')+meta('locked','false')+meta('filament_map_mode','Manual')+meta('filament_maps','1 2')+meta('gcode_file','')+meta('thumbnail_file','Metadata/plate_1.png')
 rel='<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
 im=Image.new('RGBA',(512,512),'#E9E1D3')
 with ZipFile(root/'FlashStudio'/(name+'.3mf'),'w',ZIP_DEFLATED,compresslevel=5) as z:
  for f in ['[Content_Types].xml','_rels/.rels','Metadata/slice_info.config']:z.writestr(f,base.read(f))
  for j,(i,c,x,y) in enumerate(items):
   oid=30+j
   stl=next((root/'modelos/Imprimir').glob(f'{i:02}*.stl'))
   chunks=[t/f'{i}_{k}.stl' for k in [0,1]] if i in (3,4,8,9) else [stl]
   path=f'3D/Objects/{names[i]}_{j+1}.model'
   rel+=f'<Relationship Target="/{path}" Id="rel-{j+1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
   top+=f'<object id="{oid}" p:UUID="{uuid4()}" type="model"><components>\n'
   meshxml=header+' <resources>\n'
   desc+=f'<object id="{oid}">\n'+meta('name',names[i])+meta('extruder',c)
   volume=0
   for k,fn in enumerate(chunks):
    mid=j*3+k+1
    m=trimesh.load(fn)
    assert m.is_volume
    volume+=m.volume
    color=c if k==0 else 3-c
    draw_mesh(im,m,x,y,cfg['filament_colour'][color-1])
    dx,dy,dz=m.bounds.mean(axis=0)
    m.apply_translation([-dx,-dy,-dz])
    meshxml+=modelxml(mid,m)
    top+=f'<component p:path="/{path}" objectid="{mid}" p:UUID="{uuid4()}" transform="1 0 0 0 1 0 0 0 1 {dx} {dy} {dz}"/>\n'
    desc+=f'<part id="{mid}" subtype="normal_part">\n'+meta('name',names[i]+(' base' if k==0 else ' relieve'))+meta('extruder',color)+meta('matrix',f'1 0 0 {dx} 0 1 0 {dy} 0 0 1 {dz} 0 0 0 1')+'<mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n</part>\n'
   assert abs(volume/trimesh.load(stl).volume-1)<.002
   z.writestr(path,meshxml+'</resources><build/></model>')
   desc+='</object>\n'
   top+='</components></object>\n'
   build+=f'<item objectid="{oid}" p:UUID="{uuid4()}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0" printable="1"/>\n'
   plate+='<model_instance>\n'+meta('object_id',oid)+meta('instance_id',0)+meta('identify_id',oid+99)+'</model_instance>\n'
  z.writestr('3D/3dmodel.model',top+'</resources>\n'+build+'</build></model>')
  z.writestr('3D/_rels/3dmodel.model.rels',rel+'</Relationships>')
  z.writestr('Metadata/model_settings.config',desc+plate+'</plate>\n<assemble/>\n</config>')
  z.writestr('Metadata/project_settings.config',json.dumps(cfg,indent=2))
  for file,sz in [('plate_1',512),('plate_1_small',128)]:
   buf=io.BytesIO();im.resize((sz,sz),Image.Resampling.LANCZOS).save(buf,format='PNG');z.writestr('Metadata/'+file+'.png',buf.getvalue())
 print(name)
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):create(i)
