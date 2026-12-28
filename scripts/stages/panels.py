import bpy as b,bmesh,os,math,collections
from mathutils import Vector
D=b.data;s=b.context.scene
assert os.path.basename(D.filepath)=='Camaro_v3.blend'
def obj(k):return D.objects['Chevrolet_Camaro_Mk2_1974.%03d'%k if type(k)==int else k]
groups=[('Greenhouse',[35,54,56,74,34,19,20,58,57,59,60,70,71,12,25]),('Front R',[48,47,51,119]),('Front L',['bee.038',49,52,28])]
def shell(label,keys):
 pts=[];faces=[];uv=[];orig=[];mats=[]
 for key in keys:
  o=obj(key);m=o.data;world=o.matrix_world;ids={}
  for p in m.polygons:
   mat=o.material_slots[p.material_index].name
   if not mat.startswith('Bee_Yellow'):continue
   v=world@p.center;n=(world.to_3x3()@p.normal).normalized()
   if key in (34,74,54,56) and mat=='Bee_Yellow' and (abs(v.x)<.003 or abs(n.y)>.69 or (n.z<-.5 and v.z>1.17)):continue
   mats.append(int(mat.endswith('.001')))
   face=[]
   for j in p.loop_indices:
    i=m.loops[j].vertex_index
    if i not in ids:ids[i]=len(pts);pts.append(world@m.vertices[i].co)
    face.append(ids[i]);uv.append(tuple(m.uv_layers.active.data[j].uv))
   faces.append(face);orig.append(key)
  bm=bmesh.new();bm.from_mesh(m)
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if o.material_slots[f.material_index].name.startswith('Bee_Yellow')],context='FACES')
  bm.to_mesh(m);bm.free()
 mesh=D.meshes.new(label);mesh.from_pydata(pts,[],faces);mesh.materials.append(D.materials['Bee_Yellow'])
 mesh.materials.append(D.materials['Bee_Yellow.001'])
 for f,i in zip(mesh.polygons,mats):f.material_index=i
 layer=mesh.uv_layers.new(name='UVMap')
 for i,v in enumerate(uv):layer.data[i].uv=v
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000035)
 print(label,len(pts),len(bm.verts),collections.Counter(len(e.link_faces) for e in bm.edges))
 if label=='Greenhouse':
  # Match corresponding roof and sail-panel rows, avoiding trim and glass.
  def boundary():return [v for v in bm.verts if v.is_boundary]
  rim=boundary()
  for a in list(rim):
   if not a.is_valid or not .948<a.co.y<.972 or a.co.z<1.089:continue
   pool=[v for v in rim if v.is_valid and .972<v.co.y<.99 and abs(v.co.x-a.co.x)<.0025 and abs(v.co.z-a.co.z)<.004 and .012<v.co.y-a.co.y<.026]
   if pool:
    c=min(pool,key=lambda v:(v.co-a.co).length)
    bmesh.ops.pointmerge(bm,verts=[a,c],merge_co=(a.co+c.co)/2)
  bmesh.ops.remove_doubles(bm,verts=[v for v in boundary() if .09<v.co.y<.15 and v.co.z>1.147],dist=.00062)
  bmesh.ops.remove_doubles(bm,verts=[v for v in boundary() if .89<v.co.y<.94 and v.co.z>1.08],dist=.00053)
  vc=bm.verts.layers.float.new('crease_vert')
  for v in boundary():
   if .90<v.co.y<.995 and 1.075<v.co.z<1.154:v[vc]=1
 bm.normal_update()
 cr=bm.edges.layers.float.new('crease_edge')
 for f in bm.faces:f.smooth=True
 for e in bm.edges:
  if not e.is_manifold or e.calc_face_angle(0)>.65:
   e[cr]=1.;e.smooth=False
 bm.to_mesh(mesh);bm.free();mesh.update()
 o=D.objects.new(label,mesh);s.collection.objects.link(o)
 mod=o.modifiers.new('Continuous sheet metal','SUBSURF');mod.levels=2;mod.render_levels=2;mod.uv_smooth='NONE'
for label,keys in groups:shell(label,keys)
for k in [35,54,56,74,34,58,57]:
 o=obj(k);m=o.data;w=o.matrix_world;inv=w.inverted()
 for j in {i for p in m.polygons if o.material_slots[p.material_index].name=='chrome' for i in p.vertices}:
  v=m.vertices[j];a=w@v.co;sign=1 if a.x>0 else -1
  f=min(1,max(0,(a.z-1.07)/.066))*min(1,max(0,(a.y+.034)/.152))
  a.x-=sign*.0053*f;a.z+=.0048*f
  if k in [57,58] and a.y>.88:
   end=min(1,max(0,(a.z-1.071)/.027))
   a.y+=.0052*end
   a.z+=.0042*max(0,min(1,(a.z-1.099)/.014))
  v.co=inv@a
 m.update()
# The old roof header end caps extend above the newly continuous skin.
for k in [35,54,56,34,74,19,20]:
 o=obj(k);m=o.data;w=o.matrix_world;inv=w.inverted()
 inner={i for p in m.polygons if o.material_slots[p.material_index].name=='interior' for i in p.vertices}
 outer={i for p in m.polygons if o.material_slots[p.material_index].name!='interior' for i in p.vertices}
 for i in inner-outer:
  v=m.vertices[i];a=w@v.co
  if a.z>1.115 and (.09<a.y<.15 or .90<a.y<1.005 or .43<a.y<.48):
   a.z-=.007;a.x*=.994;v.co=inv@a
 m.update()
s.render.filepath='//renders/Camaro_v4.png'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Camaro_v4.blend'),compress=True)
