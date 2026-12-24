# The banner on the mantel: a knitted sheet hanging from a cord, pompoms along the bottom, a bow at each end.
import bpy,sys; bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('kit.py').read())
args=dict(a.split('=') for a in sys.argv[1:]); LOOK=args.get('look','jul'); TD=os.path.abspath(dict(jul='ntb',ny='nn')[LOOK])+'/'; NY=LOOK=='ny'; PCT=int(args.get('pct',100)); SPP=int(args.get('spp',64)); OUT=args.get('out','bn')
X0,X1,Y0,Y1=130,2830,460,900
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=5
sc.render.film_transparent=True; sc.render.resolution_x=X1-X0; sc.render.resolution_y=Y1-Y0; sc.render.resolution_percentage=PCT; sc.render.use_persistent_data=True
sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=(X1-X0)/100; cam.location=((X0+X1)/200,-30,-(Y0+Y1)/200); cam.rotation_euler=(math.pi/2,0,0)
A,B,HT=2.35,27.05,2.72; mid=(A+B)/2; half=(B-A)/2; PIN=np.linspace(A,B,8)
def top(x):     # hangs from eight pins, a little lower towards the middle
    q=(x-A)/(PIN[1]-PIN[0]); return -5.20-.26*(1-((x-mid)/half)**2)-.10*math.sin(math.pi*(q%1))
def cloth(x,v):
    d=min(abs(x-p) for p in PIN); f=.13*math.sin(x*1.55+1.2*noise.noise((x*.4,0,1)))+.07*math.sin(x*3.4+2)
    y=-.62-(.25+.75*v)*f*(.45+.55*min(d/.9,1))-.16*v+.05*noise.noise((x*.9,v*2.2,4)); return np.array([x+.02*noise.noise((x,v*2,8)),y,top(x)-v*HT*(1+.012*math.sin(x*1.1))+.02*noise.noise((x*1.3,v,5))])
nx,nz=620,34; V=[];F=[];UV=[]
for k in range(nz+1):
    for q in range(nx+1): V.append(cloth(A+(B-A)*q/nx,k/nz))
for k in range(nz):
    for q in range(nx):
        a=k*(nx+1)+q; F.append((a,a+nx+1,a+nx+2,a+1)); u,v=q/nx,1-k/nz; UV+=[(u,v),(u,v-1/nz),(u+1/nx,v-1/nz),(u+1/nx,v)]
o=mesh('bann',V,F,UV,wool('bann','bann.png','bannh.png',depth=.030)); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.10; so.offset=-1
os.makedirs(OUT,exist_ok=True); np.save(f'{OUT}/grid.npy',np.float32([[(lambda p:(p[0]*100-X0,-p[2]*100-Y0))(cloth(A+(B-A)*u,1-v)) for u in np.linspace(.09,.91,65)] for v in np.linspace(.94,.06,7)]))
def pipe(name,P,r,mat):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; sp=cu.splines.new('POLY'); sp.points.add(len(P)-1)
    for b,p in zip(sp.points,P): b.co=(*p,1)
    o=bpy.data.objects.new(name,cu); o.data.materials.append(mat); sc.collection.objects.link(o); return o
# twisted cord along the top, and hems
cream=plain('cord',(.72,.60,.42),.9); gold=plain('gold',(.62,.36,.07),.6)
for ph,m in ((0,cream),(math.pi,gold)):
    pipe('cord',[(x,cloth(x,0)[1]-.02+.045*math.cos(x*15+ph),top(x)+.03+.045*math.sin(x*15+ph)) for x in np.linspace(A-.25,B+.25,2600)],.050,m)
def fluff(name,c,R,rgb,n=3600,seed=1):
    r=np.random.default_rng(seed); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; ln=r.uniform(.8,1,(n,1))*R; P=np.stack([np.array(c)+d*ln*q+r.normal(size=(n,3))*.012*q for q in (0,.35,.7,1)],1)
    h=bpy.data.hair_curves.new(name); h.add_curves([4]*n); h.attributes['position'].data.foreach_set('vector',np.float32(P).ravel()); ra=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.float32([.0075,.0075,.006,.003]),n))
    o=bpy.data.objects.new(name,h); sc.collection.objects.link(o); m=bpy.data.materials.get('f%s'%(rgb,)) or plain('f%s'%(rgb,),rgb,.9); o.data.materials.append(m)
N=27
for i in range(N):
    x=A+.30+(B-A-.6)*i/(N-1); p=cloth(x,1); fluff(f'p{i}',(p[0],p[1]-.03,p[2]-.17),.20,([(.80,.52,.12),(.60,.62,.66)][i%2:][:1]*4 if NY else [(.80,.72,.56),(.05,.24,.09),(.80,.72,.56),(.78,.50,.10)])[i%4],seed=i)
red=plain('bow',(.72,.46,.12) if NY else (.02,.13,.05),.85); nut=plain('nut',(.72,.46,.12) if NY else (.025,.16,.06),.85)
def ball(p,s,mat,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=1,location=p,rotation=rot); o=bpy.context.object; o.scale=s; o.data.materials.append(mat)
    for q in o.data.polygons: q.use_smooth=True
for x in (A+.05,B-.05):
    z=top(x)+.02
    for s in (-1,1): ball((x+s*.30,-1.02,z+.06),(.31,.13,.19),red,(0,s*-.35,0)); ball((x+s*.16,-.98,z-.36),(.10,.05,.36),red,(0,s*-.30,0))
    ball((x,-1.10,z),(.11,.11,.12),nut)
for x in PIN[1:-1]:      # wooden pegs hold it to the cord
    p=cloth(x,0); bpy.ops.mesh.primitive_cube_add(size=1,location=(x,p[1]-.10,top(x)-.04)); o=bpy.context.object; o.scale=(.13,.14,.46); o.rotation_euler=(0,.05*math.sin(x*7),0); bv=o.modifiers.new('b','BEVEL'); bv.width=.03; bv.segments=3; o.data.materials.append(plain('peg',(.42,.24,.10),.7))
s=open('scene.py').read(); exec(s[s.index("slab(1.9,27.7,0,1.6,-7.15"):s.index("def area")]); exec(s[s.index("W=(1"):s.index("for nm,ls in sets")])
for nm in sets:
    for k,ls in sets.items():
        for l in ls: l.hide_render=(k!=nm)
    f=os.path.abspath(f'{OUT}/{nm}.exr'); sc.render.filepath=f; bpy.ops.render.render(write_still=True)
    i=bpy.data.images.load(f,check_existing=False); i.colorspace_settings.name='Non-Color'; w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); np.save(f[:-4]+'.npy',a.reshape(h,w,4)[::-1][...,[2,1,0,3]]); os.remove(f); print('done',nm,flush=True)
