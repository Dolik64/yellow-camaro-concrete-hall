def node(t,**kw):
 n=nt.nodes.new('ShaderNode'+t)
 for k,v in kw.items():setattr(n,k,v)
 return n
def put(n,k,v):
 if isinstance(v,b.types.NodeSocket):nt.links.new(v,n.inputs[k])
 else:n.inputs[k].default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 and n.inputs[k].type=='RGBA' else v
def fn(op,*args):
 n=node('Math',operation=op)
 for j,v in enumerate(args):put(n,j,v)
 return n.outputs[0]
def add(a,c):return fn('ADD',a,c)
def sub(a,c):return fn('SUBTRACT',a,c)
def mul(a,c):return fn('MULTIPLY',a,c)
def mix(a,c,k):
 n=node('MixRGB');put(n,0,k);put(n,1,a);put(n,2,c);return n.outputs[0]
def noise(scale,detail=4):
 n=node('TexNoise');put(n,0,pos);put(n,'Scale',scale);put(n,'Detail',detail);put(n,'Roughness',.69);return n.outputs[0]
def bump(a,d,strength):
 n=node('Bump');put(n,'Height',a);put(n,'Distance',d);put(n,'Strength',strength);put(bs,'Normal',n.outputs[0])
def start(m,col,r,metal=0):
 global nt,bs,pos
 nt=m.node_tree;nt.nodes.clear();bs=node('BsdfPrincipled');out=node('OutputMaterial');put(out,0,bs.outputs[0]);pos=node('NewGeometry').outputs['Position']
 put(bs,'Base Color',col);put(bs,'Roughness',r);put(bs,'Metallic',metal)
def layout():
 seen={}
 def walk(n,i):
  if seen.get(n,-1)>=i:return
  seen[n]=i
  for a in n.inputs:
   for l in a.links:walk(l.from_node,i+1)
 walk(next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0)
 levels={}
 for n,i in seen.items():
  n.location=(500-310*i,levels.get(i,0));levels[i]=n.location.y-(780 if n.type=='BSDF_PRINCIPLED' else 490 if n.type=='TEX_NOISE' else 320)
for m in list(D.materials):
 name=m.name
 if not m.node_tree or name=='Tarmac':continue
 if name.startswith('Bee_Yellow'):
  tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and 'Bee_Paint' in n.image.name)
  for n in list(m.node_tree.nodes):
   if n.type in ['OUTPUT_MATERIAL','GROUP']:m.node_tree.nodes.remove(n)
  nt=m.node_tree;bs=node('BsdfPrincipled');put(node('OutputMaterial'),0,bs.outputs[0]);pos=node('NewGeometry').outputs['Position']
  sep=node('SeparateXYZ');put(sep,0,pos);x,y,z=sep.outputs
  grain=noise(175);cloud=noise(3);chips=noise(41)
  def patch(u,v,w,h):
   a=mul(sub(y,u),1/w);c=mul(sub(z,v),1/h)
   return add(mul(a,a),mul(c,c))
  scar=patch(.05,.606,.48,.006)
  for t in [patch(-.57,.256,.18,.019),patch(-1.36,.656,.21,.015),patch(.72,.72,.05,.024),patch(-.58,.85,.16,.022),patch(-1.77,.71,.043,.027),patch(1.97,.59,.209,.127),patch(.61,.235,.32,.013)]:
   scar=fn('MINIMUM',scar,t)
  scar=add(scar,add(mul(sub(chips,.5),3.1),mul(sub(cloud,.5),5)))
  side=fn('GREATER_THAN',fn('ABSOLUTE',x),.79)
  worn=mul(side,fn('LESS_THAN',scar,1.15))
  steel=mul(side,fn('LESS_THAN',scar,.76))
  dirt=fn('MAXIMUM',0,sub(.46,z))
  base=mix((.009,.007,.006),(.96,.46,.006),fn('GREATER_THAN',tex.outputs[0],.13))
  base=mix(base,(.12,.065,.022),add(mul(dirt,1.15),mul(.27,cloud)))
  base=mix(base,mix((.048,.014,.006),(.29,.094,.022),chips),worn)
  base=mix(base,mix((.058,.047,.04),(.32,.294,.252),grain),steel)
  put(bs,0,base);put(bs,'Metallic',mul(.66,steel));put(bs,'Roughness',add(add(.29,mul(.34,cloud)),mul(.32,worn)));put(bs,'Coat Weight',mul(.10,sub(1,worn)));put(bs,'Coat Roughness',.28)
  bump(sub(grain,mul(2,worn)),.00055,.24)
 elif name=='glass':
  start(m,(.87,.94,.95),.038);put(bs,'Transmission Weight',1);put(bs,'IOR',1.46)
  out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');mx=node('MixShader');put(mx,0,.18);put(mx,1,node('BsdfTransparent').outputs[0]);put(mx,2,bs.outputs[0]);put(out,0,mx.outputs[0])
 elif name.startswith('chrome') or name in ('Carmetal','Pipes','intcolorsilver','screw_036'):
  start(m,(.67,.64,.59) if name.startswith('chrome') else (.42,.397,.36),.25,.94)
  put(bs,'Roughness',add(.115 if name.startswith('chrome') else .245,mul(.28,noise(12))));bump(noise(370),.00007,.17)
 elif name in ['tire','interior','undercarriage','Seat','ptn_fabric_018','stitch_003','forza_colors','sdd_bee_paint.001','s4_b.001','ridges_008b','grey','warnMat.001','Gauge','intyellow','EngineOrnge']:
  color={'intyellow':(.55,.24,.01),'EngineOrnge':(.63,.09,.015),'Seat':(.029,.022,.018),'grey':(.32,.32,.31),'sdd_bee_paint.001':(.67,.32,.012)}.get(name,(.014,.013,.012))
  start(m,color,.59 if name=='tire' else .45)
  bump(noise(420,2),.00028,.33)
 else:continue
 layout()
start(mat,(.06,.06,.06),.68)
put(bs,0,mix((.014,.015,.018),(.097,.089,.076),noise(1.9)));bump(noise(135),.0025,.65);layout()
# seamless studio wall
verts=[];faces=[]
for j in range(34):
 a=min(j,32)*math.pi/64;d=5+3*math.sin(a);z=-.089+3*(1-math.cos(a))+(15 if j==33 else 0)
 for t in [-50,50]:verts.append((.75*t-.66144*d,.66144*t+.75*d,z))
 if j:faces.append((2*j-2,2*j-1,2*j+1,2*j))
mesh=D.meshes.new('Cyclorama');mesh.from_pydata(verts,[],faces);mesh.materials.append(mat)
for p in mesh.polygons:p.use_smooth=True
wall=D.objects.new('Cyclorama',mesh);s.collection.objects.link(wall)
for n in D.node_groups['VertexLitGeneric'].nodes:
 if n.type in ('TEX_IMAGE','TEX_ENVIRONMENT') and n.image and 'envmap_blur3' in n.image.name:
  for link in list(n.outputs[0].links):
   dst=link.to_socket;nt0=n.id_data;nt0.links.remove(link)
   if dst.type=='RGBA':dst.default_value=(.24,.23,.21,1)
  n.image=None
for name,color,rough in [('Sidewall lettering',(.51,.46,.37),.68),('Pressed glass',(.55,.65,.69),.19),('Nickel',(.56,.51,.43),.21)]:
 m=D.materials.new(name);m.use_nodes=True;start(m,color,rough,.89 if name=='Nickel' else 0)
 if name=='Pressed glass':
  put(bs,'Transmission Weight',.9);sep=node('SeparateXYZ');put(sep,0,pos)
  bump(add(fn('SINE',mul(sep.outputs[0],1100)),mul(.32,fn('SINE',mul(sep.outputs[2],430)))),.00026,.45)
 layout()
for o in [D.objects['bee.260'],D.objects['bee.028']]:
 for slot in o.material_slots:
  if slot.name=='glass':slot.material=D.materials['Pressed glass']
for side in [-1,1]:
 for rear in [False,True]:
  obj=D.objects['Chevrolet_Camaro_Mk2_1974.'+({1:'033',-1:'002'} if rear else {1:'050',-1:'009'})[side]]
  if rear:
   delta=obj.matrix_world.to_3x3().inverted()@Vector((0,0,-.01564))
   if obj.data.users>1:obj.data=obj.data.copy()
   for v in obj.data.vertices:v.co+=delta
  x,y,z,r=(1.0056,1.47066,.23673,.268) if rear else (.9113,-1.3632,.22776,.258)
  for word,angle in [('Radial T/A',0),('BFGoodrich',math.pi)]:
   for j,ch in enumerate(word):
    if ch==' ':continue
    a=angle+(j-(len(word)-1)/2)*.071
    curve=D.curves.new('Raised rubber','FONT');curve.body=ch;curve.size=.028;curve.align_x='CENTER';curve.align_y='CENTER';curve.extrude=.00045;curve.bevel_depth=.00019;curve.bevel_resolution=1
    curve.materials.append(D.materials['Sidewall lettering'])
    oo=D.objects.new('Letter '+ch,curve);s.collection.objects.link(oo);oo.location=(side*x,y+side*r*math.sin(a),z+r*math.cos(a))
    from mathutils import Matrix
    oo.rotation_euler=Matrix(((0,0,side),(side*math.cos(a),side*math.sin(a),0),(-math.sin(a),math.cos(a),0))).to_euler()
    world=oo.matrix_world.copy();oo.parent=obj;oo.matrix_parent_inverse=obj.matrix_world.inverted()
  if rear:
   b.ops.mesh.primitive_cylinder_add(vertices=48,radius=.061,depth=.038,location=(side*.836,y,z),rotation=(0,math.pi/2,0));cap=b.context.object;cap.name='Rear hub cap';cap.data.materials.append(D.materials['Nickel']);bev=cap.modifiers.new('Round','BEVEL');bev.width=.006;bev.segments=4
   cap.parent=obj;cap.matrix_parent_inverse=obj.matrix_world.inverted()
for o in s.objects:
 if o.type=='LIGHT':o.visible_glossy=False if o.location.x<0 else True
light((1,-6,.98),170,(1,.92,.78),5,.76)
light((5,0,1.8),150,(1,.86,.61),4,.55)
# Keep only used images and embed texture bytes.
for i in list(D.images):
 if i.source=='FILE' and not i.packed_file:
  if i.size[0]:i.pack()
  else:D.images.remove(i,do_unlink=True)
b.ops.object.select_all(action='DESELECT')
b.context.view_layer.objects.active=cam
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
for n,c in [('Bee_Yellow',(.9,.48,.01,1)),('tire',(.016,.016,.016,1)),('glass',(.05,.07,.08,1)),('Tarmac',(.09,.09,.09,1))]:D.materials[n].diffuse_color=c
