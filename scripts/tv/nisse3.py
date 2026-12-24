# One gnome as a jointed puppet. Reads a list of poses, renders each one, saves it cropped as float16 (room light, fire light, alpha).
import bpy,sys,json,time; bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('kit.py').read()); args=dict(a.split('=') for a in sys.argv[1:]); LOOK=args.get('look','jul'); TD=os.path.abspath(dict(jul='ntb',ny='nn')[LOOK])+'/'; import OpenEXR
I=int(args['i']); SPP=int(args.get('spp',32)); OUT=args.get('out','ns'); TH=int(args.get('threads',2)); PCT=int(args.get('pct',100))
PX=[500,714,928,1142,1356,1570,1784,1998,2212,2475][I]; PY=1934 if I==9 else 2112; SC=.80; WL,WR,WU,WD=250,250,520,(170 if I==9 else 46)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=4; sc.render.threads_mode='FIXED'; sc.render.threads=TH
sc.render.film_transparent=True; sc.render.resolution_x=WL+WR; sc.render.resolution_y=WU+WD; sc.render.resolution_percentage=PCT; sc.render.use_persistent_data=True
sc.view_settings.view_transform='Raw'; ims=sc.render.image_settings; ims.media_type='MULTI_LAYER_IMAGE'; ims.file_format='OPEN_EXR_MULTILAYER'; ims.color_depth='16'; ims.exr_codec='NONE'; ao=bpy.context.view_layer.aovs.add(); ao.name='brim'; ao.type='COLOR'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=max(WL+WR,WU+WD)/100
cam.location=((PX+(WR-WL)/2)/100,-30,-(PY+(WD-WU)/2)/100); cam.rotation_euler=(math.pi/2,0,0)
def empty(p,loc=(0,0,0)): e=bpy.data.objects.new('e',None); sc.collection.objects.link(e); e.parent=p; e.location=loc; return e
root=empty(None,(PX/100,-1.6,-PY/100)); root.scale=(SC,)*3; body=empty(root); head=empty(body,(0,.05,1.30)); r=np.random.default_rng(900+I)
def put(o,p): o.parent=p; return o
def ball(p,rad,mat,par,s3=(1,1,1),rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=rad,location=p,rotation=rot); o=bpy.context.object; o.scale=s3
    for q in o.data.polygons: q.use_smooth=True
    o.data.materials.append(mat); return put(o,par)
def bez(pts,n):       # smooth curve through three points
    a,b,c=map(np.float64,pts); m=2*b-(a+c)/2; q=np.linspace(0,1,n)[:,None]; b2=b*.55+m*.45; return (1-q)**2*a+2*q*(1-q)*b2+q*q*c
class Pipe:           # a limb whose shape is rewritten for every pose
    def __init__(s,rad,mat,par,n=26,m=18,wr=.02):
        s.n,s.m,s.wr=n,m,wr; s.rad=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(rad)),rad); F=[];UV=[]
        for k in range(n-1):
            for j in range(m): a=k*(m+1)+j; F.append((a,a+1,a+m+2,a+m+1)); UV+=[(j/m,1-k/(n-1)),((j+1)/m,1-k/(n-1)),((j+1)/m,1-(k+1)/(n-1)),(j/m,1-(k+1)/(n-1))]
        s.o=put(mesh('limb',np.random.rand(n*(m+1),3),F,UV,mat),par)
    def set(s,q):
        T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; up=np.array([0,-1.,.01]); A=np.cross(T,up); A/=np.linalg.norm(A,axis=1)[:,None]+1e-9; B=np.cross(A,T); w=2*np.pi*np.arange(s.m+1)/s.m
        e=s.rad*(1+s.wr*np.sin(np.arange(s.n)*1.4)); e[0]*=.35; e[1]*=.8
        V=q[:,None]+e[:,None,None]*(np.cos(w)[None,:,None]*A[:,None]+np.sin(w)[None,:,None]*B[:,None]); s.o.data.vertices.foreach_set('co',np.float32(V).ravel()); s.o.data.update()
def hair(name,st,rad,rgb,par):
    n,k=st.shape[:2]; h=bpy.data.hair_curves.new(name); h.add_curves([k]*n); h.attributes['position'].data.foreach_set('vector',np.float32(st).ravel())
    ra=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(1,.3,k)*rad,n).astype(np.float32))
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=.75; b.inputs['Specular IOR Level'].default_value=.25
    t=nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs['Color'].default_value=(*rgb,1); x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.35; nt.links.new(b.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],nt.nodes['Material Output'].inputs[0])
    o=bpy.data.objects.new(name,h); o.data.materials.append(m); sc.collection.objects.link(o); return put(o,par)
felt=lambda n,c:plain(n,c,.95); skin=plain('skin',(.80,.36,.22),.55); b=skin.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.3; b.inputs['Subsurface Radius'].default_value=(.3,.1,.05)
#        hat bend, length, lean | beard colour, length, width, curl, point | moustache | nose | boots | mittens | bow
D=[(-2.2,2.75,.06,(.72,.50,.24),1.05,.80,.07,1.0,.55,.25,(.10,.045,.02),(.72,.60,.42),(2,(.55,.02,.03))),(-2.7,3.0,.06,(.42,.38,.34),1.18,.72,.04,.75,.80,.31,(.05,.03,.02),(.05,.20,.24),None),
   (2.6,2.9,0,(.10,.045,.02),.80,.86,.16,1.2,.45,.27,(.13,.05,.02),(.50,.02,.03),None),(-2.5,2.7,.05,(.62,.20,.045),1.02,.74,.13,.55,.50,.23,(.035,.03,.03),(.72,.60,.42),(1,(.03,.22,.07))),
   (1.5,2.9,-.05,(.30,.13,.045),.95,.80,.10,.9,.60,.25,(.10,.045,.02),(.50,.02,.03),None),(-1.3,2.9,.05,(.045,.03,.025),.70,.70,.05,1.5,.50,.28,(.05,.03,.02),(.72,.60,.42),None),
   (2.7,2.8,0,(.80,.62,.34),1.00,.78,.17,.7,.45,.22,(.13,.05,.02),(.72,.60,.42),(1,(.55,.02,.03))),(-1.2,2.9,.05,(.80,.76,.68),1.10,.78,.05,1.0,.62,.25,(.10,.045,.02),(.50,.02,.03),None),
   (2.2,2.8,-.05,(.50,.46,.42),.90,.90,.09,.8,.70,.29,(.035,.03,.03),(.50,.02,.03),None),(-2.4,2.6,.05,(.45,.14,.04),1.0,.74,.12,.8,.50,.23,(.10,.045,.02),(.05,.20,.24),(2,(.72,.60,.42)))][I]
bend,HL,lean,bc,bl,bw,curl,pt,ml,nr,bootc,mitc,bow=D
z=np.linspace(0,1,36); C=[(0,1.72-v*1.52) for v in z]; A=.62+.38*np.sin(np.pi*np.clip(z*.80+.08,0,1))**1.2; A*=np.sqrt(np.clip(1-np.clip((z-.86)/.15,0,1)**2,.02,1))
put(tube('body',C,[(0,-1)]*36,A,A,A*.86,wool('body',f'body{I}.png',f'body{I}h.png',depth=.03),e=2.0,n=64,wob=lambda p,k,u:np.array([.02*noise.noise((p[0]*2,p[2]*2,I)),-.05*noise.noise((p[0]*1.5+I,p[2]*1.5,3)),0])),body)
H0=np.array([0,-.05,-1.30])       # parts of the head are written in body coordinates and moved to the neck joint
he=empty(head,tuple(H0))
NY=LOOK=='ny'
if NY: mitc=[(.80,.74,.62),(.80,.74,.62),(.72,.46,.12)][I%3]; bow=bow and (bow[0],(.72,.46,.12)); bend,HL,lean=0,[2.55,2.75,2.45,2.35,2.70,2.50,2.60,2.65,2.45,2.40][I],[.10,-.08,.07,-.10,.06,-.07,.09,-.06,.08,-.09][I]
n=80; S=np.linspace(0,1,n); an=lean+bend*np.clip((S-.30)/.70,0,1)**1.35; ds=HL/n; xz=np.stack([np.cumsum(np.sin(an))*ds,2.05+np.cumsum(np.cos(an))*ds],1); T=np.stack([np.sin(an),np.cos(an)],1); rad=.97*(1-S)**.80*(1-.10*np.sin(np.pi*S))+.075; fo=r.uniform(0,9)
if NY: rad=.93*(1-S)+.045
def foil():     # party hat paper: shiny, with glitter
    m=bpy.data.materials.new('foil'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; c=tex(nt,TD+f'hat{I}.png',False); h=tex(nt,TD+f'hat{I}h.png',True); nt.links.new(c.outputs['Color'],b.inputs['Base Color'])
    b.inputs['Metallic'].default_value=.55; b.inputs['Roughness'].default_value=.36; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.012; nt.links.new(h.outputs['Color'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal']); return m
def wh(p,k,u):
    if NY: return np.array([.012*noise.noise((p[0]*2,p[2]*2,I)),.012*noise.noise((p[2]*2,p[0]*2,I)),0])
    w=.045*math.sin(k*30+fo+2*noise.noise((p[0],p[2],I)))*(1-k)*(.35+k); return np.array([.05*noise.noise((p[0]*1.6,p[2]*1.6,I+4)),(-w-.05*noise.noise((p[0]*1.4,p[2]*1.4,I+9)))*(1 if p[1]<0 else .3),.03*noise.noise((p[2]*2,p[0]*2,I))])
put(tube('hat',list(map(tuple,xz)),list(map(tuple,T)),rad,rad,rad*(.95 if NY else .84),foil() if NY else wool('hat',f'hat{I}.png',f'hat{I}h.png',depth=.032),e=2.0,n=64,wob=wh),he)
tip=np.array([xz[-1][0]+T[-1][0]*.12,-.02,xz[-1][1]+T[-1][1]*.12]); NP=700 if NY else 2600; d=r.normal(size=(NP,3)); d/=np.linalg.norm(d,axis=1)[:,None]; ln=r.uniform(*((.30,.46) if NY else (.21,.27)),(NP,1)); hair('pom',np.stack([tip+d*ln*q+r.normal(size=(NP,3))*(.05 if NY else .018)*q for q in (.0,.35,.7,1)],1),.020 if NY else .011,([(.80,.52,.12),(.80,.52,.12),(.62,.04,.08),(.80,.52,.12),(.80,.52,.12),(.80,.74,.60),(.60,.62,.66),(.80,.52,.12),(.60,.62,.66),(.80,.52,.12)][I:I+1]*5 if NY else [(.06,.25,.09),(.80,.55,.15),(.82,.76,.62),(.55,.03,.03),(.82,.76,.62)])[I%5],he)
h=1.0; zz=np.linspace(0,1,30); lip=.12*np.clip(1-(np.minimum(zz,1-zz)/.12),0,1)**2; ba=1.13-lip
BRM=wool('brim',f'brim{I}.png',f'brim{I}h.png',depth=.034); _n=BRM.node_tree; _u=_n.nodes.new('ShaderNodeUVMap'); _s=_n.nodes.new('ShaderNodeVectorMath'); _s.operation='ADD'; _s.inputs[1].default_value=(0,0,1); _a=_n.nodes.new('ShaderNodeOutputAOV'); _a.aov_name='brim'; _n.links.new(_u.outputs[0],_s.inputs[0]); _n.links.new(_s.outputs[0],_a.inputs['Color'])
BR=put(tube('brim',[(0,2.40-v*h) for v in zz],[(0,-1)]*30,ba,ba,.96-lip*.8,BRM,e=2.25,n=96,wob=lambda p,k,u:np.array([.02*noise.noise((p[0]*3,p[2]*3,I)),-.03*noise.noise((p[0]*1.3,p[2]*1.3,I+2)),.028*noise.noise((p[0]*1.3,5,I))])),he)
N=5200; K=9; u=r.uniform(-1,1,N); v=r.uniform(0,1,N)**1.3; cl=np.round(u*13)/13; th=u*1.12; R=.84; r0=np.stack([np.sin(th)*R,-np.cos(th)*R*.92,1.50-v*.36],1); Ln=bl*(1-.62*np.abs(u)**1.7)*r.uniform(.80,1.0,N)*(1-.15*v); st=[]; ph0=r.uniform(0,6.28,40)
for j in range(K):
    q=j/(K-1); ci=np.int32((cl+1)*13); x=r0[:,0]*(1+.10*np.sin(q*2.2))-r0[:,0]*pt*.42*q**1.4+curl*np.sin(q*7+ph0[ci])*q+(cl-u)*.35*q; bu=.34*np.sin(min(q*1.7,1)*np.pi/2)
    st.append(np.stack([x,r0[:,1]-bu*(1-.35*np.abs(u))+.10*q*q+curl*.6*np.cos(q*7+ph0[ci])*q,r0[:,2]-Ln*q**1.12],1)+r.normal(size=(N,3))*.012*(1+q*1.5))
hair('beard',np.stack(st,1),.0125,bc,he)
M=1500; s=r.choice([-1,1],M); a=r.uniform(0,1,M); st=[]
for j in range(7):
    q=j/6; st.append(np.stack([s*(.05+ml*q*(.55+.45*a)),-1.17-.10*np.sin(q*np.pi)+.16*q*q-.05*(1-a),1.27+.07*np.sin(q*2.6)-(.30*q**1.6)*(1.15-a*.5)+.16*q**3*(I in (1,8))],1)+r.normal(size=(M,3))*.020)
hair('mou',np.stack(st,1),.0125,tuple(min(1,c*1.12) for c in bc),he); ball((0,-1.22,1.38),nr,skin,he,(1.08,.95,.95))
if bow:
    bm=felt('bow',bow[1])
    for bx,bz in (((0,.42),) if bow[0]==1 else ((-.40,.62),(.40,.62))):
        for s in (-1,1): ball((bx+s*.11,-1.12,bz),.115,bm,he,(1.15,.5,.75),(0,s*.35,0))
        ball((bx,-1.17,bz),.05,bm,he)
slv=wool('slv',f'slv{I}.png',f'slv{I}h.png',depth=.03); mit=felt('mit',mitc); boot=felt('boot',bootc); sock=wool('sock','sock.png','sockh.png',depth=.03)
ARM=[Pipe([.24,.22,.20],slv,body) for _ in (0,1)]; MIT=[empty(body) for _ in (0,1)]; LEG=[Pipe([.19,.18,.17],sock,root) for _ in (0,1)]; BT=[empty(root) for _ in (0,1)]
for s in (0,1): ball((0,0,0),.215,mit,MIT[s],(1,.88,1.05)); ball((-(-1,1)[s]*.15,-.06,.10),.09,mit,MIT[s]); ball((0,-.08,0),.31,boot,BT[s],(.92,1.35,.66)); ball((0,.08,.13),.20,boot,BT[s],(1,1,1))
# things to hold, all in the right hand (seen from the camera: 1) or the left (0)
def matte(n,c,ro=.9): return plain(n,c,ro)
PR={}
def prop(name): e=empty(None); PR[name]=e; return e
e=prop('ball'); ball((0,-.12,.40),.33,matte('snow',(.90,.93,1.0)),e)
e=prop('cane'); cm=bpy.data.materials.new('cane'); cm.use_nodes=True; q=cm.node_tree.nodes['Principled BSDF']; tx=tex(cm.node_tree,TD+'cane.png',False); cm.node_tree.links.new(tx.outputs['Color'],q.inputs['Base Color']); q.inputs['Roughness'].default_value=.2
cp=Pipe([.105]*5,cm,e,n=70,m=16,wr=0); kn=np.float64([(0,-.12,-1.05),(0,-.12,0),(0,-.12,1.15),(-.10,-.12,1.45),(-.34,-.12,1.52),(-.52,-.12,1.34),(-.54,-.12,1.10)]); tt=np.r_[0,np.cumsum(np.linalg.norm(np.diff(kn,axis=0),axis=1))]; qq=np.linspace(0,tt[-1],70); g=np.stack([np.interp(qq,tt,kn[:,c]) for c in range(3)],1)
for _ in range(6): g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4
cp.set(g)
e=prop('remote'); bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.16,.34)); o=bpy.context.object; o.scale=(.30,.13,.98); bv=o.modifiers.new('b','BEVEL'); bv.width=.05; bv.segments=4; o.data.materials.append(plain('blk',(.018,.018,.02),.35)); put(o,e); gr=plain('gr',(.45,.45,.45),.5); red=plain('red',(.8,.02,.01),.4)
for k in range(5):
    for w in (-.07,.07): ball((w,-.235,.05+k*.145),.036 if (k<4 or w>0) else .05,red if (k==4 and w<0) else gr,e,(1,.5,1))
e=prop('twig'); g=np.stack([np.zeros(12),-.12*np.ones(12),np.linspace(-.1,1.0,12)],1); p=Pipe([.03]*2,plain('bark',(.16,.08,.03),.9),e,n=12,m=8,wr=0); p.set(g); rr=np.random.default_rng(4); nn=520; q=rr.uniform(.12,1,nn); a=rr.uniform(0,6.28,nn); B0=np.stack([0*q,-.12+0*q,q],1); dr=np.stack([np.cos(a),np.sin(a)*.6,.75+0*q],1)*(.30*(1.15-q*.6))[:,None]; hair('needles',np.stack([B0,B0+dr*.5,B0+dr],1),.012,(.04,.17,.05),e)
e=prop('gift'); bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.22,.30)); o=bpy.context.object; o.scale=(.78,.62,.66); bv=o.modifiers.new('b','BEVEL'); bv.width=.03; bv.segments=3; o.data.materials.append(plain('pap',(.62,.02,.03),.45)); put(o,e); go=plain('gob',(.75,.50,.12),.35)
for sc3 in ((.14,.64,.68),(.80,.64,.12)): bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.22,.30)); o=bpy.context.object; o.scale=sc3; o.data.materials.append(go); put(o,e)
for s in (-1,1): ball((s*.14,-.22,.70),.14,go,e,(1.2,.6,.7),(0,s*.4,0))
for e in PR.values():
    for o in e.children_recursive: o.hide_render=True
def setpose(p):
    f=lambda k:np.float64(p[k]); root.rotation_euler=(0,0,math.radians(p['yaw'])); body.location=(p['bx'],0,p['h']); body.rotation_euler=(math.radians(p['pitch']),math.radians(p['roll']),0)
    head.rotation_euler=(math.radians(p['hp']),math.radians(p['hr']),math.radians(p['hy']))
    cr,sr=math.cos(math.radians(p['roll'])),math.sin(math.radians(p['roll'])); cpt,spt=math.cos(math.radians(p['pitch'])),math.sin(math.radians(p['pitch']))
    for s,sg in ((0,-1),(1,1)):
        S0=np.array([sg*.70,-.22,1.12]); Hd=f('LH' if s==0 else 'RH'); d=Hd-S0; L=np.linalg.norm(d)
        if L>1.32: Hd=S0+d*1.32/L; L=1.32; d=Hd-S0
        o=np.array([sg*.9,-.15,-.55]); u=d/L; o-=u*(o@u); o/=np.linalg.norm(o)+1e-9; el=S0+d*.5+o*math.sqrt(max(.64**2-(L/2)**2,.0025))
        c=bez((S0,el,Hd),26); ARM[s].set(c); t=c[-1]-c[-3]; t/=np.linalg.norm(t); MIT[s].location=tuple(Hd+t*.08); MIT[s].rotation_euler=(0,0,0)
        F=f('LF' if s==0 else 'RF'); tp=p['tl' if s==0 else 'tr']; BT[s].location=tuple(F); BT[s].rotation_euler=(math.radians(-tp),0,math.radians(sg*p['splay']))
        hip=np.array([sg*.34,-.10,.38]); y,zq=hip[1]*cpt-hip[2]*spt,hip[1]*spt+hip[2]*cpt; hip=np.array([hip[0]*cr+zq*sr,y,-hip[0]*sr+zq*cr])+np.array([p['bx'],0,p['h']])
        an=F+np.array([0,.08*math.cos(math.radians(tp)),.10]); mid=(hip+an)/2; ld=an-hip; LL=np.linalg.norm(ld); kn=np.array([sg*.15,-1.,.45]); uu=ld/(LL+1e-9); kn-=uu*(kn@uu); kn/=np.linalg.norm(kn)+1e-9; LEG[s].set(bez((hip,mid+kn*math.sqrt(max(p['leg']**2-(LL/2)**2,.0004)),an),26))
    for nme,e in PR.items():
        on=p.get('prop')==nme
        for o in e.children_recursive: o.hide_render=not on
        if on: e.parent=MIT[1 if p.get('ps',1) else 0]; e.rotation_euler=(math.radians(p.get('px',0)),math.radians(p.get('pr',0)),0)
slab(-6,36,-9,8,(-24.6 if I!=9 else -22.6),(-PY/100 if I!=9 else -21.2),(.42,.26,.16)); 
if I==9: slab(23.3,26.2,-2.0,0,-21.3,-19.36,(.02,.02,.02))
slab(1.9,5.0,1.2,1.4,-22,-8.1,(.05,.04,.03)); slab(24.8,28,1.2,1.4,-22,-8.1,(.05,.04,.03)); slab(5.0,5.2,0,9,-22,-8,(.40,.15,.07)); slab(24.7,24.9,0,9,-22,-8,(.40,.15,.07))
W=(1,.55,.215); FI=(1,.36,.07); cx=PX/100; m=1 if cx<14 else -1; cz=-PY/100+1.4; tw=min(max(cx,5),24)
VL=bpy.context.view_layer
for g in ('room','fire'): VL.lightgroups.add(name=g)
for g,l in (('room',area('key',(cx-5,-15,cz+9),(cx,-1,cz),6,6,900,W)),('room',area('fill',(cx+8,-18,cz+3),(cx,-1,cz),12,9,420,W)),('fire',area('flames',(14.4,2.6,-16.5),(cx,-1.6,cz),6,8,1500,FI)),('fire',area('wall',(14.6,7.5,-15),(cx,-3,cz),19,12,700,FI)),('fire',area('bounce',(cx+m*4.5,-6.5,cz-.4),(cx,-1.6,cz),5,4,130,FI))): l.lightgroup=g
if __name__=='__main__' and 'poses' in args:
    os.makedirs(OUT,exist_ok=True); todo=json.load(open(args['poses'])); part=args.get('part','0/1').split('/'); todo=todo[int(part[0])::int(part[1])]; tmp=f'/dev/shm/n{I}_{part[0]}_{os.getpid()}'
    one=args.get('light','both'); t0=time.time(); c=0
    def shot():
        sc.render.filepath=tmp+'.exr'; bpy.ops.render.render(write_still=True)
        with OpenEXR.File(tmp+'.exr') as f: P={p.name().split('.')[-1]:np.asarray(list(p.channels.values())[0].pixels,np.float32) for p in f.parts}
        return P['Combined'][...,[2,1,0,3]],P['brim'][...,:3]
    # where the name area of the brim lands in the picture: 5 rows of 17 points, the same grid for everybody
    GU,GV=np.linspace(.27,.73,17),np.linspace(.95,.05,5); me=BR.data; nv=len(me.vertices); Vb=np.empty(nv*3,np.float32); me.vertices.foreach_get('co',Vb); Vb=Vb.reshape(30,97,3)
    ui,vi=GU*96,(1-GV)*29; u0,v0=np.int32(ui),np.int32(vi); fu,fv=(ui-u0)[None,:,None],(vi-v0)[:,None,None]; pk=lambda a,b:Vb[np.ix_(v0+a,u0+b)]
    PT=(pk(0,0)*(1-fv)*(1-fu)+pk(1,0)*fv*(1-fu)+pk(0,1)*(1-fv)*fu+pk(1,1)*fv*fu).reshape(-1,3)
    def grid():
        bpy.context.view_layer.update(); M=np.float64(BR.matrix_world); q=PT@M[:3,:3].T+M[:3,3]; return np.stack([q[:,0]*100-(PX-WL),-q[:,2]*100-(PY-WU)],1).reshape(5,17,2).astype(np.float32)
    LI={g:[o for o in bpy.data.objects if o.type=='LIGHT' and o.lightgroup==g] for g in ('room','fire')}
    for k,v in (('room',.92),('fire',2.7)):
        for l in LI[k]: l.data.energy*=v
    for key,p in todo:
        fn=f'{OUT}/{I}_{key}.npz'
        if os.path.exists(fn): continue
        setpose(p); G=grid(); q,m=shot(); a=np.clip(q[...,3:],0,1); o=np.dstack([np.clip(q[...,:3],0,None),a]); ys,xs=np.where(a[...,0]>.003); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        np.savez(fn+'.tmp.npz',a=o[y0:y1,x0:x1].astype(np.float16),o=np.int32([x0,y0,WL,WU]),m=m[y0:y1,x0:x1].astype(np.float16),g=G); os.replace(fn+'.tmp.npz',fn); c+=1
        if c%10==0: print(I,c,len(todo),round((time.time()-t0)/c,2),'s/pose',flush=True)
    print('done',I,c,round(time.time()-t0,1),flush=True)
