# v6: one continuous door skin per side. Runs on Camaro_v5.blend.
import bpy as b,bmesh,os,math
D=b.data;s=b.context.scene
assert os.path.basename(D.filepath)=='Camaro_v5.blend'
P='Chevrolet_Camaro_Mk2_1974.'
def door(label,low,high):
 pts=[];faces=[];uv=[];src=[]
 for part,key in enumerate((low,high)):
  o=D.objects[P+key];m=o.data;w=o.matrix_world;ids={}
  for p in m.polygons:
   if not o.material_slots[p.material_index].name.startswith('Bee_Yellow'):continue
   f=[]
   for j in p.loop_indices:
    i=m.loops[j].vertex_index
    if i not in ids:ids[i]=len(pts);pts.append(w@m.vertices[i].co);src.append(part)
    f.append(ids[i]);uv.append(tuple(m.uv_layers.active.data[j].uv))
   faces.append(f)
  bm=bmesh.new();bm.from_mesh(m)
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if o.material_slots[f.material_index].name.startswith('Bee_Yellow')],context='FACES')
  bm.to_mesh(m);bm.free()
 me=D.meshes.new(label);me.from_pydata(pts,[],faces);me.materials.append(D.materials['Bee_Yellow'])
 l=me.uv_layers.new(name='UVMap')
 for i,v in enumerate(uv):l.data[i].uv=v
 bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
 lay=bm.verts.layers.int.new('part')
 for v,p in zip(bm.verts,src):v[lay]=p
 # the two halves overlapped by 4 mm; merge matching vertices halfway
 rim=[v for v in bm.verts if v.is_boundary and .47<v.co.z<.51];pairs=0;used=set()
 for v in [v for v in rim if v[lay]==0]:
  c=[u for u in rim if u[lay]==1 and u not in used and abs(u.co.x-v.co.x)<.0003 and abs(u.co.y-v.co.y)<.0003 and abs(u.co.z-v.co.z)<.0047]
  if c:
   u=min(c,key=lambda u:(u.co-v.co).length);used.add(u);q=(u.co+v.co)/2;u.co=q;v.co=q;pairs+=1
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00003);bm.normal_update()
 ce=bm.edges.layers.float.new('crease_edge');cv=bm.verts.layers.float.new('crease_vert')
 for f in bm.faces:f.smooth=True
 for e in bm.edges:
  if not e.is_manifold or e.calc_face_angle(0)>.52:e[ce]=1;e.smooth=False
 for v in bm.verts:
  es=[e for e in v.link_edges if e[ce]]
  if es and (len(es)!=2 or (es[0].other_vert(v).co-v.co).angle(es[1].other_vert(v).co-v.co,0)<2.62):v[cv]=1
 outer=[e for e in bm.edges if e.is_boundary and all(abs(v.co.x)>.905 and .46<v.co.z<.52 and -.55<v.co.y<.84 for v in e.verts)]
 print(label,'pairs',pairs,'open seam edges',len(outer),flush=True)
 bm.to_mesh(me);bm.free()
 o=D.objects.new(label,me);s.collection.objects.link(o)
 mod=o.modifiers.new('Continuous sheet metal','SUBSURF');mod.levels=2;mod.render_levels=2;mod.uv_smooth='NONE'
door('Door R','042','014');door('Door L','010','011')
# The bevel edge mask also caught inner braces right under the skin and traced them into the paint.
for name in ('Bee_Yellow','Bee_Yellow.001'):
 nt=D.materials[name].node_tree
 n=next(n for n in nt.nodes if n.label=='Worn panel edges')
 for l in list(n.outputs[0].links):
  so=l.to_socket;nt.links.remove(l);so.default_value=0
 hit=0
 for n in nt.nodes:
  if n.type=='MATH' and n.operation=='SUBTRACT' and not n.inputs[1].is_linked and any(abs(n.inputs[1].default_value-u)<1e-5 for u in (-.37,.84)):
   q=n
   while q.type=='MATH' and q.operation!='EXPONENT' and q.outputs[0].links:q=q.outputs[0].links[0].to_node
   if q.type=='MATH' and q.operation=='EXPONENT':
    k=q.outputs[0].links[0].to_node;next(i for i in k.inputs[:2] if not i.is_linked).default_value=0;hit+=1
 print(name,'removed upright scuffs',hit)
s.render.filepath='//renders/Camaro_v6.png'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Camaro_v6.blend'),compress=True)
