# v5: paint, damage, tyres, ground and daylight. Runs on Camaro_v4.blend.
import os,bpy as b,math
from mathutils import Vector,Matrix
D=b.data;s=b.context.scene
assert os.path.basename(D.filepath)=='Camaro_v4.blend'
src=open('scripts/look.py').read().split("def paint(m):")[0]
exec('\n'.join(l for l in src.splitlines() if not l.startswith('assert')))
HDRI=os.getenv('HDRI','courtyard');ROT=float(os.getenv('ROT','0'));SKY=float(os.getenv('SKY','1'))
def drive(nt,label,key):
 so=next(n for n in nt.nodes if n.label==label).outputs[0]
 dr=so.driver_add('default_value').driver;dr.type='AVERAGE'
 v=dr.variables.new();v.type='SINGLE_PROP';v.name='setting'
 t=v.targets[0];t.id_type='SCENE';t.id=s;t.data_path='["'+key+'"]'
def V(k,v=None,feature='F1',out=0):
 n=node('TexVoronoi',feature=feature);put(n,'Vector',pos if v is None else v);put(n,'Scale',k);return n.outputs[out]
def edges(radius):
 # bent bevel normal = panel edge
 bv=node('Bevel');bv.samples=6;put(bv,'Radius',radius)
 d=node('VectorMath',operation='DOT_PRODUCT');put(d,0,bv.outputs[0]);put(d,1,node('NewGeometry').outputs['Normal'])
 return tag(sub(1,d.outputs['Value']),'Panel edges')
def paint(m):
 img=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'Bee_Paint' in n.image.name)
 m.node_tree.animation_data_clear()
 start(m,(.6,.33,.02),.4);axes()
 tex=node('TexImage');tex.image=img
 stripe=tag(ramp(tex.outputs[0],.065,.205),'Original stripe UV')
 nz=node('SeparateXYZ');put(nz,0,node('NewGeometry').outputs['Normal']);up=ramp(nz.outputs[2],.35,.95)
 cloud=N(1.7,6);mid=N(9,6);fine=N(70,5);grit=N(330,2);peel=N(520,2)
 run=N(15,4,mult(pos,(3,4,.27)))
 side=ramp(ab(x),.72,.87)
 def scar(u,v,w,h):
  return sub(1,add(fn('POWER',ab(mul(sub(y,u),1/w)),2),fn('POWER',ab(mul(sub(z,v),1/h)),2)))
 rag=add(mul(sub(mid,.5),2.6),mul(sub(fine,.5),1.5))
 smear=N(13,7,mult(pos,(1,.38,2.1)));flake=N(48,6,mult(pos,(1,.6,1.3)))
 # damage density falls off from the centre, noise decides where paint is really gone
 crumble=add(mul(smear,.62),mul(flake,.38))
 # sanded filler on the quarter panel
 filler=tag(mul(side,ramp(add(scar(1.93,.56,.25,.15),mul(rag,.85)),.02,.20)),'Sanded quarter panel')
 def rub(u,v,w,h,amount):
  return mul(amount,fn('EXPONENT',mul(-1,add(fn('POWER',ab(mul(sub(y,u),1/w)),2),fn('POWER',ab(mul(sub(z,v),1/h)),2)))))
 field=maxx(rub(-1.66,.665,.10,.035,.86),rub(-1.25,.660,.24,.022,1.0),rub(-.93,.61,.09,.07,.74),rub(-.60,.24,.13,.17,.92),rub(-.37,.55,.022,.20,.95),rub(.02,.567,.40,.010,1.05),rub(.40,.70,.12,.03,.72),rub(.15,.185,.85,.032,.90),rub(1.36,.63,.24,.03,.82),rub(-1.84,.30,.13,.11,.80),rub(.84,.45,.02,.25,.84))
 field=tag(mul(side,field),'Damage zones')
 scuffs=tag(mul(ramp(field,.10,.30),ramp(add(mul(field,.46),crumble),.775,.815)),'Dark scuffs')
 smudge=tag(mul(ramp(field,.15,.95),ramp(smear,.36,.70)),'Rubbed dirt around damage')
 # hairline scratches along the body
 hair=mul(ramp(N(34,3,mult(pos,(9,.35,15))),.665,.69),ramp(mid,.46,.62))
 hair=tag(mul(.75,hair),'Hairline scratches')
 e=edges(.011)
 rim=tag(ramp(add(mul(e,5),mul(sub(crumble,.5),2.2)),.42,.62),'Worn panel edges')
 top=tag(mul(up,ramp(add(N(5,6),mul(sub(fine,.5),.55)),.655,.72)),'Sun baked patches')
 pin=tag(ramp(add(fine,mul(sub(mid,.5),.5)),.725,.75),'Stone chips')
 k=knob('02 | Abrasion',1)
 lost=tag(sat(mul(k,maxx(scuffs,rim,pin,mul(.65,top)))),'Lost paint')
 filler=mul(filler,sat(k))
 wear=maxx(lost,filler)
 low=ramp(add(z,mul(sub(cloud,.5),.25)),.50,.12)
 arc=maxx(scar(-.88,.24,.25,.25),scar(1.95,.30,.28,.21))
 splash=mul(side,ramp(add(arc,mul(rag,.7)),.0,1.1))
 cav=ramp(cavity(),.18,.85)
 dirt=tag(sat(mul(knob('01 | Road dust',1.18),add(mul(low,mul(.75,add(.45,mid))),add(mul(splash,.62),mul(cav,.62))))),'Dust coverage')
 # chrome yellow with slight fading, black stripes bleached to grey
 yellow=mix((.56,.245,.0015),(.72,.345,.003),ramp(cloud,.25,.75))
 yellow=mix(yellow,(.66,.36,.025),mul(.30,mul(up,ramp(mid,.45,.75))))
 black=mix((.006,.006,.007),(.034,.034,.036),mul(up,ramp(mid,.38,.72)))
 base=mix(black,yellow,stripe)
 under=mix((.012,.010,.009),(.060,.050,.043),fine)
 rusty=mix((.05,.014,.005),(.16,.052,.014),grit)
 base=mix(base,mix(base,(.035,.026,.017),.72),smudge)
 base=mix(base,mix(base,under,.55),hair)
 base=mix(base,mix(under,rusty,ramp(N(13,5),.55,.66)),lost)
 base=mix(base,mix((.19,.135,.105),(.33,.215,.165),ramp(mid,.3,.7)),mul(filler,ramp(add(fine,mul(.3,mid)),.42,.52)))
 dust=mix((.050,.033,.020),(.21,.145,.080),N(26,5))
 base=mix(base,dust,mul(.80,mul(dirt,add(.40,mul(.6,run)))))
 streak=tag(mul(ramp(run,.60,.78),mul(side,ramp(z,.80,.30))),'Rain streaks')
 base=mix(base,(.10,.060,.026),mul(.45,streak))
 dots=tag(mul(ramp(sub(add(mul(.35,dirt),mul(.32,fine)),V(150)),.02,.09),side),'Dried spray')
 base=mix(base,dust,mul(.75,dots))
 put(bs,0,base)
 film=mul(up,mul(.16,ramp(mid,.40,.72)))
 bad=maxx(wear,mul(.9,dirt),dots,mul(.6,smudge))
 put(bs,'Roughness',sat(add(add(.33,mul(.10,mid)),mul(bad,.33))))
 put(bs,'Specular IOR Level',.5)
 # clean clearcoat keeps a sharp reflection, dust and scuffs kill it
 put(bs,'Coat Weight',mul(ramp(knob('03 | Aged clearcoat',.62),0,.62),sub(1,bad)))
 put(bs,'Coat IOR',1.5)
 put(bs,'Coat Roughness',sat(add(add(.035,mul(.07,ramp(mid,.35,.75))),add(mul(film,.75),mul(.25,hair)))))
 wavy=tag(relief(N(3.1,2),.0042,.30),'Dents and old bodywork')
 micro=tag(relief(peel,.00006,.35,wavy),'Orange peel')
 put(bs,'Coat Normal',micro)
 put(bs,'Normal',relief(sub(mul(mul(grit,dirt),.6),wear),.0005,.7,wavy))
 finish()
 for label,key in [('01 | Road dust','Dust'),('02 | Abrasion','Wear'),('03 | Aged clearcoat','Clearcoat')]:drive(m.node_tree,label,key)
s['Clearcoat']=.62
for m in list(D.materials):
 name=m.name
 if name.startswith('Bee_Yellow'):paint(m)
 elif name in ('tire','Sidewall lettering'):
  start(m,(.02,.02,.02),.6);axes()
  letter=name!='tire'
  hub=add(mul(ramp(y,-.1,.1),2*1.3715),.052-1.3715)
  radius=fn('SQRT',add(fn('POWER',sub(y,hub),2),fn('POWER',sub(z,.245),2)))
  worn=N(23,5);sand=N(150,3)
  film=tag(mul(ramp(add(worn,mul(.35,sand)),.50,.95),add(.20,mul(.40,ramp(radius,.27,.335)))),'Road film')
  put(bs,0,mix((.50,.47,.40) if letter else (.0135,.0135,.014),(.085,.066,.047),mul(film,.9 if not letter else 1.2)))
  put(bs,'Roughness',add(.50,mul(.30,film)))
  bump(add(mul(.6,N(420,2)),mul(sand,film)),.0004,.45);finish()
 elif name.startswith('chrome') or name=='Nickel':
  start(m,(.62,.61,.60),.1,1);axes()
  pits=N(240,3);spots=N(13,6)
  g=tag(sat(add(mul(.75,ramp(cavity(),.25,.9)),mul(.85,ramp(add(spots,mul(.40,pits)),.80,.93)))),'Pitting and grime')
  haze=tag(mul(.42,ramp(N(4,6),.30,.62)),'Oxide haze')
  put(bs,0,mix(mix((.66,.65,.64),(.42,.41,.39),haze),(.050,.034,.022),g));put(bs,'Metallic',sub(sub(1,haze),mul(.55,g)))
  put(bs,'Roughness',sat(add(add(.09,mul(.16,ramp(N(18,4,mult(pos,(1,.6,12))),.4,.75))),mul(.5,g))))
  bump(add(mul(N(5,2),3),mul(pits,g)),.0004,.25);finish()
 elif name=='Pressed glass':
  start(m,(.93,.96,.97),.03);axes()
  put(bs,'Transmission Weight',1);put(bs,'IOR',1.5)
  put(bs,'Roughness',add(.02,mul(.14,ramp(add(N(9,5),mul(.3,N(160))),.62,.85))))
  bump(add(ab(fn('SINE',mul(x,520))),mul(.35,ab(fn('SINE',mul(z,197))))),.0006,.45);finish()
# larger tyre lettering, spaced by real glyph widths
groups={}
for o in s.objects:
 if o.type=='FONT' and o.name.startswith('Letter'):
  o.data.offset=.0006
  w=o.matrix_world.copy();p=w.translation;rear=p.y>0;sd=1 if p.x>0 else -1
  c=Vector((p.x,1.4236 if rear else -1.3195,.2585 if rear else .232));d=p-c
  a=math.atan2(sd*d.y,d.z);low=abs(a)>1.5;a=a%math.tau if low else a
  groups.setdefault((sd,rear,low),[]).append((a,o,w,c,d.yz.length))
b.context.view_layer.update()
for (sd,rear,low),ls in groups.items():
 ls.sort(key=lambda q:q[0]);k=1.42
 wd=[(max(v[0] for v in o.bound_box)-min(v[0] for v in o.bound_box))*w.to_scale().x*k for a,o,w,c,r in ls]
 mid=[(max(v[0] for v in o.bound_box)+min(v[0] for v in o.bound_box))/2*w.to_scale().x*k for a,o,w,c,r in ls]
 gaps=[.0062+(.017 if not low and i==6 else 0) for i in range(len(ls))];gaps[0]=0
 cur=-(sum(wd)+sum(gaps))/2
 for (a,o,w,c,r),ww,g,mm in zip(ls,wd,gaps,mid):
  cur+=g;new=(math.pi if low else 0)+(cur+ww/2-mm)/r;cur+=ww
  o.matrix_world=Matrix.Translation(c)@Matrix.Rotation(-sd*(new-a),4,'X')@Matrix.Translation(-c)@w@Matrix.Scale(k,4)
# asphalt
m=D.materials['Tarmac'];m.node_tree.animation_data_clear();start(m,(.05,.05,.05),.7);axes()
flat=mult(pos,(1,1,0))
stone=V(150,flat);tone=V(150,flat,out=1);sp=node('SeparateColor');put(sp,0,tone);shade=sp.outputs[0]
big=N(.55,7,flat);mid=N(3.2,7,flat);small=N(40,4,flat)
rock=mix((.012,.012,.013),(.105,.100,.093),mul(fn('POWER',shade,2.6),1.0))
rock=mix(rock,(.010,.010,.011),ramp(stone,.45,.75))
rock=mix(rock,(.050,.046,.041),mul(.45,ramp(add(mid,mul(.3,small)),.55,.85)))
oil=tag(mul(ramp(add(mid,mul(.5,big)),.86,1.0),.7),'Oil stains');rock=mix(rock,(.007,.0065,.006),oil)
crack=V(.9,node('VectorMath',operation='ADD').outputs[0],'DISTANCE_TO_EDGE')
va=crack.node.inputs['Vector'].links[0].from_node;put(va,0,flat);wob=node('TexNoise');put(wob,0,flat);put(wob,'Scale',5);put(wob,'Detail',5);put(va,1,mult(wob.outputs[1],(.22,.22,0)))
crack=tag(mul(sub(1,ramp(crack,.003,.009)),ramp(big,.50,.58)),'Cracks')
line=mul(ramp(ab(sub(add(x,mul(.23,y)),1.54)),.052,.049),ramp(add(mid,mul(small,.55)),.70,.86))
rock=mix(rock,(.33,.225,.055),mul(.85,mul(line,sub(1,ramp(stone,.5,.8)))))
rock=mix(rock,(.004,.004,.004),crack)
wet=knob('Wet tarmac',1)
puddle=tag(mul(wet,ramp(add(big,add(mul(.16,mid),mul(.04,small))),.655,.685)),'Water coverage')
damp=tag(mul(wet,ramp(add(big,mul(.20,mid)),.555,.68)),'Damp halo')
put(bs,0,mix(rock,(.004,.004,.0045),mul(.62,damp)))
put(bs,'Roughness',sat(sub(add(.62,mul(.2,small)),add(mul(.28,damp),mul(.52,puddle)))))
put(bs,'Coat Weight',puddle);put(bs,'Coat Roughness',.015);put(bs,'Coat IOR',1.33)
h=sub(sub(add(mul(.35,sub(1,stone)),mul(.5,small)),mul(2.0,crack)),0)
put(bs,'Normal',relief(mul(h,sub(1,puddle)),.0045,.75));finish();drive(m.node_tree,'Wet tarmac','Wetness')
# concrete
m=D.materials['Board formed concrete'];start(m,(.1,.1,.1),.8);axes()
runs=N(2.2,6,mult(pos,(3.5,3.5,.22)));blot=N(1.1,7);pores=V(70);gr=N(60,4)
c=mix((.060,.060,.060),(.175,.170,.160),ramp(add(mul(.6,blot),mul(.4,gr)),.35,.68))
c=mix(c,(.028,.027,.026),mul(.65,ramp(runs,.50,.72)))
c=mix(c,(.030,.026,.022),mul(.8,ramp(add(z,mul(.6,blot)),.75,.25)))
put(bs,0,c);put(bs,'Roughness',add(.68,mul(.2,gr)))
bump(add(mul(.5,gr),add(ramp(pores,.0,.16),mul(1.2,blot))),.004,.6);finish()
for name,col in [('Carmetal',(.42,.41,.395)),('Oxidised steel',(.17,.158,.14))]:
 m=D.materials[name];start(m,col,.3,1);axes()
 g=tag(sat(add(mul(.85,ramp(cavity(),.2,.85)),mul(.45,ramp(N(15,6),.48,.75)))),'Brake dust')
 put(bs,0,mix(col,(.030,.024,.019),g));put(bs,'Metallic',sub(1,mul(.9,g)));put(bs,'Roughness',add(.24,mul(.45,g)))
 bump(N(300,3),.0002,.3);finish()
# daylight from the open side of the hall and ceiling tubes
for o in list(s.objects):
 if o.type=='LIGHT':D.objects.remove(o,do_unlink=True)
def at(u,d,z):return (.741*u-.671*d,.671*u+.741*d,z)
exec("def block"+open('scripts/stage.py').read().split("def block")[1].split("def at")[0])
block('Roof slab',at(0,2.4,4.96),(30,8.6,.3),D.materials['Board formed concrete'])
for d in (-1.1,2.9):block('Roof beam',at(0,d,4.66),(30,.32,.42),D.materials['Board formed concrete'])
def light(name,loc,target,w,h,power,col):
 l=D.lights.new(name,'AREA');l.shape='RECTANGLE';l.color=col;l.energy=power;l.size=w;l.size_y=h
 o=D.objects.new(name,l);s.collection.objects.link(o);o.location=loc
 d=Vector(target)-o.location;q=d.to_track_quat('-Z','Y')
 if abs(d.normalized().z)>.99:q=Matrix.Rotation(.736,4,'Z').to_quaternion()
 o.rotation_euler=q.to_euler();return o
for d,p in ((-.1,62),(1.7,62),(4.4,38)):
 for u in (-4.2,0,4.2):light('Ceiling tube',at(u,d,4.30),at(u,d,0),2.9,.13,p,(1,.93,.82))
light('Open gate',at(-6.5,-8.5,2.0),at(-.5,-1.5,.5),6.5,1.7,75,(.90,.95,1))
light('Side gate',at(-9.8,-1.9,1.5),at(0,-2,.4),5.5,2.2,190,(.93,.97,1))
# the glass mesh is uneven, tubes would draw zigzags in it
gl=D.collections.new('No ceiling tubes');gl.objects.link(D.objects['Chevrolet_Camaro_Mk2_1974.035'])
for k in ('bee.1037','bee.1040'):gl.objects.link(D.objects[k])
for o in s.objects:
 if o.type=='LIGHT' and o.name.startswith('Ceiling tube'):
  o.light_linking.receiver_collection=gl
for x in gl.collection_objects:x.light_linking.link_state='EXCLUDE'
w=s.world;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear()
bg=node('Background');out=node('OutputWorld');nt.links.new(bg.outputs[0],out.inputs[0])
env=node('TexEnvironment');env.image=D.images.load(os.path.join(b.utils.resource_path('LOCAL'),'datafiles/studiolights/world',HDRI+'.exr'));env.image.pack()
mp=node('Mapping');co=node('TexCoord');put(mp,'Vector',co.outputs['Generated']);mp.inputs['Rotation'].default_value=(0,0,math.radians(ROT));put(env,'Vector',mp.outputs[0])
put(bg,0,env.outputs[0]);bg.inputs[1].default_value=SKY
c=s.camera;c.data.dof.aperture_fstop=4.5
s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=float(os.getenv('EXP','.15'))
s.cycles.samples=256;s.cycles.adaptive_threshold=.012;s.cycles.max_bounces=10;s.cycles.sample_clamp_indirect=6
s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';s.cycles.denoising_prefilter='ACCURATE'
s.render.filepath='//renders/Camaro_v5.png'
b.ops.object.select_all(action='DESELECT')
b.context.preferences.filepaths.save_version=0
if not os.getenv('DRY'):b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Camaro_v5.blend'),compress=True)
