# Lifts the shared helpers (meshes, yarn material, lights) out of the stocking scene into kit.py,
# so that the gnomes use the same ones without rendering any stockings.
s=open('scene.py').read(); cut=lambda a,b:s[s.index(a):s.index(b)]
open('kit.py','w').write("import bpy,numpy as np,math,os\nfrom mathutils import noise,Vector\nsc=bpy.context.scene\n"
    +cut("rng=np.random","def stocking")+cut("def slab","slab(1.9,27.7,0,1.6,-7.15")+cut("def area","W=(1"))
