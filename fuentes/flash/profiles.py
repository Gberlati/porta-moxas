from pathlib import Path
import json
p=Path.home()/'.config/Orca-Flashforge/system'
out=Path(__file__).parent
def load(kind,n):
    d=next(q for q in [p/'OrcaFilamentLibrary'/kind/'base'/(n+'.json'),p/'Flashforge'/kind/(n+'.json'),p/'OrcaFilamentLibrary'/kind/(n+'.json')] if q.exists())
    v=json.loads(d.read_text())
    parent=v.pop('inherits',None)
    r=load(kind,parent) if parent else {}
    r.update(v)
    r['type']=kind;r['name']=n
    return r
def save(n,d): (out/(n+'.json')).write_text(json.dumps(d,indent=2))
machine=load('machine','Flashforge Creator 5 0.4 nozzle')
process=load('process','0.20mm Standard @FF C5')
pla=load('filament','Generic PLA @FF C5')
process.update(layer_height='0.2',initial_layer_print_height='0.2',wall_loops='3',top_shell_layers='5',bottom_shell_layers='5',sparse_infill_density='15%',sparse_infill_pattern='gyroid',brim_type='no_brim',enable_support='0',wall_generator='arachne',initial_layer_speed='25',initial_layer_infill_speed='40',outer_wall_speed='65',top_surface_speed='40',small_perimeter_speed='28',skirt_loops='0')
assert pla['filament_diameter']==['1.75']
machine.update(nozzle_volume_type=['Standard']*4)
process.update(curr_bed_type='Textured PEI Plate',print_extruder_id=['1','2','3','4'], print_extruder_variant=['Direct Drive Standard']*4,enable_arc_fitting='0',wall_filament='1',solid_infill_filament='1',sparse_infill_filament='1',filename_format='{input_filename_base}.gcode',inner_wall_speed='110',sparse_infill_speed='140',seam_position='back')
save('c5',machine);save('proceso',process)
for i,color in enumerate(['#753D23','#FFCF18']):save('pla'+str(i+1),dict(pla,filament_colour=[color]))
save('profile',dict(backend='orcaslicer',native_config=str(out/'c5.json'),native_settings=[str(out/'c5.json'),str(out/'proceso.json')],native_filaments=[str(out/'pla1.json'),str(out/'pla2.json')],machine=dict(name=machine['name'],bed_size_mm=[256,256],z_height_mm=256),filament=dict(type='PLA',nozzle_temp_c=int(pla['nozzle_temperature'][0]),bed_temp_c=int(pla['textured_plate_temp'][0]))))
