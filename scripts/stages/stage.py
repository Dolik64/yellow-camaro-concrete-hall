for o in s.objects:
 if o.type=='LIGHT' or o.name=='Cyclorama':o.hide_render=True;o.hide_set(True)
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.036,.051,.081,1)
start(D.materials['Tarmac'],(.05,.05,.05),.66);axes()
aggregate=N(164,3);dust=N(3,6);crush=N(680,2)
puddle=tag(ramp(add(N(.83,6),mul(aggregate,.149)),.552,.68),'Wet tarmac')
rock=mix((.009,.011,.014),(.054,.058,.061),ramp(add(aggregate,mul(.28,dust)),.42,.88))
stripe=mul(ramp(ab(sub(add(x,mul(.23,y)),1.54)),.046,.044),ramp(add(dust,mul(crush,.74)),.78,1.01))
put(bs,0,mix(mix(rock,(.26,.196,.091),stripe),(.009,.011,.013),mul(.71,puddle)))
put(bs,'Roughness',sub(add(.52,mul(.28,aggregate)),mul(.53,puddle)))
put(bs,'Coat Weight',mul(.3,puddle));put(bs,'Coat Roughness',add(.079,mul(.17,dust)))
put(bs,'Normal',relief(add(mul(add(aggregate,mul(.6,crush)),sub(1,mul(.91,puddle))),mul(.51,dust)),.0035,.76));finish()
def material(name,col):
 m=D.materials.new(name);m.use_nodes=True;start(m,col,.75);return m
wall=material('Board formed concrete',(.09,.09,.09));axes()
stains=N(2,5,mult(pos,(3,3,.32)));grain=N(89)
put(bs,0,mix((.016,.021,.027),(.066,.081,.087),mul(N(.8,5),stains)));bump(add(grain,stains),.005,.68);finish()
def block(name,loc,dim,mat):
 b.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=(0,0,.736))
 o=b.context.object;o.name=name;o.data.materials.append(mat)
 for v in o.data.vertices:
  for i in range(3):v.co[i]*=dim[i]
 mod=o.modifiers.new('Edges','BEVEL');mod.width=.014;mod.segments=3
def at(u,d,z):return (.741*u-.671*d,.671*u+.741*d,z)
for i in range(-6,7):
 block('Concrete panel',at(2.4*i,6.1,2.4),(2.393,.3,5),wall)
 if i%2==0:block('Pier',at(2.4*i+.71,5.51,2.4),(.58,.93,5),wall)
block('Kerb',at(0,5.77,.013),(29,.38,.2),wall)
def light(name,loc,target,w,h,power,col):
 l=D.lights.new(name,'AREA');l.shape='RECTANGLE';l.color=col;l.energy=power;l.size=w;l.size_y=h
 o=D.objects.new(name,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light('Canopy | silk',(1.2,-2.1,5.1),(0,-.8,.4),4.6,2.1,395,(1,.86,.68))
light('Sky | edge',(-3.9,.45,2.1),(0,.3,.76),4,.49,340,(.44,.68,1))
light('Sunset | rear',(1.8,4,2.1),(0,1,.84),2.1,.38,188,(1,.47,.165))
light('Strip | doors',(4,.15,2.6),(0,.4,.65),4,.38,103,(.71,.86,1))
light('Nose | bounce',(.35,-4.8,1.33),(0,-1.7,.32),2.6,1.3,96,(1,.81,.6))
light('Wall wash',at(-3,4,3.2),at(-2,6,1.55),3,.8,83,(.36,.63,1))
light('Wall wash amber',at(3,4,2.9),at(3,6,1.4),2,.5,28,(1,.51,.21))
c=s.camera;c.location=(6.55,-7.3,1.43);c.rotation_euler=(Vector((0,.055,.557))-c.location).to_track_quat('-Z','Y').to_euler()
c.data.lens=59;c.data.dof.use_dof=True;c.data.dof.focus_distance=9.18;c.data.dof.aperture_fstop=3.5
b.ops.object.select_all(action='DESELECT')
D.objects['Sky | edge'].visible_glossy=False
light('Roofline | cool',(-2.2,3.8,3.65),(0,.2,1.05),3.7,.35,425,(.5,.72,1))
light('Wheel | bounced',(4.9,-1.7,.74),(.89,-.85,.45),3.4,1.15,78,(.87,.92,1))
D.objects['Wheel | bounced'].visible_glossy=False
light('Bonnet | silk',(-3.55,-1.15,3.7),(0,-1.45,.38),2.6,.6,105,(.8,.89,1))
# Shallow form tie recesses
tie=material('Tie holes',(.008,.009,.011))
for i in range(-3,4):
 for dx in [-.93,.93]:
  for height in [.41,1.59,2.77]:
   b.ops.mesh.primitive_cylinder_add(vertices=24,radius=.022,depth=.006,location=at(i*2.4+dx,5.95,height),rotation=(math.pi/2,0,.736))
   o=b.context.object;o.name='Form tie';o.data.materials.append(tie)
b.ops.object.select_all(action='DESELECT')
