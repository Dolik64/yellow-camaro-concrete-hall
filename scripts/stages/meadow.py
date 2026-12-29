# v8: dry meadow on a hill at sunset, inspired by the 2007 film. Runs on Camaro_v7.blend.
# Models, textures and sky: Poly Haven, CC0 (get_meadow_assets.py). Tall grass, mountains, shed and fence are made here.
import os,bpy as b,math,random
import numpy as np
from mathutils import Vector,Matrix,noise as mn
D=b.data;s=b.context.scene
assert os.path.basename(D.filepath)=='Camaro_v7.blend'
_src=open('scripts/realism.py').read().split('\ndef paint(m):')[0]
exec('\n'.join(l for l in _src.splitlines() if not l.startswith('assert')))
A='assets_polyhaven/';random.seed(7);rng=np.random.default_rng(7)
GZ=-.0905
SUNAZ=float(os.getenv('SUNAZ','-9'));SUNEL=float(os.getenv('SUNEL','8.5'))
SUNP=float(os.getenv('SUNP','9'));FILL=float(os.getenv('FILL','215'));SKYS=float(os.getenv('SKYS','1.0'))
def at(u,d,z=0):return (.741*u-.671*d,.671*u+.741*d,z)
def ud(x,y):return .741*x+.671*y,-.671*x+.741*y
# --- remove the hall
hall=('Plane','Concrete panel','Pier','Kerb','Form tie','Roof slab','Roof beam')
for o in list(s.objects):
 if o.type=='LIGHT' or any(o.name==h or (o.name.startswith(h+'.') and o.name!='Plane.001') for h in hall):D.objects.remove(o,do_unlink=True)
def coll(name,hide=False):
 c=D.collections.new(name);s.collection.children.link(c)
 if hide:s.view_layers[0].layer_collection.children[name].exclude=True
 return c
LAND=coll('Meadow');LIB=coll('Plant library',True)
def smooth(a,c,v):
 t=np.clip((v-a)/(c-a),0,1);return t*t*(3-2*t)
def nz(x,y,k,o=0.):return mn.fractal(Vector((x*k+o,y*k-o,o)),1.,2.,4)
def height(x,y):
 u,d=ud(x,y);r=math.hypot(x*1.1,y*.75)
 f=float(smooth(3.5,9.,r))
 h=f*(.22*nz(x,y,.13,3.1)+.05*nz(x,y,.6,1.7))
 h+=.75*float(smooth(7,20,d))-float(smooth(23,75,d))*20-.35*float(smooth(-4,-14,d))*0
 for tr in (-.82,.82):   # wheel ruts
  h-=.022*math.exp(-((x-tr-.10*math.sin(y*.35))/.20)**2)*float(smooth(2.6,4.5,abs(y)))
 return GZ+h
def grassy(x,y):
 # 0 = bare track, 1 = dense meadow
 w=.8*nz(x,y,.33,5.)+.35*nz(x,y,1.1,2.)
 back=float(smooth(2.1,4.3,-x+w));front=float(smooth(5.2,9.,x+w))*.75
 return max(back,front)
# --- terrain
us=np.concatenate([np.linspace(-75,-14,45),np.linspace(-13.6,13.6,170),np.linspace(14,75,45)]);ds=np.concatenate([np.linspace(-14,16,190),np.linspace(16.4,110,120)])
vs=[];gm=[]
for d in ds:
 for u in us:
  x,y,_=at(u,d);vs.append((x,y,height(x,y)));gm.append(grassy(x,y))
n=len(us);fc=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(ds)-1) for i in range(n-1)]
me=D.meshes.new('Terrain');me.from_pydata(vs,[],fc);me.shade_smooth();at_=me.attributes.new('grass','FLOAT','POINT');at_.data.foreach_set('value',gm)
ter=D.objects.new('Terrain',me);LAND.objects.link(ter)
def newmat(name,col=(.2,.2,.2),r=.8):
 m=D.materials.new(name);m.use_nodes=True;start(m,col,r);return m
def T(f,size,color=False,box=False,vec=None,rot=0):
 im=D.images.load(os.path.abspath(A+f),check_existing=True)
 if not color:im.colorspace_settings.name='Non-Color'
 mp=node('Mapping');put(mp,'Vector',pos if vec is None else vec);mp.inputs['Scale'].default_value=(1/size,)*3;mp.inputs['Rotation'].default_value=(0,0,rot)
 n=node('TexImage',projection='BOX' if box else 'FLAT');n.image=im
 if box:n.projection_blend=.2
 put(n,0,mp.outputs[0]);return n.outputs[0]
HAZE=(1.0,.50,.155);HL=float(os.getenv('HL','1500'));HS=float(os.getenv('HS','.78'))
def haze(L=None):
 # aerial perspective: distance fades into golden haze
 out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');src=out.inputs[0].links[0].from_socket
 cd=node('CameraData');k=sub(1,fn('EXPONENT',mul(cd.outputs['View Distance'],-1/(L or HL))))
 em=node('Emission');put(em,0,HAZE);put(em,1,HS)
 mx=node('MixShader');put(mx,0,mul(k,.97));put(mx,1,src);put(mx,2,em.outputs[0]);put(out,0,mx.outputs[0]);finish()
m=newmat('Dirt track and meadow');axes()
gA=node('Attribute');gA.attribute_name='grass';g=gA.outputs['Fac']
big=N(.5,5);mid=N(3,5)
def pair(f,c=False):return T(f,2.7,c),T(f,4.3,c,rot=1.1)
blend=ramp(big,.42,.58)
d1,d2=pair('dry_ground_rocks/dry_ground_rocks_Diffuse.jpg',True);dirt=mix(d1,d2,blend)
w1,w2=pair('withered_grass/withered_grass_Diffuse.jpg',True);straw=mix(w1,w2,blend)
hs=node('HueSaturation');put(hs,'Color',dirt);put(hs,'Saturation',.72);put(hs,'Value',1.05)
straw=mix(straw,(.42,.27,.105),.45)
k=ramp(add(g,mul(sub(mid,.5),.7)),.18,.55)
put(bs,0,mix(hs.outputs[0],straw,k));put(bs,'Roughness',.93);put(bs,'Specular IOR Level',.25)
h1,h2=pair('dry_ground_rocks/dry_ground_rocks_Displacement.jpg');e1,e2=pair('withered_grass/withered_grass_Displacement.jpg')
put(bs,'Normal',relief(mix(mix(h1,h2,blend),mix(e1,e2,blend),k),.055,1.))
haze();me.materials.append(m)
# --- ridges in the haze
def ridge(name,dist,base,amp,k,seed,col,wid):
 v=[];f=[];N0=420
 for i in range(N0+1):
  u=(i/N0-.5)*wid;e=base+amp*(.55+.9*mn.fractal(Vector((u*k+seed,seed*1.7,0)),.9,2.1,7))
  for q,(dd,zz) in enumerate(((0,-60),(dist*.10,-60+(e+60)*.62),(dist*.18,e),(dist*.4,-60))):
   jj=.05*amp*mn.fractal(Vector((u*k*7+q*9,seed,q)),1,2,4);v.append(at(u,dist+dd,zz+(jj if q in(1,2) else 0)))
 for i in range(N0):
  for q in range(3):a=i*4+q;f.append((a,a+4,a+5,a+1))
 me=D.meshes.new(name);me.from_pydata(v,[],f);me.shade_smooth();o=D.objects.new(name,me);LAND.objects.link(o)
 m=newmat(name,col,1.);axes();sc=9/dist
 put(bs,0,mix(col,tuple(c*.33 for c in col),ramp(N(sc*3.,8),.46,.60)));put(bs,'Specular IOR Level',.0);bump(N(sc*4,8),dist*.012,.8);haze();me.materials.append(m)
ridge('Near hill',150,-13,11,.012,2.3,(.30,.20,.085),520)
ridge('Hills',420,-14,34,.006,5.1,(.23,.165,.08),1300)
ridge('Mountains',1300,10,95,.0022,8.4,(.17,.13,.09),3600)
ridge('Far mountains',3300,40,300,.0009,11.7,(.15,.12,.10),8500)
# --- plants from the library
def append(f,names):
 with D.libraries.load(os.path.abspath(A+f)) as (src,dst):dst.objects=list(names)
 for o in dst.objects:LIB.objects.link(o)
 return dst.objects
def group(name,objs):
 c=D.collections.new(name)
 LIB.children.link(c)
 for i,o in enumerate(objs):
  o.name='%02d %s'%(i,o.name);o.parent=None;o.location=(0,0,0)
  LIB.objects.unlink(o) if o.name in LIB.objects else None
  c.objects.link(o)
 return c
def retint(m,col,fac):
 # Poly Haven leaves take their colour from a group input; multiply it by a dry tint that varies per clump
 global nt,bs,pos
 nt=m.node_tree;pos=node('NewGeometry').outputs['Position'];g=next(n for n in nt.nodes if n.type=='GROUP' and 'Diffuse' in n.inputs)
 rnd=node('ObjectInfo').outputs['Random']
 for k in ('Diffuse','Diffuse Dead'):
  if k not in g.inputs or not g.inputs[k].links:continue
  c0=g.inputs[k].links[0].from_socket;bw=node('RGBToBW');put(bw,0,c0)
  tint=node('MixRGB',blend_type='MULTIPLY');put(tint,0,1);put(tint,1,mix(col,tuple(c*.62 for c in col),rnd));put(tint,2,sat(mul(bw.outputs[0],4.2)))
  put(g,k,mix(c0,tint.outputs[0],fac))
 if 'Dead Amount' in g.inputs:g.inputs['Dead Amount'].default_value=1
gr=group('Dry grass',append('grass_medium_02/grass_medium_02.blend',['grass_medium_02_'+c for c in 'abcde']))
bu=group('Small bushes',append('wild_rooibos_bush/wild_rooibos_bush.blend',['wild_rooibos_bush_%s_LOD1'%c for c in 'abcde']))
sh=group('Shrubs',append('searsia_lucida/searsia_lucida.blend',['searsia_lucida_%s_LOD1'%c for c in 'abcdef']))
st=group('Stones',append('namaqualand_stones_01/namaqualand_stones_01.blend',['namaqualand_stones_01_%s_LOD2'%c for c in 'abcde']))
for m in D.materials:
 if m.name=='grass_medium_02':retint(m,(.62,.41,.16),.85)
 elif m.name=='wild_rooibos_bush_leaves':retint(m,(.42,.27,.09),.6)
 elif m.name=='searsia_lucida_leaves':retint(m,(.20,.19,.06),.4)
# --- own tall grass (oats) with seed heads
gm_=newmat('Golden grass',(.6,.4,.15),.6);axes()
oi=node('ObjectInfo').outputs['Random'];uvn=node('TexCoord').outputs['Generated'];sp=node('SeparateXYZ');put(sp,0,uvn);ht=sp.outputs[2]
col=mix(mix((.50,.31,.095),(.66,.47,.20),oi),(.30,.185,.065),ramp(ht,.35,.0));put(bs,0,col);put(bs,'Roughness',.55);put(bs,'Specular IOR Level',.3)
tl=node('BsdfTranslucent');put(tl,0,mix((.80,.50,.15),(.92,.66,.27),oi));mx=node('MixShader');put(mx,0,.48);put(mx,1,bs.outputs[0]);put(mx,2,tl.outputs[0]);put(next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0,mx.outputs[0]);finish()
def clump(i,blades,hmin,hmax,heads):
 v=[];f=[]
 def quad(p,q,w0,w1,sd):
  a=len(v);v.extend([p-sd*w0,p+sd*w0,q+sd*w1,q-sd*w1]);f.append((a,a+1,a+2,a+3))
 for _ in range(blades):
  a=random.uniform(0,math.tau);r=abs(random.gauss(0,.055));p=Vector((r*math.cos(a),r*math.sin(a),-.02));a+=random.uniform(-.8,.8)
  H=random.uniform(hmin,hmax);lean=random.uniform(.05,.42);bend=random.uniform(.2,1.1);sg=7;dirv=Vector((math.cos(a),math.sin(a),0));sd=Vector((-math.sin(a),math.cos(a),0))
  w=random.uniform(.0016,.0034);head=random.random()<heads
  if head:H*=1.22;w*=.55;bend*=.7
  ang=lean
  for j in range(sg):
   ang+=bend/sg*(j/sg)*1.6;q=p+(dirv*math.sin(ang)+Vector((0,0,math.cos(ang))))*H/sg
   quad(p,q,w*(1-j/sg*.75),w*(1-(j+1)/sg*.75),sd)
   if head and j>=sg-3:
    for z in range(6):
     t=random.random();c=p.lerp(q,t);aa=random.uniform(0,math.tau);o=Vector((math.cos(aa),math.sin(aa),random.uniform(-.9,.5))).normalized()
     L=random.uniform(.012,.026);quad(c,c+o*L*.5,.0004,.0026,Vector((-o.y,o.x,.2)).normalized());quad(c+o*L*.5,c+o*L,.0026,.0003,Vector((-o.y,o.x,.2)).normalized())
   p=q
 me=D.meshes.new('Oats %d'%i);me.from_pydata(v,[],f);me.materials.append(gm_);o=D.objects.new('Oats %d'%i,me);LIB.objects.link(o);return o
ov=group('Tall grass',[clump(i,random.randint(26,46),.34,.74,.30) for i in range(9)])
lo=group('Low tufts',[clump(20+i,random.randint(16,30),.07,.24,.06) for i in range(6)])
def scatter(name,col,P):
 if not P:return
 P=np.array(P);me=D.meshes.new(name);me.from_pydata([tuple(p[:3]) for p in P],[],[])
 for an,ty,dat in (('rot','FLOAT_VECTOR',P[:,3:6].ravel()),('sc','FLOAT',P[:,6]),('idx','INT',P[:,7].astype(int))):
  at_=me.attributes.new(an,ty,'POINT');at_.data.foreach_set('vector' if ty=='FLOAT_VECTOR' else 'value',dat)
 o=D.objects.new(name,me);LAND.objects.link(o)
 t=D.node_groups.new(name,'GeometryNodeTree');t.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');t.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 I=t.nodes.new('NodeGroupInput');O=t.nodes.new('NodeGroupOutput');C=t.nodes.new('GeometryNodeCollectionInfo');C.inputs['Collection'].default_value=col;C.inputs['Separate Children'].default_value=True;C.inputs['Reset Children'].default_value=True
 X=t.nodes.new('GeometryNodeInstanceOnPoints');X.inputs['Pick Instance'].default_value=True
 def attr(n,ty):
  a=t.nodes.new('GeometryNodeInputNamedAttribute');a.data_type=ty;a.inputs[0].default_value=n;return next(q for q in a.outputs if q.enabled and q.name=='Attribute')
 e2r=t.nodes.new('FunctionNodeEulerToRotation');L=t.links.new
 L(I.outputs[0],X.inputs['Points']);L(C.outputs[0],X.inputs['Instance']);L(attr('rot','FLOAT_VECTOR'),e2r.inputs[0]);L(e2r.outputs[0],X.inputs['Rotation']);L(attr('sc','FLOAT'),X.inputs['Scale']);L(attr('idx','INT'),X.inputs['Instance Index']);L(X.outputs[0],O.inputs[0])
 o.modifiers.new('Scatter','NODES').node_group=t;print(name,len(P),flush=True)
def field(count,dr,prob,scale,kinds,tilt=.12,far=1.6,extra=3.):
 P=[]
 while len(P)<count:
  d=dr[0]+(dr[1]-dr[0])*random.random()**far;hw=.45*(d+9.8)+extra;u=random.uniform(-hw,hw);x,y,_=at(u,d)
  if abs(x)<1.08 and abs(y)<2.75:continue
  if math.hypot(x-6.55,y+7.3)<1.3 or random.random()>prob(x,y,u,d):continue
  P.append((x,y,height(x,y),random.gauss(0,tilt),random.gauss(0,tilt),random.uniform(0,math.tau),random.uniform(*scale),random.randrange(kinds)))
 return P
def near(x,y,u,d):return d>-6.5
patch=lambda x,y:.35+.65*float(smooth(-.25,.25,nz(x,y,.45,9.)))
scatter('Scatter tall grass',ov,field(21000,(-7,30),lambda x,y,u,d:grassy(x,y)**1.4*patch(x,y),(.65,1.35),9))
scatter('Scatter dry grass',gr,field(12500,(-7,24),lambda x,y,u,d:grassy(x,y)*.9+.012,(.8,1.9),5))
scatter('Scatter low tufts',lo,field(5600,(-8.5,14),lambda x,y,u,d:(.10+.9*float(smooth(.05,.35,grassy(x,y)+.35*nz(x,y,.9,4.))))*(0.25 if abs(abs(x)-.8)<.3 else 1),(.5,1.3),6,far=1.))
scatter('Scatter small bushes',bu,field(170,(1,30),lambda x,y,u,d:float(grassy(x,y)>.8)*.8,(.8,1.7),5))
def shr(x,y,u,d):return float(d>13 and abs(u)>2.5)
scatter('Scatter shrubs',sh,field(26,(13,40),shr,(.6,1.1),6,.04,1.))
scatter('Scatter stones',st,field(900,(-8.5,12),lambda x,y,u,d:1-.8*grassy(x,y),(.10,.55),5,.5,1.))
scatter('Scatter larger stones',st,field(26,(-6,12),lambda x,y,u,d:float(abs(x)>1.9),(1.2,2.6),5,.3,1.))
# --- tree
tr=append('island_tree_02/island_tree_02.blend',['island_tree_02_LOD0'])[0];LIB.objects.unlink(tr);LAND.objects.link(tr)
TU,TD,TS,TR=[float(q) for q in os.getenv('TREE','-6.4,8.5,2.5,2.2').split(',')]
x,y,_=at(TU,TD);tr.name='Tree';tr.location=(x,y,height(x,y)-.12);tr.scale=(TS,)*3;tr.rotation_euler=(0,0,TR)
for sl in tr.material_slots:
 if 'leaves' in sl.material.name:retint(sl.material,(.17,.15,.045),.45)
br=append('dry_branches_medium_01/dry_branches_medium_01.blend',['dry_branches_medium_01_'+c for c in 'abc'])
for o,(u,d,r) in zip(br,((-3.2,4.4,.4),(3.9,-1.9,1.9),(-3.4,-3.4,2.7))):
 LIB.objects.unlink(o);LAND.objects.link(o);x,y,_=at(u,d);o.location=(x,y,height(x,y)+.05);o.rotation_euler=(0,0,r)
# --- shed and barrels
wood=newmat('Weathered wood');axes();ob=node('TexCoord').outputs['Object'];wd=T('weathered_planks/weathered_planks_Diffuse.jpg',1.6,True,True,ob)
put(bs,0,mix(wd,(.10,.065,.04),.45));put(bs,'Roughness',.88);bump(T('weathered_planks/weathered_planks_Displacement.jpg',1.6,False,True,ob),.01,.8);haze()
tin=newmat('Rusty sheet');axes();ob=node('TexCoord').outputs['Object'];put(bs,0,T('rusty_corrugated_iron/rusty_corrugated_iron_Diffuse.jpg',1.5,True,True,ob));put(bs,'Roughness',.7);put(bs,'Metallic',.2);haze()
def box(name,M,dim,mat,bev=.006):
 v=[(sx*dim[0]/2,sy*dim[1]/2,sz*dim[2]/2) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
 me=D.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(mat);o=D.objects.new(name,me);LAND.objects.link(o);o.matrix_world=M;mo=o.modifiers.new('Edges','BEVEL');mo.width=bev;return o
HU,HD=[float(q) for q in os.getenv('HUT','8.6,15.0').split(',')]
x,y,_=at(HU,HD);HM=Matrix.Translation((x,y,height(x,y)))@Matrix.Rotation(.736+.42,4,'Z')
W,Dp,Hh=3.6,2.6,2.05
for side,(ln,off,rot) in enumerate(((W,-Dp/2,0),(W,Dp/2,0),(Dp,-W/2,math.pi/2),(Dp,W/2,math.pi/2))):
 t=-ln/2
 while t<ln/2-.05:
  w=min(random.uniform(.13,.21),ln/2-t);cy=off if rot==0 else t+w/2;hh=Hh+.075+(cy+Dp/2+.3)/(Dp+.55)*.40+random.uniform(-.02,.0)
  if random.random()>.045:
   loc=Matrix.Translation((t+w/2,off,hh/2-.05)) if rot==0 else Matrix.Translation((off,t+w/2,hh/2-.05))@Matrix.Rotation(rot,4,'Z')
   box('Board',HM@loc@Matrix.Rotation(random.gauss(0,.012),4,'Y'),(w-.012,.026,hh),wood,.003)
  t+=w
seg=60;v=[];f=[]
for i in range(seg*3+1):
 xx=-W/2-.25+(W+.5)*i/(seg*3);zz=.018*math.sin(i*math.tau/6)
 v+=[(xx,-Dp/2-.3,Hh+.02+zz),(xx,Dp/2+.25,Hh+.42+zz)]
 if i:f.append((2*i-2,2*i,2*i+1,2*i-1))
me=D.meshes.new('Sheet roof');me.from_pydata(v,[],f);me.materials.append(tin);me.shade_smooth();o=D.objects.new('Sheet roof',me);LAND.objects.link(o);o.matrix_world=HM;o.modifiers.new('Thickness','SOLIDIFY').thickness=.004
bar=append('barrel_03/barrel_03.blend',['barrel_03'])[0];LIB.objects.unlink(bar)
nt=bar.material_slots[0].material.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');pos=node('NewGeometry').outputs['Position']
bw=node('RGBToBW');put(bw,0,bs.inputs['Base Color'].links[0].from_socket);put(bs,'Base Color',mix((.045,.022,.012),(.34,.15,.06),sat(mul(bw.outputs[0],2.2))));put(bs,'Metallic',.1)
for u,d,r,ly in ((HU-3.1,HD-1.9,.3,0),(HU-3.85,HD-1.6,1.9,0),(HU-4.6,HD-2.6,1.25,1)):
 o=bar.copy();LAND.objects.link(o);x,y,_=at(u,d);o.location=(x,y,height(x,y)+(.30 if ly else -.02));o.rotation_euler=(math.pi/2 if ly else 0,0,r)
def cyl(name,p,q,r,mat):
 p,q=Vector(p),Vector(q);dv=q-p;b.ops.mesh.primitive_cylinder_add(vertices=14,radius=r,depth=dv.length,location=(p+q)/2,rotation=dv.to_track_quat('Z','Y').to_euler());o=b.context.object;o.name=name;o.data.materials.append(mat);o.data.shade_smooth()
 for c in list(o.users_collection):c.objects.unlink(o)
 LAND.objects.link(o)
# post and wire fence on the edge of the hill
wire=D.materials['Oxidised steel'];last=None
for i,u in enumerate(np.arange(-15,17,2.6)):
 dd=17.5+1.2*math.sin(u*.21);x,y,_=at(u,dd);z=height(x,y);t=Vector((x+random.gauss(0,.05),y+random.gauss(0,.05),z+random.uniform(1.05,1.25)))
 cyl('Post',(x,y,z-.1),t,.035,wood)
 if last:
  for q in (.55,.92):cyl('Wire',last[0].lerp(last[1],q),Vector((x,y,z)).lerp(t,q),.0028,wire)
 last=(Vector((x,y,z)),t)
# --- sky and sun
w=s.world;wt=nt=w.node_tree;nt.nodes.clear()
hp=os.path.abspath(A+'syferfontein_1d_clear_puresky_4k.hdr');im=D.images.load(hp);px=np.empty(im.size[0]*im.size[1]*4,'f');im.pixels.foreach_get(px);px=px.reshape(im.size[1],im.size[0],4)[...,:3].sum(2);iy,ix=np.unravel_index(px.argmax(),px.shape)
lon=(ix/im.size[0]-.5)*math.tau    # azimuth of the sun in the image
a=math.radians(SUNAZ);sd=Vector(at(math.sin(a),math.cos(a)));saz=math.atan2(sd.y,sd.x)
print('HDR sun px',ix,iy,'elev',(iy/im.size[1]-.5)*180,flush=True)
co=node('TexCoord');mp=node('Mapping');put(mp,'Vector',co.outputs['Generated']);mp.inputs['Rotation'].default_value=(0,0,-lon-saz)
env=node('TexEnvironment');env.image=im;put(env,'Vector',mp.outputs[0])
sep=node('SeparateXYZ');put(sep,0,co.outputs['Generated'])
warm=node('MixRGB',blend_type='MULTIPLY');put(warm,0,1);put(warm,1,env.outputs[0]);put(warm,2,(1.12,.93,.74))
bw=node('RGBToBW');put(bw,0,env.outputs[0]);cream=node('MixRGB',blend_type='MULTIPLY');put(cream,0,1);put(cream,1,bw.outputs[0]);put(cream,2,(1.3,.80,.33))
sky=mix(warm.outputs[0],cream.outputs[0],ramp(sep.outputs[2],.55,.02))
hz=node('MixRGB',blend_type='MIX');put(hz,0,mul(.85,ramp(sep.outputs[2],.16,-.01)));put(hz,1,sky);put(hz,2,tuple(c*HS for c in HAZE))
# sun disc and glow, camera only (the light comes from the Sun lamp)
sv=(sd.x*math.cos(math.radians(SUNEL)),sd.y*math.cos(math.radians(SUNEL)),math.sin(math.radians(SUNEL)))
dt=node('VectorMath',operation='DOT_PRODUCT');put(dt,0,co.outputs['Generated']);dt.inputs[1].default_value=sv;dv=sat(dt.outputs['Value'])
gl=add(add(mul(fn('POWER',dv,14),.55),mul(fn('POWER',dv,220),1.6)),mul(ramp(dv,.99988,.99994),30))
gc=node('MixRGB',blend_type='ADD');put(gc,0,mul(node('LightPath').outputs['Is Camera Ray'],1));put(gc,1,hz.outputs[0])
gm2=node('MixRGB',blend_type='MULTIPLY');put(gm2,0,1);put(gm2,1,(1,.70,.34));put(gm2,2,gl);put(gc,2,gm2.outputs[0])
bg=node('Background');put(bg,0,gc.outputs[0]);put(bg,1,SKYS);put(node('OutputWorld'),0,bg.outputs[0])
sl=D.lights.new('Sun','SUN');sl.energy=SUNP;sl.color=(1,.60,.30);sl.angle=math.radians(.9);so=D.objects.new('Sun',sl);LAND.objects.link(so)
e=math.radians(SUNEL);so.rotation_euler=Vector((sd.x*math.cos(e),sd.y*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler()
def light(name,loc,target,w,h,power,col,gloss=True):
 l=D.lights.new(name,'AREA');l.shape='RECTANGLE';l.color=col;l.energy=power;l.size=w;l.size_y=h;o=D.objects.new(name,l);LAND.objects.link(o);o.location=loc
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=gloss;return o
light('Reflector',(8.5,-3.5,3.2),(.6,0,.5),5,3,FILL,(1,.80,.56))
light('Reflector nose',(-1.5,-9.5,2.6),(0,-2,.4),4,2.4,FILL*.55,(1,.82,.60))
c=s.camera;c.data.clip_end=20000;c.data.dof.aperture_fstop=float(os.getenv('FST','3.2'))
c.data.lens=float(os.getenv('LENS','44'));c.location.z=float(os.getenv('CZ','1.2'));c.data.shift_y=float(os.getenv('SHY','.075'));c.data.shift_x=float(os.getenv('SHX','.01'))
ng=D.node_groups.new('Lens glow','CompositorNodeTree');ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=ng.nodes.new('CompositorNodeRLayers');gn=ng.nodes.new('CompositorNodeGlare');go_=ng.nodes.new('NodeGroupOutput')
for k_,v_ in (('Type','Bloom'),('Quality','High'),('Threshold',1.4),('Strength',.22),('Size',.75)):
 if k_ in gn.inputs:gn.inputs[k_].default_value=v_
ng.links.new(rl.outputs['Image'],gn.inputs['Image']);ng.links.new(gn.outputs['Image'],go_.inputs[0]);s.compositing_node_group=ng;s.render.use_compositing=True
s['Dust']=1.25
s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=float(os.getenv('EXP','.45'))
s.cycles.max_bounces=8;s.cycles.transparent_max_bounces=16;s.cycles.sample_clamp_indirect=5;s.render.use_persistent_data=False
s.render.filepath='//render.png'
b.ops.object.select_all(action='DESELECT');b.context.preferences.filepaths.save_version=0
if not os.getenv('DRY'):
 for i in D.images:
  if i.source=='FILE' and not i.packed_file and i.users and i.has_data or (i.source=='FILE' and i.users and not i.packed_file):i.pack()
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Camaro_v8.blend'),compress=True)
