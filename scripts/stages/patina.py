# v7: aged single-stage paint. Runs on Camaro_v6.blend.
# The sun takes the gloss off mostly on horizontal panels and the paint turns chalky; layers are uncovered
# along the contours of one mask (paint - thinned paint - primer - rust). Masks: ambientCG, CC0.
import os,bpy as b,math
D=b.data;s=b.context.scene
assert os.path.basename(D.filepath)=='Camaro_v6.blend'
exec('\n'.join(l for l in open('scripts/realism.py').read().split('\ndef paint(m):')[0].splitlines() if not l.startswith('assert')))
T='textures/'
def I(f,size,off=(0,0,0),color=False):
 im=D.images.load(os.path.abspath(T+f),check_existing=True)
 if not color:im.colorspace_settings.name='Non-Color'
 if not im.packed_file:im.pack()
 a=node('VectorMath',operation='ADD');put(a,0,mult(pos,(1/size,)*3));put(a,1,off)
 n=node('TexImage',projection='BOX',projection_blend=.22);n.image=im;put(n,0,a.outputs[0]);return n.outputs[0]
def paint(m):
 img=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'Bee_Paint' in n.image.name)
 m.node_tree.animation_data_clear();start(m,(.6,.33,.02),.6);axes()
 tex=node('TexImage');tex.image=img;stripe=tag(ramp(tex.outputs[0],.065,.205),'Original stripe UV')
 nz=node('SeparateXYZ');put(nz,0,node('NewGeometry').outputs['Normal']);up=tag(ramp(nz.outputs[2],.30,.93),'Sun exposure')
 cloud=N(1.6,6);mid=N(8,6);fine=N(70,5);grit=N(330,2)
 side=ramp(ab(x),.70,.85);right=ramp(x,-.1,.1)
 hair=I('Scratches003_2K-JPG_Opacity.jpg',.85);stains=I('SurfaceImperfections001_2K-JPG_Opacity.jpg',.95,(.3,.1,.2))
 streaks=I('SurfaceImperfections003_2K-JPG_Opacity.jpg',.80,(.1,.4,.18));nicks=I('SurfaceImperfections013_2K-JPG_Opacity.jpg',.70,(.6,.2,.4))
 chipmask=I('PaintedMetal002_2K-JPG_Metalness.jpg',1.25,(.17,.42,.08));thin=I('PaintedMetal002_2K-JPG_Opacity.jpg',1.25,(.17,.42,.08))
 fade=knob('04 | Oxidation',1);k=knob('02 | Abrasion',1);dusty=knob('01 | Road dust',1.0)
 smear=N(13,7,mult(pos,(1,.38,2.1)));flake=N(48,6,mult(pos,(1,.6,1.3)));crumble=add(mul(smear,.55),mul(flake,.45))
 def g(a,u,w):return fn('POWER',ab(mul(sub(a,u),1/w)),2)
 def rub(u,v,w,h,amount):return mul(mul(side,amount),fn('EXPONENT',mul(-1,add(g(y,u,w),g(z,v,h)))))
 def top(u,v,w,h,amount):return mul(mul(ramp(z,.60,.68),amount),fn('EXPONENT',mul(-1,add(g(x,u,w),g(y,v,h)))))
 # placed damage: bonnet smear, wheel arch lip, dent above the headlight, sills, quarter panel
 field=maxx(rub(-1.30,.655,.26,.030,1.08),rub(-1.62,.62,.10,.05,.80),rub(-.92,.60,.09,.08,.72),rub(-.60,.24,.13,.16,.90),rub(.02,.567,.42,.012,1.02),rub(.40,.70,.13,.035,.74),rub(.15,.185,.90,.040,.95),rub(1.36,.62,.27,.032,.92),rub(-1.84,.28,.14,.11,.84),rub(2.25,.42,.10,.10,.75),
  top(.56,-1.14,.055,.27,1.15),top(.71,-1.90,.05,.055,.95),top(-.62,-1.80,.09,.05,.92),top(-.25,-1.98,.20,.03,.75),top(.30,.05,.40,.035,.80),top(.45,.55,.20,.25,.55),top(-.40,.70,.25,.20,.62),top(.60,2.2,.16,.22,.66))
 field=tag(field,'Damage zones')
 edge=tag(mul(sat(add(mul(field,.85),add(mul(.30,ramp(z,.45,.15)),mul(.14,up)))),chipmask),'Photo chips')
 M=tag(maxx(mul(ramp(field,.08,.28),add(mul(field,.46),crumble)),mul(.96,ramp(edge,.10,.45)),mul(.93,ramp(add(nicks,mul(.4,field)),.60,.82))),'Layer mask')
 M=mul(M,add(.55,mul(.45,k)))
 bald=tag(ramp(M,.665,.76),'Thinned paint');lost=tag(ramp(M,.775,.80),'Primer');deep=tag(ramp(M,.835,.885),'Rusted steel')
 scar=sub(1,add(g(y,1.93,.25),g(z,.56,.15)))
 filler=tag(mul(mul(side,sat(k)),ramp(add(scar,add(mul(sub(mid,.5),2.2),mul(sub(fine,.5),1.3))),.0,.30)),'Sanded quarter panel')
 # chalking: strong on top, weaker on the sides, blotchy
 chalk=tag(sat(mul(fade,mul(add(.30,mul(.62,up)),add(.52,add(mul(mul(.62,add(.35,mul(.65,up))),ramp(stains,.03,.42)),mul(.55,ramp(cloud,.38,.66))))))),'Chalky oxidation')
 yellow=mix((.47,.200,.0015),(.63,.295,.003),ramp(cloud,.25,.75))
 yellow=mix(yellow,(.40,.175,.010),mul(.45,ramp(mid,.50,.74)))
 yellow=mix(yellow,(.60,.345,.042),mul(.62,chalk))
 yellow=mix(yellow,(.66,.44,.12),mul(.26,ramp(thin,.05,.26)))
 black=mix((.010,.010,.011),(.066,.064,.060),sat(mul(chalk,add(.55,ramp(mid,.4,.7)))))
 black=mix(black,(.15,.11,.045),mul(.45,ramp(thin,.10,.32)))
 base=mix(black,yellow,stripe)
 burn=tag(mul(ramp(field,.10,.85),ramp(smear,.34,.66)),'Stained halo')
 base=mix(base,mix(base,(.045,.022,.010),.80),burn)
 base=mix(base,mix((.36,.24,.12),(.26,.13,.05),fine),mul(.80,bald))
 primer=mix((.055,.040,.032),(.135,.100,.078),mid)
 base=mix(base,mix((.21,.145,.115),(.34,.235,.185),ramp(add(mul(.6,mid),mul(.4,fine)),.35,.65)),mul(.94,filler))
 base=mix(base,primer,lost)
 rust=node('MixRGB',blend_type='MULTIPLY');put(rust,0,1);put(rust,1,mix((.060,.020,.008),(.185,.060,.018),ramp(N(38,6),.35,.65)));put(rust,2,add(.35,mul(.95,flake)))
 base=mix(base,rust.outputs[0],deep)
 base=mix(base,(.36,.29,.19),mul(.45,mul(ramp(hair,.12,.45),sub(1,lost))))
 # dirt: seams, streaks, dust
 low=ramp(add(z,mul(sub(cloud,.5),.25)),.52,.10)
 arc=maxx(sub(1,add(g(y,-.88,.25),g(z,.24,.25))),sub(1,add(g(y,1.95,.28),g(z,.30,.21))))
 splash=mul(side,ramp(add(arc,mul(sub(mid,.5),2)),0,1.1));cav=ramp(cavity(),.12,.75)
 run=tag(mul(side,mul(ramp(streaks,.10,.34),ramp(z,.92,.30))),'Rain streaks')
 dirt=tag(sat(mul(dusty,add(mul(low,mul(.62,add(.45,mid))),add(mul(splash,.50),add(mul(cav,.85),mul(.62,run)))))),'Dust coverage')
 dust=mix((.040,.026,.016),(.185,.125,.068),N(26,5))
 base=mix(base,dust,mul(.80,dirt))
 dots=tag(mul(ramp(sub(add(mul(.35,dirt),mul(.32,fine)),V(150)),.02,.09),side),'Dried spray');base=mix(base,dust,mul(.75,dots))
 dry=mul(up,mul(.17,ramp(stains,.10,.40)));base=mix(base,(.30,.225,.14),dry)
 put(bs,0,base);put(bs,'Metallic',0)
 bad=maxx(lost,deep,filler,dirt,dots,mul(.8,bald))
 put(bs,'Roughness',sat(add(add(.40,mul(.22,chalk)),add(mul(.10,ramp(stains,.05,.4)),add(mul(.05,mid),mul(.22,bad))))))
 put(bs,'Specular IOR Level',sub(.46,mul(.20,maxx(chalk,bad))))
 # leftover gloss only where sun and dirt spared the paint
 put(bs,'Coat Weight',mul(knob('03 | Aged clearcoat',.16),mul(sub(1,bad),sub(1,mul(.9,chalk)))))
 put(bs,'Coat IOR',1.45);put(bs,'Coat Roughness',sat(add(.20,add(mul(.18,mid),mul(.35,chalk)))))
 wavy=tag(relief(N(3.1,2),.0042,.32),'Dents and old bodywork');put(bs,'Coat Normal',wavy)
 h=sub(add(mul(.35,mul(deep,flake)),add(mul(.18,mul(grit,maxx(chalk,dirt))),mul(.25,dirt))),add(mul(.85,lost),add(mul(.25,bald),mul(.35,ramp(hair,.10,.5)))))
 put(bs,'Normal',relief(h,.00075,.85,wavy));finish()
 for l,key in [('01 | Road dust','Dust'),('02 | Abrasion','Wear'),('03 | Aged clearcoat','Clearcoat'),('04 | Oxidation','Fade')]:drive(m.node_tree,l,key)
s['Dust']=1.0;s['Clearcoat']=.16;s['Fade']=1.0
s.id_properties_ui('Dust').update(default=1.0);s.id_properties_ui('Clearcoat').update(default=.16)
s.id_properties_ui('Fade').update(min=0.,max=1.6,default=1.,description='Sun damage: chalky, faded, matte paint')
for m in list(D.materials):
 if m.name.startswith('Bee_Yellow'):paint(m)
# wheels and chrome as old as the paint
for name,film,col in [('Carmetal',.62,(.34,.33,.31)),('chrome',.30,None),('chrome.001',.30,None),('chrome.002',.30,None),('Nickel',.35,None)]:
 m=D.materials.get(name)
 if not m:continue
 nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');pos=node('NewGeometry').outputs['Position'];axes()
 d=tag(mul(film,ramp(add(N(7,6),mul(.35,N(90,4))),.42,.80)),'Dry dust film')
 def old(k):
  so=bs.inputs[k]
  return so.links[0].from_socket if so.links else (tuple(so.default_value)[:3] if so.type=='RGBA' else so.default_value)
 c0,r0,m0=old('Base Color'),old('Roughness'),old('Metallic')
 if col:c0=mix(c0,(0,0,0),.45)
 put(bs,'Base Color',mix(c0,(.085,.062,.040) if col else (.165,.125,.085),d));put(bs,'Roughness',sat(add(r0,add(.05,mul(.45,d)))));put(bs,'Metallic',mul(m0,sub(1,d)))
 finish()
s.render.filepath='//renders/Camaro_v7.png'
b.context.preferences.filepaths.save_version=0
if not os.getenv('DRY'):b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Camaro_v7.blend'),compress=True)
