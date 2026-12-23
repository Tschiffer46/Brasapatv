# One gnome at a time, on its place in the film frame. Layers: 'a' everything that stays put, 'b' (and 'c') the part that moves.
import bpy,sys; bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('kit.py').read())
args=dict(a.split('=') for a in sys.argv[1:]); I=int(args['i']); PCT=int(args.get('pct',100)); SPP=int(args.get('spp',48)); OUT=args.get('out','gn')
#        foot x,y in the film   scale  window: left, right, up, down of the foot
P=[(512,2112,.93,(210,190,540,40)),(742,2114,.90,(180,230,540,40)),(985,2116,.93,(180,420,540,40)),(2212,2114,.93,(290,190,540,40)),(2482,1934,.90,(190,190,560,215))][I]
PX,PY,SC,(wl,wr,wu,wd)=P; X0,X1,Y0,Y1=PX-wl,PX+wr,PY-wu,PY+wd
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=5
sc.render.film_transparent=True; sc.render.resolution_x=X1-X0; sc.render.resolution_y=Y1-Y0; sc.render.resolution_percentage=PCT; sc.render.use_persistent_data=True
sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=max(X1-X0,Y1-Y0)/100
cam.location=((X0+X1)/200,-30,-(Y0+Y1)/200); cam.rotation_euler=(math.pi/2,0,0)
root=bpy.data.objects.new('g',None); sc.collection.objects.link(root); root.location=(PX/100,-1.6,-PY/100); root.scale=(SC,)*3
r=np.random.default_rng(700+I); LAY={'a':[],'b':[],'c':[]}
def put(o,l='a'): o.parent=root; LAY[l].append(o); return o
def ball(p,rad,mat,l='a',sc3=(1,1,1),rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=rad,location=p,rotation=rot); o=bpy.context.object; o.scale=sc3
    for q in o.data.polygons: q.use_smooth=True
    o.data.materials.append(mat); return put(o,l)
def path(pts,n):    # smooth curve through a few points, evenly spaced
    pts=np.float64(pts); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; u=np.linspace(0,t[-1],200); m=np.gradient(pts,t,axis=0); k=np.clip(np.searchsorted(t,u,'right')-1,0,len(t)-2); h=(t[k+1]-t[k])[:,None]; s=((u-t[k])[:,None])/h
    q=(2*s**3-3*s**2+1)*pts[k]+(s**3-2*s**2+s)*h*m[k]+(-2*s**3+3*s**2)*pts[k+1]+(s**3-s**2)*h*m[k+1]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; return np.stack([np.interp(np.linspace(0,d[-1],n),d,q[:,c]) for c in range(q.shape[1])],1)
def pipe(name,pts,rad,mat,l='a',n=40,m=28,cap=True,wr=0,rnd=0):   # round tube along a 3D path, rounded at the end
    q=path(pts,n); T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; rad=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(np.atleast_1d(rad))),np.atleast_1d(rad)); V=[];Fc=[];UV=[]
    up=np.array([0,-1,0.]) ; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; L/=L[-1]
    for k in range(n):
        a=np.cross(T[k],up); a/=np.linalg.norm(a)+1e-9; b=np.cross(a,T[k]); e=rad[k]*(1+wr*math.sin(k*1.1))
        if cap: e*=math.sqrt(max(1-max(0,(L[k]-.93)/.07)**2,.0))
        if rnd: e*=math.sqrt(max(1-max(0,(rnd-L[k])/rnd)**2,.0))
        for j in range(m+1): w=2*math.pi*j/m; V.append(q[k]+e*(math.cos(w)*a+math.sin(w)*b))
    for k in range(n-1):
        for j in range(m): a=k*(m+1)+j; Fc.append((a,a+1,a+m+2,a+m+1)); UV+=[(j/m,1-L[k]),((j+1)/m,1-L[k]),((j+1)/m,1-L[k+1]),(j/m,1-L[k+1])]
    return put(mesh(name,V,Fc,UV,mat),l)
def hair(name,strands,rad,rgb,l='a',rough=.75):
    k=len(strands[0]); h=bpy.data.hair_curves.new(name); h.add_curves([k]*len(strands)); h.attributes['position'].data.foreach_set('vector',np.float32(strands).ravel())
    ra=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(1,.25,k)*rad,len(strands)).astype(np.float32))
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.25
    t=nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs['Color'].default_value=(*rgb,1); x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.35; nt.links.new(b.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],nt.nodes['Material Output'].inputs[0])
    o=bpy.data.objects.new(name,h); o.data.materials.append(m); sc.collection.objects.link(o); return put(o,l)
felt=lambda n,c:plain(n,c,.95); skin=plain('skin',(.80,.36,.22),.55); b=skin.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Radius'].default_value=(.3,.1,.05)
SIT=(I==4)
# body: a plump sweater
z=np.linspace(0,1,44); C=[(0,1.72-v*1.52) for v in z]; A=.62+.38*np.sin(np.pi*np.clip(z*.80+.08,0,1))**1.2; A*=np.sqrt(np.clip(1-np.clip((z-.86)/.15,0,1)**2,.02,1))
wb=lambda p,k,u:np.array([.02*noise.noise((p[0]*2,p[2]*2,I)),-.05*noise.noise((p[0]*1.5+I,p[2]*1.5,3)),0])
o=tube('body',C,[(0,-1)]*44,A,A,A*.86,wool('body',f'body{I}.png',f'body{I}h.png',depth=.03),e=2.0,n=90,wob=wb); put(o)
# boots
boot=felt('boot',[(.10,.045,.02),(.035,.03,.03),(.13,.05,.02),(.05,.03,.02),(.10,.045,.02)][I]); 
if not SIT:
    for s in (-1,1): ball((s*.36,-.42,.17),.33,boot,'a',(.95,1.35,.64),(0,0,s*-.25))
else:
    for s,l in ((-1,'b'),(1,'c')):
        pipe(f'leg{s}',[(s*.38,-.55,.32),(s*.40,-1.02,.28),(s*.42,-1.16,-.05),(s*.43,-1.12,-.62),(s*.43,-1.10,-1.12)],.17,wool(f'sock{s}','sock.png','sockh.png',depth=.03),l,n=60,cap=False); ball((s*.46,-1.28,-1.22),.27,boot,l,(.92,1.35,.66),(0,0,s*-.2))
# hat: a long knitted cone that flops over
bend,HL,lean=[(-1.2,3.3,.05),(-2.5,3.0,.05),(2.75,3.4,.0),(-2.95,3.5,.06),(-2.2,3.0,.06)][I]; n=110; S=np.linspace(0,1,n); an=lean+bend*np.clip((S-.30)/.70,0,1)**1.35; ds=HL/n
xz=np.stack([np.cumsum(np.sin(an))*ds,2.05+np.cumsum(np.cos(an))*ds],1); T=np.stack([np.sin(an),np.cos(an)],1); rad=.97*(1-S)**.80*(1-.10*np.sin(np.pi*S))+.075
fo=r.uniform(0,9)
def wh(p,k,u): w=.045*math.sin(k*30+fo+2*noise.noise((p[0],p[2],I)))*(1-k)*(.35+k); return np.array([.05*noise.noise((p[0]*1.6,p[2]*1.6,I+4)),(-w-.05*noise.noise((p[0]*1.4,p[2]*1.4,I+9)))*(1 if p[1]<0 else .3),.03*noise.noise((p[2]*2,p[0]*2,I))])
o=tube('hat',list(map(tuple,xz)),list(map(tuple,T)),rad,rad,rad*.84,wool('hat',f'hat{I}.png',f'hat{I}h.png',depth=.032),e=2.0,n=90,wob=wh); put(o)
tip=np.array([xz[-1][0]+T[-1][0]*.12,-.02,xz[-1][1]+T[-1][1]*.12]); d=r.normal(size=(5200,3)); d/=np.linalg.norm(d,axis=1)[:,None]; ln=r.uniform(.21,.27,(5200,1)); col=[(.82,.76,.62),(.55,.03,.03),(.82,.76,.62),(.80,.55,.15),(.06,.25,.09)][I]
hair('pom',np.stack([tip+d*ln*q+r.normal(size=(5200,3))*.018*q for q in (.0,.35,.7,1)],1),.0075,col)
# brim with the name
h=.92; zz=np.linspace(0,1,36); lip=.12*np.clip(1-(np.minimum(zz,1-zz)/.12),0,1)**2; ba=1.13-lip
o=tube('brim',[(0,2.34-v*h) for v in zz],[(0,-1)]*36,ba,ba,.96-lip*.8,wool('brim',f'brim{I}.png',f'brim{I}h.png',depth=.034),e=2.25,n=130,wob=lambda p,k,u:np.array([.02*noise.noise((p[0]*3,p[2]*3,I)),-.03*noise.noise((p[0]*1.3,p[2]*1.3,I+2)),.028*noise.noise((p[0]*1.3,5,I))])); put(o)
# beard: roots along the jaw, falling over the belly
bc,bl,bw,curl,N=[((.80,.76,.68),1.10,.78,.05,9000),((.62,.20,.045),1.02,.74,.13,9000),((.10,.045,.02),.80,.86,.16,9000),((.42,.38,.34),1.18,.72,.04,9000),((.72,.50,.24),1.05,.80,.07,9000)][I]
K=10; u=r.uniform(-1,1,N); v=r.uniform(0,1,N)**1.3; cl=np.round(u*13)/13; th=u*1.12; R=.84; root0=np.stack([np.sin(th)*R*1.0,-np.cos(th)*R*.92,1.50-v*.36],1)
L=bl*(1-.62*np.abs(u)**1.7)*r.uniform(.80,1.0,N)*(1-.15*v); st=[]; pt=[1.0,.55,1.2,.75,1.0][I]; ph0=r.uniform(0,6.28,40)
for j in range(K):
    q=j/(K-1); ci=np.int32((cl+1)*13); x=root0[:,0]*(1+.10*np.sin(q*2.2))+(cl*bw*.0-root0[:,0])*pt*.42*q**1.4+curl*np.sin(q*7+ph0[ci])*q+(cl-u)*.35*q; bulge=.34*np.sin(min(q*1.7,1)*np.pi/2)
    y=root0[:,1]-bulge*(1-.35*np.abs(u))+.10*q*q+curl*.6*np.cos(q*7+ph0[ci])*q; zq=root0[:,2]-L*q**1.12; st.append(np.stack([x,y,zq],1)+r.normal(size=(N,3))*.012*(1+q*1.5))
hair('beard',np.stack(st,1),.0085,bc)
# moustache
M=2600; s=r.choice([-1,1],M); a=r.uniform(0,1,M); ml=[.62,.50,.45,.80,.55][I]; st=[]
for j in range(8):
    q=j/7; st.append(np.stack([s*(.05+ml*q*(.55+.45*a)),-1.17-.10*np.sin(q*np.pi)+.16*q*q-.05*(1-a),1.27+.07*np.sin(q*2.6)-(.30*q**1.6)*(1.15-a*.5)+.16*q**3*(I==3)],1)+r.normal(size=(M,3))*.020)
hair('mou',np.stack(st,1),.0085,tuple(min(1,c*1.12) for c in bc))
ball((0,-1.22,1.40),[.25,.23,.27,.31,.25][I],skin,'a',(1.08,.95,.95))
if I in (1,4):   # bows in the beard
    bm=felt('bow',(.55,.02,.03) if I==4 else (.03,.22,.07))
    for bx,bz in (((0,.42),) if I==1 else ((-.40,.62),(.40,.62))):
        for s in (-1,1): ball((bx+s*.11,-1.12,bz),.115,bm,'a',(1.15,.5,.75),(0,s*.35,0))
        ball((bx,-1.17,bz),.05,bm)
# arms
slv=lambda k:wool(f'slv{k}',f'slv{I}.png',f'slv{I}h.png',depth=.03); mit=felt('mit',[(.50,.02,.03),(.72,.60,.42),(.50,.02,.03),(.05,.20,.24),(.72,.60,.42)][I])
def arm(k,pts,l='a',thumb=(0,0,.12)):
    pipe(f'arm{k}',pts,[.23,.22,.20],slv(k),l,cap=False,wr=.02,rnd=.20,n=60); e=np.float64(pts[-1]); d=e-np.float64(pts[-2]); d/=np.linalg.norm(d); ball(tuple(e+d*.10),.205,mit,l,(1,.85,1.05)); ball(tuple(e+d*.08+np.float64(thumb)),.085,mit,l); return e+d*.12
if I==0:
    arm(0,[(.72,-.25,1.12),(1.02,-.5,.85),(.92,-.82,.60)]); arm(1,[(-.72,-.30,1.10),(-1.16,-.62,1.12),(-1.45,-.75,1.62)],'b',(.17,-.02,.02))
elif I==1:
    arm(0,[(-.72,-.25,1.12),(-1.02,-.5,.85),(-.90,-.85,.60)]); arm(1,[(.72,-.30,1.12),(1.12,-.68,.98),(1.34,-1.0,1.20)],'b',(-.12,-.12,.05))
    cm=bpy.data.materials.new('cane'); cm.use_nodes=True; q=cm.node_tree.nodes['Principled BSDF']; tx=tex(cm.node_tree,TD+'cane.png',False); cm.node_tree.links.new(tx.outputs['Color'],q.inputs['Base Color']); q.inputs['Roughness'].default_value=.18; q.inputs['Coat Weight'].default_value=.6
    pipe('cane',[(1.42,-1.0,.03),(1.42,-1.0,1.5),(1.42,-1.0,3.2),(1.42,-1.0,3.95),(1.26,-1.0,4.38),(.92,-1.0,4.48),(.68,-1.0,4.20),(.66,-1.0,3.85)],.135,cm,'a',n=140)
elif I==2:
    arm(0,[(-.72,-.25,1.12),(-1.02,-.5,.85),(-.90,-.85,.60)]); e=arm(1,[(.70,-.35,1.10),(1.02,-.80,.92),(1.30,-1.0,1.05)],'b',(-.10,-.12,.06))
    wood=plain('wood',(.22,.11,.05),.8); pipe('stick',[(1.10,-1.02,.92),(2.2,-.85,1.55),(3.65,-.55,2.38)],[.035,.03,.024],wood,'b',n=30,m=12)
    mm=bpy.data.materials.new('mm'); mm.use_nodes=True; nt=mm.node_tree; q=nt.nodes['Principled BSDF']; ge=nt.nodes.new('ShaderNodeTexCoord'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.6; ra=nt.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position=.36; ra.color_ramp.elements[0].color=(.86,.78,.64,1); ra.color_ramp.elements[1].position=.60; ra.color_ramp.elements[1].color=(.30,.12,.035,1)
    nt.links.new(ge.outputs['Object'],no.inputs['Vector']); nt.links.new(no.outputs[0],ra.inputs[0]); nt.links.new(ra.outputs[0],q.inputs['Base Color']); q.inputs['Roughness'].default_value=.6; q.inputs['Subsurface Weight'].default_value=.3
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.20,depth=.40,location=(3.56,-.57,2.33),rotation=(0,math.radians(60),0)); o=bpy.context.object; bv=o.modifiers.new('b','BEVEL'); bv.width=.09; bv.segments=6; o.data.materials.append(mm); put(o,'b')
    for q in o.data.polygons: q.use_smooth=True
elif I==3:
    arm(0,[(.72,-.25,1.12),(1.0,-.55,.80),(.62,-1.02,.62)]); arm(1,[(-.72,-.35,1.12),(-1.14,-.78,.98),(-1.46,-1.05,1.16)],'b',(.10,-.14,.05))
    blk=plain('blk',(.018,.018,.020),.35); bpy.ops.mesh.primitive_cube_add(size=1,location=(-1.80,-1.16,1.34),rotation=(0,math.radians(27),0)); o=bpy.context.object; o.scale=(1.06,.14,.32); bv=o.modifiers.new('b','BEVEL'); bv.width=.05; bv.segments=5; o.data.materials.append(blk); put(o,'b')
    gr=plain('gr',(.45,.45,.45),.5); red=plain('red',(.8,.02,.01),.4); c,s=math.cos(math.radians(27)),math.sin(math.radians(27))
    for k in range(5):
        for w in (-.075,.075):
            u0=-.33+k*.15; ball((-1.80+u0*c+w*s,-1.235,1.34-u0*s+w*c),.038 if (k or w<0) else .050,red if (k==0 and w>0) else gr,'b',(1,.5,1))
else:
    arm(0,[(-.72,-.25,1.10),(-1.06,-.50,.72),(-.98,-.72,.26)]); arm(1,[(.72,-.25,1.10),(1.06,-.50,.72),(.98,-.72,.26)])
bpy.context.view_layer.update()
# surroundings that throw light back, unseen by the camera
slab(-6,36,-9,8,-22.6,-21.2,(.42,.26,.16)); slab(1.9,5.0,1.2,1.4,-22,-8.1,(.05,.04,.03)); slab(24.8,28,1.2,1.4,-22,-8.1,(.05,.04,.03)); slab(5.0,5.2,0,9,-22,-8,(.40,.15,.07)); slab(24.7,24.9,0,9,-22,-8,(.40,.15,.07))
W=(1,.55,.215); FI=(1,.36,.07); cx=PX/100; m=1 if cx<14 else -1; cz=-PY/100+1.6
sets={'room':[area('key',(cx-5,-15,cz+9),(cx,-1,cz),6,6,900,W),area('fill',(cx+8,-18,cz+3),(cx,-1,cz),12,9,420,W)],
      'fire':[area('flames',(14.4,2.6,-16.5),(cx,-1.6,cz),6,8,1500,FI),area('wall',(14.6,7.5,-15),(cx,-3,cz),19,12,700,FI),area('bounce',(cx+m*4.5,-6.5,cz-.4),(cx,-1.6,cz),5,4,130,FI)]}
for lay in ('a','b','c'):
    if not LAY[lay] or lay not in args.get('only','abc'): continue
    for k,os_ in LAY.items():
        for o in os_: o.visible_camera=(k==lay); o.visible_shadow=o.visible_diffuse=(k==lay or (I==4 and k=='a'))
    for nm in sets:
        for k,ls in sets.items():
            for l in ls: l.hide_render=(k!=nm)
        f=os.path.abspath(f'{OUT}/{I}{lay}_{nm}.exr'); sc.render.filepath=f; bpy.ops.render.render(write_still=True)
        i=bpy.data.images.load(f,check_existing=False); i.colorspace_settings.name='Non-Color'; w,hh=i.size; a=np.empty(w*hh*4,np.float32); i.pixels.foreach_get(a); np.save(f[:-4]+'.npy',a.reshape(hh,w,4)[::-1][...,[2,1,0,3]]); os.remove(f)
print('done',I,(X0,X1,Y0,Y1))
