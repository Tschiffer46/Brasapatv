# Builds the stockings, hangs them on the mantel of the film frame and renders one light at a time.
# 1 unit = 100 film pixels (4K). x = right, z = -down, the camera looks along +y.
import bpy, numpy as np, sys, math
from mathutils import noise
args=dict(a.split('=') for a in sys.argv[1:]); PCT=int(args.get('pct',100)); SPP=int(args.get('spp',96)); ONLY=args.get('light'); OUT=args.get('out','out')
X0,X1,Y0,Y1=130,2830,460,1020                     # the part of the film frame that is rendered
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=5; cy.use_adaptive_sampling=True
sc.render.film_transparent=True; sc.render.resolution_x=X1-X0; sc.render.resolution_y=Y1-Y0; sc.render.resolution_percentage=PCT
sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=(X1-X0)/100; cam.location=((X0+X1)/200,-30,-(Y0+Y1)/200); cam.rotation_euler=(math.pi/2,0,0)
rng=np.random.default_rng(5)
def mesh(name,V,F,UV,mat,smooth=True):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V],[],F); uv=m.uv_layers.new()
    for p in m.polygons:
        p.use_smooth=smooth
        for l in p.loop_indices: uv.data[l].uv=UV[l]
    o=bpy.data.objects.new(name,m); sc.collection.objects.link(o); m.materials.append(mat); return o
def ring(n,e):   # points around a flattened tube, evenly spaced along the yarn; index 0 is at the back
    t=np.linspace(0,2*np.pi,4001); c,s=np.cos(t-np.pi/2-np.pi),np.sin(t-np.pi/2-np.pi)
    x=np.sign(c)*abs(c)**(2/e); y=np.sign(s)*abs(s)**(2/e); d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y*.5)))]; d/=d[-1]
    u=np.linspace(0,1,n+1); return np.interp(u,d,x),np.interp(u,d,y),u
def tube(name,C,T,A0,A1,B,mat,e=2.4,n=96,wob=None,vs=None):
    """C centre line (x,z), T direction; A0/A1 half widths on the left/right side, B half depth."""
    rx,ry,u=ring(n,e); V=[];F=[];UV=[]; m=len(C); vs=np.linspace(0,1,m) if vs is None else vs
    for k in range(m):
        nx,nz=-T[k][1],T[k][0]                        # to the right of the direction of travel, seen from the camera
        for q in range(n+1):
            w=(A1[k] if rx[q]>0 else A0[k])*rx[q]; p=np.array([C[k][0]+nx*w,ry[q]*B[k],C[k][1]+nz*w])
            V.append(p if wob is None else p+wob(p,k/m,u[q]))
    for k in range(m-1):
        for q in range(n):
            a=k*(n+1)+q; F.append((a,a+1,a+n+2,a+n+1)); UV+= [(u[q],1-vs[k]),(u[q+1],1-vs[k]),(u[q+1],1-vs[k+1]),(u[q],1-vs[k+1])]
    return mesh(name,V,F,UV,mat)
def tex(nt,f,data):
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(bpy.path.abspath(f)); t.interpolation='Cubic'
    if data: t.image.colorspace_settings.name='Non-Color'
    return t
import os; TD=os.path.abspath('tex')+'/'
def wool(name,col,hgt,heel=None,depth=.022):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; b=N['Principled BSDF']
    c=tex(nt,TD+col,False); h=tex(nt,TD+hgt,True); out=c.outputs['Color']
    if heel:
        c2=tex(nt,TD+heel,False); at=N.new('ShaderNodeAttribute'); at.attribute_name='patch'; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'
        L.new(at.outputs['Fac'],mx.inputs[0]); L.new(out,mx.inputs[6]); L.new(c2.outputs['Color'],mx.inputs[7]); out=mx.outputs[2]
    L.new(out,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.15
    b.inputs['Sheen Weight'].default_value=.35; b.inputs['Sheen Roughness'].default_value=.5
    bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=depth; bp.inputs['Strength'].default_value=1; L.new(h.outputs['Color'],bp.inputs['Height']); L.new(bp.outputs['Normal'],b.inputs['Normal'])
    tr=N.new('ShaderNodeBsdfTranslucent'); L.new(out,tr.inputs['Color']); mix=N.new('ShaderNodeMixShader'); mix.inputs[0].default_value=.14
    L.new(b.outputs[0],mix.inputs[1]); L.new(tr.outputs[0],mix.inputs[2]); L.new(mix.outputs[0],N['Material Output'].inputs[0]); return m
def plain(name,rgb,rough=.8,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; return m
brass=plain('brass',(.75,.48,.16),.3,1); ribbon=[plain('r',(.45,.02,.03)),plain('g',(.02,.16,.05))]
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def stocking(i,px,py):
    root=bpy.data.objects.new(f's{i}',None); sc.collection.objects.link(root); s=rng.uniform(.97,1.02)
    r=np.random.default_rng(50+i); L1=2.20+r.uniform(-.05,.05); R=.86; ph=math.radians(68+r.uniform(-4,4)); Lf=.22; rt=.72; a0=.86
    arc=R*ph; tot=L1+arc+Lf+rt; S=np.linspace(0,tot-.004,150); C=[];T=[];A0=[];A1=[];B=[];P=[]
    for v in S:
        if v<L1: c=(0,-v); t=(0,-1)
        elif v<L1+arc: q=(v-L1)/R; c=(R-R*math.cos(q),-L1-R*math.sin(q)); t=(math.sin(q),-math.cos(q))
        else: q=v-L1-arc; t=(math.sin(ph),-math.cos(ph)); c=(R-R*math.cos(ph)+t[0]*q,-L1-R*math.sin(ph)+t[1]*q)
        a=a0*(1-.09*sm(v/L1))*(1-.10*sm((v-L1-arc*.6)/(arc*.6))); b=.40+.06*sm(v/L1)
        e=max(v-(tot-rt),0)/rt; k=math.sqrt(max(1-e*e,1e-4)); hb=math.exp(-((v-L1-arc*.45)/.42)**2)
        C.append(c);T.append(t);A0.append(a*k*(1+.20*hb));A1.append(a*k*(1-.10*hb));B.append(b*k*(1+.12*hb)); P.append((sm((v-(tot-.62))/.10),math.exp(-((v-L1-arc*.45)/.40)**4)))
    # seen along the direction of travel the outside of the bend is on the left hand of the picture: A0
    fold=r.uniform(0,9); dirn=r.uniform(-.25,.25)
    def wob(p,k,u):
        front=max(0,-p[1]) ; q=(p[2]+dirn*p[0])*4.2+fold; w=math.exp(-((p[2]+L1*.93)/.55)**2)
        n1=noise.noise((p[0]*1.1+i*7,p[2]*1.1,3)); n2=noise.noise((p[0]*2.6+i*3,p[2]*2.6,p[1]*2+9))
        return np.array([.030*n2+.035*n1*(p[2]/-3),-(.055*w*math.sin(q+2.2*n1)+.05*n1+.02*n2)*(1 if p[1]<0 else .3),.02*n2])
    o=tube(f'leg{i}',C,T,A0,A1,B,wool(f'leg{i}',f'leg{i}.png',f'legh{i}.png',f'heel{i}.png'),n=120,wob=wob,vs=S/tot*.985)
    at=o.data.attributes.new('patch','FLOAT','POINT'); rx,_,_=ring(120,2.4); d=[]
    for k in range(len(S)):
        toe,he=P[k]
        for q in range(121): d.append(max(toe,float(np.clip((he*max(-rx[q],0)-.38)*14,0,1))))
    at.data.foreach_set('value',d); o.parent=root
    # cuff: a folded, slightly wider band with a rounded edge at the top and the bottom
    h=1.20; z=np.linspace(0,1,40); lip=lambda v:.13*np.clip(1-(np.minimum(v,1-v)/.10),0,1)**2
    ca=1.13*(1+.03*z)-lip(z); cb=.56-lip(z)*.8; C=[(0,.30-v*h) for v in z]
    def wc(p,k,u): n1=noise.noise((p[0]*1.3+i*5,p[2]*1.3,1)); n2=noise.noise((p[0]*3+i,p[2]*3,7)); return np.array([.02*n2,-.035*n1-.012*n2,.030*n1+.012*n2])
    c=tube(f'cuff{i}',C,[(0,-1)]*40,ca,ca,cb,wool(f'cuff{i}',f'cuff{i}.png',f'cuffh{i}.png',depth=.030),e=3.0,n=140,wob=wc); c.parent=root
    # inside of the cuff, so the opening is not see-through
    inn=tube(f'in{i}',[(0,.27),(0,-.4)],[(0,-1)]*2,[1.0]*2,[1.0]*2,[.44]*2,plain(f'in{i}',(.05,.02,.015)),e=3.0,n=60); inn.parent=root
    # ribbon loop up to a small brass hook under the lights
    cu=bpy.data.curves.new(f'l{i}','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.030; cu.bevel_resolution=3; sp=cu.splines.new('BEZIER'); pts=[(-.15,-.0,.15),(-.10,-.02,.55),(0,-.05,.72),(.10,-.02,.55),(.15,0,.15)]
    sp.bezier_points.add(len(pts)-1)
    for b,p in zip(sp.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    lo=bpy.data.objects.new(f'l{i}',cu); lo.data.materials.append(ribbon[i%2]); sc.collection.objects.link(lo); lo.parent=root
    # hangs from the hook: turn around the top of the loop
    ang=math.radians(r.uniform(-2.2,2.2)); root.scale=(s,s,s); root.rotation_euler=(0,ang,0); H=.68*s
    root.location=(px/100-H*math.sin(ang),-.66,-py/100-H*math.cos(ang))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.050,location=(px/100,-.78,-py/100+.035)); bpy.context.object.data.materials.append(brass)
n=10
for i in range(n): stocking(i,1462+(i-(n-1)/2)*253,503+(4*math.sin(i*2.1)))
# the mantel itself: unseen by the camera, but it keeps the fire off the upper part and catches bounce light
def slab(x0,x1,y0,y1,z0,z1,rgb):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); o=bpy.context.object; o.scale=(x1-x0,y1-y0,z1-z0); o.visible_camera=False; o.data.materials.append(plain('m',rgb)); return o
slab(1.9,27.7,0,1.6,-7.15,-4.9,(.45,.36,.25)); slab(1.9,27.7,0,1.6,-8.12,-7.15,(.02,.02,.02)); slab(1.9,4.7,0,8,-22,-8.12,(.03,.03,.03)); slab(24.8,27.7,0,8,-22,-8.12,(.03,.03,.03))
slab(0,30,-9,8,-22.5,-21.5,(.40,.25,.15))
def area(name,loc,to,size,sy,power,rgb):
    d=bpy.data.lights.new(name,'AREA'); d.shape='RECTANGLE'; d.size=size; d.size_y=sy; d.energy=power; d.color=rgb; o=bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.location=loc
    from mathutils import Vector; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
W=(1,.55,.215); FI=(1,.36,.07)
sets={'room':[area('key',(4,-16,5),(14,0,-7),7,7,1500,W),area('fill',(26,-20,-4),(14,0,-7),14,10,500,W)],
      'fire':[area('flames',(14.5,3.2,-15),(14.5,-6,-7),9,9,1900,FI),area('wall',(14.7,7.5,-14),(14.7,-5,-9),19,10,900,FI),area('hearth',(14.5,-3.5,-21),(14.5,-.6,-8),16,5,700,FI)]}
for nm,ls in sets.items():
    if ONLY and nm!=ONLY: continue
    for k,o in sets.items():
        for l in o: l.hide_render=(k!=nm)
    sc.render.filepath=os.path.abspath(f'{OUT}/{nm}.exr'); bpy.ops.render.render(write_still=True); print('done',nm)
