# Physical rings and blades on the stationary front clip
for side in [-1,1]:
 for radius,depth,tube,mat in [(.079,-2.116,.0055,dark),(.075,-2.12,.0024,D.materials['Nickel']),(.084,-2.111,.002,steel)]:
  b.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=12,major_radius=radius,minor_radius=tube,location=(side*.694,-abs(depth),.545),rotation=(math.pi/2,0,0))
  obj=b.context.object;obj.name='Sealed beam | retaining ring';obj.data.materials.append(mat)
  for p in obj.data.polygons:p.use_smooth=True
def blade(name,pos,dim,angle,mat):
 b.ops.mesh.primitive_cube_add(size=1,location=pos)
 o=b.context.object;o.name=name;o.data.materials.append(mat)
 for v in o.data.vertices:
  for i in range(3):v.co[i]*=dim[i]
 o.rotation_euler.z=angle
 be=o.modifiers.new('Rolled edge','BEVEL');be.width=.001;be.segments=3
for side in [-1,1]:
 for k in range(8):
  blade('Grille | vane',(side*.174,-2.237+k*.00695,.436+k*.019),(.36,.009,.0026),side*math.atan(.28),steel)
blade('Grille | spine',(0,-2.262,.51),(.006,.009,.161),0,D.materials['Nickel'])
b.context.object.rotation_euler.x=-.342
