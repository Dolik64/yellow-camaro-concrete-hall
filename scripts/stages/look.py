import os,bpy as b,math
from mathutils import Vector
D=b.data;s=b.context.scene
assert os.path.basename(D.filepath)=='Camaro_v2.blend'
exec(open('scripts/finish.py').read().split('for m in list(D.materials):')[0])
def sat(v):return fn('MINIMUM',1,fn('MAXIMUM',0,v))
def ramp(v,a,c):return sat(mul(sub(v,a),1/(c-a)))
def maxx(a,*ls):
 for v in ls:a=fn('MAXIMUM',a,v)
 return a
def ab(v):return fn('ABSOLUTE',v)
def tag(v,t):v.node.label=t;return v
def vec(a,c,d):
 n=node('CombineXYZ')
 for j,v in enumerate([a,c,d]):put(n,j,v)
 return n.outputs[0]
def mult(v,k):
 n=node('VectorMath',operation='MULTIPLY');put(n,0,v);put(n,1,k);return n.outputs[0]
def N(k,d=3,v=None):
 n=node('TexNoise');put(n,0,pos if v is None else v);put(n,'Scale',k);put(n,'Detail',d);put(n,'Roughness',.658)
 return n.outputs[0]
def axes():
 global x,y,z
 n=node('SeparateXYZ');put(n,0,pos);x,y,z=n.outputs
def relief(h,depth,strength,prev=None):
 n=node('Bump');put(n,'Height',h);put(n,'Distance',depth);put(n,'Strength',strength)
 if prev:put(n,'Normal',prev)
 return n.outputs[0]
def finish():
 layout()
 for n in nt.nodes:
  if n.label:n.use_custom_color=True;n.color=(.22,.31,.16)
def knob(t,v):
 n=node('Value');n.outputs[0].default_value=v;return tag(n.outputs[0],t)
def cavity():
 ao=node('AmbientOcclusion');ao.samples=4;put(ao,'Distance',.085)
 return tag(sub(1,ao.outputs['AO']),'Panel seams and recesses')
def paint(m):
 img=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'Bee_Paint' in n.image.name)
 start(m,(.6,.33,.02),.4);axes()
 tex=node('TexImage');tex.image=img
 stripe=tag(ramp(tex.outputs[0],.065,.205),'Original stripe UV')
 cloud=N(1.75,6);fine=N(96,3);peel=N(620,2);grit=N(310,2)
 run=N(15,4,mult(pos,(3,4,.27)));scuff=N(11,4,mult(pos,(1,.25,17)))
 side=ramp(ab(x),.72,.87);right=ramp(x,-.1,.1)
 def patch(u,v,w,h):
  return add(fn('POWER',ab(mul(sub(y,u),1/w)),3),fn('POWER',ab(mul(sub(z,v),1/h)),2))
 def scar(u,v,w,h):
  return sub(1,patch(u,v,w,h))
 # two distinct quarter panel repairs and skids in the door paint
 bare=maxx(sub(scar(1.94,.557,.258,.151),mul(3,sub(1,right))),sub(scar(1.91,.54,.24,.135),mul(3,right)))
 edge=add(mul(sub(N(11,5),.5),1.35),mul(sub(fine,.5),1.18))
 repair=tag(mul(side,ramp(add(bare,edge),.03,.22)),'Sanded quarter panel')
 scratches=maxx(scar(.04,.57,.60,.006),scar(-.32,.56,.25,.009),scar(-.65,.27,.12,.034),scar(-1.69,.67,.042,.024),scar(.59,.68,.054,.021),scar(-1.18,.629,.17,.009),scar(.21,.196,.86,.021))
 scratches=mul(side,ramp(add(scratches,add(mul(sub(scuff,.56),4.6),mul(sub(grit,.5),2))),.18,.45))
 low=ramp(add(z,mul(sub(cloud,.5),.21)),.53,.08)
 arc=maxx(scar(-.86,.24,.29,.26),scar(1.95,.31,.30,.23))
 splash=mul(side,ramp(add(arc,mul(sub(N(7),.5),3)),.01,.92))
 dirt=tag(sat(mul(knob('01 | Road dust',1.18),add(mul(low,.91),add(mul(splash,.68),mul(cavity(),.79))))),'Dust coverage')
 drops=tag(ramp(add(add(mul(fine,.71),mul(grit,.29)),mul(dirt,.27)),.737,.796),'Dried spray')
 chips=mul(ramp(add(fine,mul(dirt,.14)),.79,.842),ramp(z,.9,.52))
 wear=tag(sat(mul(knob('02 | Abrasion',1),maxx(repair,scratches,chips))),'Primer exposure')
 rust=mul(wear,ramp(add(N(19),mul(fine,.5)),.76,.94))
 base=mix((.007,.006,.005),mix((.49,.206,.003),(.83,.46,.009),ramp(cloud,.18,.79)),stripe)
 base=mix(base,(.39,.24,.075),mul(.24,run))
 primer=mix((.11,.095,.082),(.38,.327,.276),N(29))
 base=mix(base,mix(primer,(.136,.041,.009),rust),wear)
 dust=mix((.036,.022,.012),(.235,.147,.066),mul(N(32),1.25))
 base=mix(base,dust,mul(dirt,add(.46,mul(.48,run))))
 silt=tag(mul(ramp(add(run,mul(.35,fine)),.71,.91),mul(side,ramp(z,.86,.25))),'Rain streaks')
 base=mix(base,(.092,.054,.027),mul(.47,silt))
 base=mix(base,dust,mul(.89,drops))
 speck=mul(ramp(add(mul(.54,fine),mul(.46,grit)),.663,.715),mul(side,ramp(z,.81,.29)))
 base=mix(base,(.19,.124,.065),mul(.85,speck))
 drops=maxx(drops,speck)
 put(bs,0,base);put(bs,'Metallic',mul(.34,mul(wear,sub(1,rust))))
 rough=add(.22,add(mul(.18,cloud),mul(.09,run)))
 damage=maxx(drops,wear,dirt)
 put(bs,'Roughness',add(rough,mul(damage,.38)))
 put(bs,'Coat Weight',mul(knob('03 | Aged clearcoat',.32),sub(1,damage)))
 put(bs,'Coat Roughness',add(.136,add(mul(.126,scuff),mul(.21,dirt))))
 micro=tag(relief(peel,.000084,.27),'Orange peel')
 put(bs,'Coat Normal',micro)
 put(bs,'Normal',relief(sub(add(mul(grit,dirt),drops),wear),.00068,.68,micro))
 finish()
for m in list(D.materials):
 name=m.name
 if name.startswith('Bee_Yellow'):paint(m);continue
 if name=='Pressed glass':
  start(m,(.59,.70,.74),.108);axes()
  put(bs,'Transmission Weight',.95);put(bs,'IOR',1.51)
  ribs=ab(fn('SINE',mul(x,744)));horiz=ab(fn('SINE',mul(z,197)))
  bump(add(ribs,mul(.38,horiz)),.00052,.82);finish()
 elif name in ['tire','Sidewall lettering','undercarriage','RRpbrMatteBlack.001','Seat','interior']:
  start(m,(.02,.02,.02),.58);axes()
  tire=name in ['tire','Sidewall lettering']
  rubber=(.39,.335,.245) if name=='Sidewall lettering' else (.012,.013,.014) if tire else (.009,.008,.006)
  grain=N(490,2);d=N(17,5)
  film=mul(ramp(add(d,mul(N(82),.42)),.49,1.04),.56 if tire else .16)
  if tire:
   radius=fn('SQRT',add(fn('POWER',sub(ab(sub(y,.052)),1.3715),2),fn('POWER',sub(z,.245),2)))
   film=add(mul(film,.8),mul(.29,ramp(radius,.255,.339)))
  put(bs,0,mix(rubber,(.095,.068,.043) if tire else (.084,.055,.03),film))
  put(bs,'Roughness',add(.41,mul(.39,d)))
  bump(add(grain,mul(.44,N(105))),.00047,.5);finish()
 elif name in ['Nickel','Carmetal','chrome','chrome.001','chrome.002','Oxidised steel','Blackened grille','Pipes','intcolorsilver']:
  chrome=name.startswith('chrome') or name=='Nickel'
  col=(.58,.565,.531) if chrome else (.22,.185,.134) if name=='Oxidised steel' else (.045,.046,.048) if name=='Blackened grille' else (.36,.318,.254)
  start(m,col,.25,.96);axes()
  streak=N(22,4,mult(pos,(1,.45,23)));pits=N(286,2)
  grime=tag(sat(add(mul(.7,cavity()),mul(ramp(add(N(14,5),mul(pits,.46)),.66,.97),.55 if chrome else .83))),'Pitting and brake dust')
  put(bs,0,mix(col,(.058,.039,.022),grime));put(bs,'Metallic',sub(.96,mul(.78,grime)))
  put(bs,'Roughness',add(.096 if chrome else .204,add(mul(streak,.181),mul(.45,grime))))
  bump(add(mul(pits,grime),mul(streak,.24)),.00016,.33);finish()
 elif name=='glass':
  start(m,(.72,.834,.841),.055);axes()
  grime=ramp(add(N(8,5),mul(N(180),.39)),.715,.956)
  put(bs,'Transmission Weight',1);put(bs,'IOR',1.47);put(bs,'Roughness',add(.024,mul(grime,.118)))
  tr=node('BsdfTransparent');mixg=node('MixShader')
  put(mixg,0,add(.49,mul(.24,grime)));put(mixg,1,tr.outputs[0]);put(mixg,2,bs.outputs[0]);put(next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0,mixg.outputs[0]);finish()
exec(open('scripts/stage.py').read())
s.render.filepath='//renders/Camaro_v3.png'
s.cycles.samples=64;s.cycles.adaptive_threshold=.018;s.cycles.max_bounces=8
s.view_settings.exposure=-.18
s.render.resolution_percentage=100
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Camaro_v3.blend'),compress=True)
