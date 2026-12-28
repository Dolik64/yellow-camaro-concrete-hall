import os,bpy as b,math
from mathutils import Vector
D=b.data;s=b.context.scene
root=os.getcwd()
if b.context.mode!="OBJECT":b.ops.object.mode_set(mode="OBJECT")
b.context.view_layer.active_layer_collection=b.context.view_layer.layer_collection
for i in D.images:
 if not i.packed_file and i.source=='FILE':
  key=i.name.split('.')[0].lower()
  for f in os.listdir('source/textures'):
   if f.split('.')[0].lower()==key:
    i.filepath=os.path.join(root,'source/textures',f);i.reload();break
for o in s.objects:
 if o.type=='LIGHT':o.hide_render=True
s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.max_bounces=6;s.cycles.use_denoising=True
s.render.resolution_x=760;s.render.resolution_y=428;s.render.resolution_percentage=100;s.render.film_transparent=False;s.use_nodes=False
s.render.use_compositing=False;s.render.use_sequencer=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0
s.world=D.worlds.new('Overcast');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.21,.25,.32,1)
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(6.65,-7.15,1.47));cam=s.camera=b.context.object;cam.data.lens=57;aim(cam,(0,.07,.53))
def light(pos,power,col,w,h):
 b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power;o.data.shape='RECTANGLE';o.data.size=w;o.data.size_y=h;o.data.color=col;aim(o,(0,0,.5))
light((-4,1,5),480,(1,.72,.44),6,2)
light((3,-4,5),370,(1,.91,.78),5,4)
light((1,5,3),305,(.71,.82,1),5,1)
b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.088));ground=b.context.object
mat=D.materials.new('Tarmac');mat.use_nodes=True;ground.data.materials.append(mat);mat.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.065,.06,.055,1)
# CUSTOM
exec(open("scripts/finish.py").read())
s.render.image_settings.file_format='PNG';s.render.filepath=root+'/work/preview.png'
if os.getenv('FINAL'):
 s.cycles.samples=48;s.cycles.adaptive_threshold=.023;s.cycles.use_adaptive_sampling=True
 s.render.resolution_x=1920;s.render.resolution_y=1080
 s.render.filepath='//renders/Camaro.png'
 b.context.preferences.filepaths.save_version=0
 credit=D.texts.new('Credits.txt');credit.write('2007/ROTB Bumblebee 1977 Camaro (RIGGED) by D4U2, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/\nhttps://sketchfab.com/3d-models/2007rotb-bumblebee-1977-camaro-rigged-ed969326f4b34381819a43959a7e9634\nModified materials, wheel placement, lettering, hub covers, lights and stage. See README.md.')
 b.ops.wm.save_as_mainfile(filepath=root+'/Camaro.blend',compress=True)
