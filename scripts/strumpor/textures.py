# Knitted textures for the stockings: one colour map and one height map per stocking (leg) and per cuff.
# A "chart" is a small grid with one entry per stitch, exactly like a paper knitting pattern.
import numpy as np, cv2, sys
from PIL import Image, ImageDraw, ImageFont
rng=np.random.default_rng(24)
SX,SY=24,20                     # pixels per stitch
def lin(h): c=np.array([int(h[i:i+2],16) for i in (0,2,4)])/255.; return c
RED,GRN,CRM,BUR,PIN,GLD=map(lin,('b3161b','1f6b38','efe3cc','7a1022','2b7f6e','d8a13a'))
SNOW='''.......#.......
....#..#..#....
.....#.#.#.....
.#....###....#.
..##...#...##..
...##..#..##...
..#..#.#.#..#..
####..###..####
..#..#.#.#..#..
...##..#..##...
..##...#...##..
.#....###....#.
.....#.#.#.....
....#..#..#....
.......#.......'''
HEART='''..##.##.
.#######
.#######
..#####.
...###..
....#...'''
TREE='''......#.......
.....###......
....#####.....
.....###......
....#####.....
...#######....
....#####.....
...#######....
..#########...
......#.......
......#.......'''
DEER='''..#.#.....#...
..###.....#.#.
...#......###.
..###......#..
.####.........
...########...
...########...
...########...
...#.#..#.#...
...#.#..#.#...
...#.#..#.#...'''
STAR='''...#....
...#....
..###...
#######.
..###...
..#.#...
.#...#..
........'''
ch=lambda s:np.array([[c=='#' for c in r] for r in s.split('\n')])
ZIG=ch('#...\n.#.#\n..#.'); DOT=ch('....\n.#..\n....\n...#'); CHK=ch('##..\n##..\n..##\n..##'); LINE=ch('#'); LICE=ch('........\n..#.....\n........\n......#.')
def tile(c,cols,centre):        # repeat sideways with one motif centred on the front
    w=c.shape[1]; off=(centre-w//2)%w; return np.stack([c[:,(i-off)%w] for i in range(cols)],1)
def stitches(rows,cols):
    """Height of stockinette: every stitch is a V made of two leaning strands."""
    y,x=np.mgrid[0:SY,0:SX].astype(np.float32); u=(x+.5)/SX; v=(y+.5)/SY; h=np.zeros((SY,SX),np.float32)
    for side in (0,1):
        for dv in (-1,0,1):
            uu=(u if side==0 else 1-u)-.25; vv=v+dv-.5
            a=np.arctan2(1.0,.36); p=uu*np.sin(a)-vv*np.cos(a)*.8; q=uu*np.cos(a)+vv*np.sin(a)
            h=np.maximum(h,np.sqrt(np.clip(1-(p/.25)**2-(q/.80)**2,0,1)))
    fib=1+.10*np.sin((x*1.9+y*.8)*2.1); H=np.tile(h*fib,(rows,cols))
    return H
def warp(a,amp,seed):           # hand-knitted, not machine-made
    r=np.random.default_rng(seed); H,W=a.shape[:2]
    f=[cv2.resize(r.normal(size=(H//60+2,W//60+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*amp for _ in (0,1)]
    y,x=np.mgrid[0:H,0:W].astype(np.float32); return cv2.remap(a,x+f[0],y+f[1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def yarn(grid,pal,seed):        # grid of colour numbers -> colour and height images
    rows,cols=grid.shape; r=np.random.default_rng(seed)
    c=np.array(pal)[grid]*(1+r.normal(0,.035,(rows,cols,1))); C=np.repeat(np.repeat(c,SY,0),SX,1).astype(np.float32)
    H=stitches(rows,cols); n=cv2.GaussianBlur(r.normal(size=H.shape).astype(np.float32),(0,0),1.0); C*=(1+.16*n[...,None])*(.50+.50*H[...,None]**.7)
    return warp(np.clip(C,0,1),1.6,seed),warp(H,1.6,seed)
COLS,ROWS,FR=56,84,28
def leg(i,base,a,b,motif,edge,fill,heel):
    g=np.zeros((ROWS,COLS),int); y=13
    def put(c,col,gap=1):
        nonlocal y; t=tile(c,COLS,FR); n=len(t); g[y:y+n][t]=col; y+=n+gap
    put(LINE,1,0); put(LINE,1,1); put(edge,2,1); put(LINE,1,2); put(motif,1,2); put(LINE,1,1); put(edge,2,1); put(LINE,1,3)
    if fill is not None:
        t=np.tile(tile(fill,COLS,FR),(20,1)); n=ROWS-y; g[y:][t[:n]]=1
    return g,[base,a,b],heel
D=[(RED,CRM,CRM,ch(SNOW),ZIG,LICE,CRM),(GRN,CRM,RED,ch(HEART),CHK,DOT,RED),(CRM,RED,GRN,ch(TREE),ZIG,LICE,RED),(BUR,CRM,GLD,ch(STAR),CHK,LICE,CRM),
   (CRM,GRN,RED,ch(SNOW),CHK,DOT,GRN),(RED,CRM,GRN,ch(DEER),ZIG,None,CRM),(GRN,CRM,CRM,ch(SNOW),ZIG,LICE,CRM),(CRM,RED,RED,ch(HEART),CHK,LICE,RED),
   (RED,CRM,GLD,ch(TREE),CHK,DOT,GRN),(GRN,CRM,GLD,ch(DEER),ZIG,None,RED)]
names=[n.strip() for n in open('names.txt') if n.strip()]
F=sys.argv[1] if len(sys.argv)>1 else 'fonts/fontsource-pacifico-5.3.1/package/files/pacifico-latin-400-normal.woff'
for i,(n,d) in enumerate(zip(names,D)):
    g,pal,heel=leg(i,*d); C,H=yarn(g,pal,i)
    hc,_=yarn(np.zeros((ROWS,COLS),int),[heel],100+i)   # the same yarn in the heel and toe colour, mixed in by the mesh
    for nm,a in (('leg',C),('heel',hc)): cv2.imwrite(f'tex/{nm}{i}.png',(a[...,::-1]*255+.5).astype(np.uint8))
    cv2.imwrite(f'tex/legh{i}.png',(np.clip(H,0,1)*65535).astype(np.uint16))
    # cuff: cream (or red on the cream ones) with the name embroidered on top
    base,ink=(CRM,(RED if i%2==0 else GRN)); 
    if d[0] is CRM: base,ink=((RED,CRM) if d[1] is RED else (GRN,CRM))
    cr,cc=17,72; C,H=yarn(np.zeros((cr,cc),int),[base],200+i); h,w=H.shape
    big=3; im=Image.new('L',(w*big,h*big)); dr=ImageDraw.Draw(im); front=w*.365*big; size=215*big
    while True:
        f=ImageFont.truetype(F,int(size)); x0,y0,x1,y1=dr.textbbox((0,0),n,font=f)
        if x1-x0<=front and y1-y0<=h*.80*big: break
        size*=.97
    dr.text((w*big/2-(x0+x1)/2,h*big*.50-(y0+y1)/2),n,font=f,fill=255,stroke_width=int(2.2*big),stroke_fill=255)
    m=cv2.resize(np.asarray(im),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    dist=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); y,x=np.mgrid[0:h,0:w]; th=.80+.20*np.sin((x*.9+y*.45)*1.25)
    pad=np.clip(dist/9,0,1)**.5*th; sh=cv2.GaussianBlur(m,(0,0),5)*(1-m)
    C=C*(1-.55*sh[...,None]); C=C*(1-m[...,None])+ink*(.62+.38*th[...,None])*m[...,None]; H=H*.55*(1-m)+m*(.55+.45*pad)
    cv2.imwrite(f'tex/cuff{i}.png',(np.clip(C,0,1)[...,::-1]*255+.5).astype(np.uint8)); cv2.imwrite(f'tex/cuffh{i}.png',(np.clip(H,0,1)*65535).astype(np.uint16)); print(n,int(size/big),h,w)
