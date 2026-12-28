# Blender 5.3, run only against Camaro.blend
import bpy as b, bmesh, numpy as np, math, os
from mathutils import Vector
D=b.data;s=b.context.scene
assert os.path.basename(D.filepath)=='Camaro.blend'
pre='Chevrolet_Camaro_Mk2_1974.'
sy=2.7432/2.83386
def smooth(t):
 t=np.clip(t,0,1)
 return t*t*(3-2*t)
def transform(a):
 x,y,z=a.T
 # retain the front overhang and add length behind the axle
 rear=smooth((y-.34)/1.05)
 return np.column_stack((x*(.986-.048*rear),sy*y+.058*smooth((y-1.6)/1.03)-.011*smooth((-y-1.75)/.7),
 z+.031*smooth((.69-np.abs(y+1.36))/.37)*smooth((.84-z)/.20)*smooth((np.abs(x)-.70)/.16)-.033-.007*rear+.029*smooth((-y-1.72)/.6)*smooth((.39-z)/.26)))
def wheel(a,rear):
 x,y,z=a.T
 cy,cz,r=(1.47066,.23673,1.061) if rear else (-1.3632,.22776,1.013)
 # shorten the deep dish without flattening the tyre shoulders
 u=np.abs(x)
 if rear:
  u=np.interp(u,[0,.68,.70,.77,.82,.86,.983,1.005,1.02],[0,.628,.67,.835,.884,.896,.928,.948,.963])
 else:u=u-.014
 return np.column_stack((np.sign(x)*u,cy*sy+(y-cy)*r,(z+.0927)*r-.0927))
def refine(o):
 m=o.data
 bm=bmesh.new();bm.from_mesh(m)
 cr=bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
 for e in bm.edges:
  if not e.is_manifold or not e.smooth or e.calc_face_angle(0)>.52 or e.link_faces[0].material_index!=e.link_faces[1].material_index:
   e[cr]=1
 vc=bm.verts.layers.float.get('crease_vert') or bm.verts.layers.float.new('crease_vert')
 for v in bm.verts:
  es=[e for e in v.link_edges if e[cr]]
  if not es:continue
  if len(es)!=2 or (es[0].other_vert(v).co-v.co).angle(es[1].other_vert(v).co-v.co,0)<2.62:v[vc]=1
 bm.to_mesh(m);bm.free()
 mod=o.modifiers.new('Panel curvature | pinned seams','SUBSURF')
 mod.levels=1;mod.render_levels=2;mod.uv_smooth='NONE';mod.use_custom_normals=True
def metal(name,color,rough):
 m=D.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=m.diffuse_color;p.inputs['Metallic'].default_value=.78;p.inputs['Roughness'].default_value=rough
 return m
dark=metal('Blackened grille',(.048,.043,.037),.36)
steel=metal('Oxidised steel',(.21,.17,.126),.38)
count=0
for o in list(s.objects):
 if o.type=='FONT' and o.name.startswith('Letter'):
  o.matrix_world.translation=Vector(wheel(np.array([o.matrix_world.translation]),o.matrix_world.translation.y>0)[0])
  o.scale*=1.13
  continue
 if o.type!='MESH' or o.name in ('Plane','Cyclorama') or not len(o.data.vertices):continue
 if o.data.users>1:o.data=o.data.copy()
 m=o.data
 w=np.array(o.matrix_world);inv=np.linalg.inv(w)
 arr=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',arr)
 a=arr.reshape(-1,3)@w[:3,:3].T+w[:3,3]
 names=[t.name for t in o.material_slots]
 if 'tire' in names or o.name.startswith('Rear hub cap'):
  rear=a[:,1].mean()>0
  if o.name.startswith('Rear hub cap'):
   a[:,1:]=[1.47066,.23673]+(a[:,1:]-[1.47066,.23673])*.61
  a=wheel(a,rear)
  if rear and 'tire' in names:m.materials[names.index('Carmetal')]=steel
 else:a=transform(a)
 if o.name in ['bee.260','bee.028']:
  m.materials[names.index('chrome')]=dark
  mask=np.zeros(len(a),bool)
  for p in m.polygons:
   if names[p.material_index]!='chrome':mask[list(p.vertices)]=True
  a[mask,1]-=.062
 m.vertices.foreach_set('co',np.ascontiguousarray(a@inv[:3,:3].T+inv[:3,3],dtype=np.float32).ravel());m.update()
 if o.name in [pre+k for k in ('007','045','037')] or o.name in ('bee.037','chassis.smd.014'):
  if 'chrome' in names:m.materials[names.index('chrome')]=dark
 if ('Bee_Yellow' in names and len(m.polygons)<2500 and not o.name.startswith(('bee.01','bee.037','chassis'))) or names==['glass']:
  refine(o);count+=1
print('Refined panels',count,flush=True)
# rear wheel fasteners
for side in [-1,1]:
 for j in range(5):
  ang=j*math.tau/5
  pos=(side*.892,1.47066*sy+.0603*math.sin(ang),(.23673+.0927)*1.061-.0927+.0603*math.cos(ang))
  b.ops.mesh.primitive_cylinder_add(vertices=6,radius=.0115,depth=.029,location=pos,rotation=(0,math.pi/2,0))
  obj=b.context.object;obj.name='Rear lug';obj.data.materials.append(D.materials['Nickel'])
  be=obj.modifiers.new('Chamfer','BEVEL');be.width=.0018;be.segments=3
  obj.parent=D.objects[pre+('033' if side>0 else '002')];obj.matrix_parent_inverse=obj.parent.matrix_world.inverted()
exec(open('scripts/nose.py').read())
s.render.filepath='//renders/Camaro_v2.png'
b.ops.object.select_all(action='DESELECT')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Camaro_v2.blend'),compress=True)
