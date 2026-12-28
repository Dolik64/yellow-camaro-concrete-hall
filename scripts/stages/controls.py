# Expose the paired shaders and dampness on the scene. Simple single property links only.
import bpy as b, os
s=b.context.scene
assert os.path.basename(b.data.filepath)=='Camaro_v3.blend'
controls={
 'Dust':('01 | Road dust',1.18,2.,'Intensity of road dust, splash and accumulated dirt'),
 'Wear':('02 | Abrasion',1.,1.,'Exposed metal, primer and worn paint'),
 'Clearcoat':('03 | Aged clearcoat',.32,1.,'Clearcoat weight on intact paint'),
 'Wetness':('Wet tarmac',1.,1.,'Water film on the asphalt')}
for key,(label,default,hi,desc) in controls.items():
 s[key]=default
 s.id_properties_ui(key).update(min=0.,max=hi,default=default,description=desc)
 for name in (['Tarmac'] if key=='Wetness' else ['Bee_Yellow','Bee_Yellow.001']):
  nt=b.data.materials[name].node_tree
  n=next(n for n in nt.nodes if n.label==label)
  if key=='Wetness':
   links=list(n.outputs[0].links)
   f=nt.nodes.new('ShaderNodeMath');f.operation='MULTIPLY';f.location=(n.location.x+220,n.location.y-90)
   f.label='Water coverage';f.inputs[1].default_value=1
   for l in links:nt.links.new(f.outputs[0],l.to_socket)
   nt.links.new(n.outputs[0],f.inputs[0]);socket=f.inputs[1]
  else:socket=n.outputs[0]
  dr=socket.driver_add('default_value').driver;dr.type='AVERAGE'
  var=dr.variables.new();var.type='SINGLE_PROP';var.name='setting'
  t=var.targets[0];t.id_type='SCENE';t.id=s;t.data_path='["'+key+'"]'
b.context.view_layer.update()
for a in b.context.screen.areas:
 if a.type=='PROPERTIES':a.spaces.active.context='SCENE'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Camaro_v3.blend'),compress=True)
