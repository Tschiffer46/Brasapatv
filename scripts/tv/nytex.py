# New Year's look: foil party hats, brims without names, dark sweaters with gold and silver.
import os
s0=open('nissetex.py').read(); s0=s0[:s0.index("\nnames=[n.strip()")].replace("f'nt/{n}","f'nn/{n}"); exec(s0)
MID,GOLD,SILV,WINE,EMER,PLUM,PETR,ROSE,IVO,INK=map(lin,('10162c','e0a83a','c9ced6','6d0f28','0d5a3c','4b1a5e','0f5566','d98a78','f3ead6','0a0c14'))
STAR='''....#....
....#....
...###...
#########
.#######.
..#####..
.###.###.
.#.....#.'''
SPARK='''...#...
...#...
.#.#.#.
..###..
#######
..###..
.#.#.#.
...#...
...#...'''
st=lambda c:ch(c)
def foil(i,kind,a,b,c):
    n=1024; y,x=np.mgrid[0:n,0:n].astype(np.float32)/n; big=4
    im=Image.new('L',(n,n)); d=ImageDraw.Draw(im); m2=np.zeros((n,n),np.float32)
    def star(cx,cy,r,p=5,k=.42,sx=1.):
        a0=-np.pi/2; pts=[(cx+sx*(r if q%2==0 else r*k)*np.cos(a0+q*np.pi/p),cy+(r if q%2==0 else r*k)*np.sin(a0+q*np.pi/p)) for q in range(2*p)]
        for o in (-n,0,n): d.polygon([(px+o,py) for px,py in pts],fill=255)
    if kind=='spiral': m=((x*3+y*3.2)%1<.42).astype(np.float32)
    elif kind=='stripe': m=((x*14)%1<.5).astype(np.float32)
    elif kind=='zig': m=((y*7+.55*np.abs(((x*12)%1)*2-1))%1<.42).astype(np.float32)
    elif kind=='rings': m=((y*8)%1<.36).astype(np.float32); m2=((y*8+.42)%1<.09).astype(np.float32)
    else:
        N=9 if kind=='dots' else 7; rr=np.random.default_rng(i)
        for r in range(N):
            cols=max(int(round(12*(1-.55*(1-r/N)))),4)
            for q in range(cols):
                cx=(q+.5*(r%2))/cols*n+rr.uniform(-6,6); cy=(r+.5)/N*n; sx=.62*12/cols
                if kind=='dots': [d.ellipse([cx+o-30*sx*1.15,cy-30,cx+o+30*sx*1.15,cy+30],fill=255) for o in (-n,0,n)]
                else: star(cx,cy,62 if (r+q)%2 else 44,5 if kind=='star' else 4,.42 if kind=='star' else .22,sx)
        m=np.asarray(im).astype(np.float32)/255
    m=cv2.GaussianBlur(np.float32(m),(0,0),1.2)[...,None]; m2=cv2.GaussianBlur(m2,(0,0),1.2)[...,None]
    r=np.random.default_rng(700+i); g=cv2.resize(r.random((n//3,n//3)).astype(np.float32),(n,n),interpolation=cv2.INTER_NEAREST); C=(a*(1-m)+b*m)*(1-m2)+c*m2; C=C*(.80+.32*g[...,None])
    save(f'hat{i}',C,g)
P=lambda *q:list(q)
#    foil pattern, colours, pompom is in nisse2 | brim base, ink | sweater colours, bands
N=[('spiral',INK,GOLD,GOLD,(IVO,WINE),(P(WINE,GOLD),P((None,0,3),(ch(STAR),1,4)))),
   ('star',MID,GOLD,GOLD,(MID,GOLD),(P(IVO,MID,GOLD),P((None,0,2),(ch(SPARK),1,3),(THIN,2,2)))),
   ('stripe',GOLD,WINE,GOLD,(WINE,IVO),(P(INK,GOLD),P((None,0,3),(ch(SNOW),1,2),(THIN,1,2)))),
   ('dots',EMER,GOLD,GOLD,(IVO,EMER),(P(EMER,GOLD,IVO),P((None,0,2),(LICE,1,2)))),
   ('zig',GOLD,INK,GOLD,(INK,GOLD),(P(PLUM,GOLD),P((None,0,3),(ZIG,1,3)))),
   ('rings',WINE,GOLD,IVO,(GOLD,INK),(P(MID,IVO),P((None,0,2),(ch(STAR),1,4)))),
   ('star',PLUM,SILV,GOLD,(IVO,PLUM),(P(INK,SILV),P((None,0,2),(LICE,1,2)))),
   ('spiral',EMER,GOLD,GOLD,(EMER,IVO),(P(IVO,EMER,GOLD),P((None,0,3),(ch(SPARK),1,3)))),
   ('dots',MID,SILV,GOLD,(IVO,MID),(P(PETR,GOLD,IVO),P((None,0,3),(CHK,1,3),(THIN,2,2)))),
   ('stripe',IVO,GOLD,GOLD,(MID,GOLD),(P(WINE,IVO,GOLD),P((None,0,3),(ch(HEART),1,3))))]
if __name__=='__main__':
    import json
    for i,(k,a,b,c,br,(q,u)) in enumerate(N):
        foil(i,k,a,b,c); C,H=yarn(np.zeros((17,72),int),[br[0]],620+i); save(f'brim{i}',C,H*.55); save(f'body{i}',*yarn(bands(34,64,u),q,640+i)); save(f'slv{i}',*yarn(np.zeros((20,24),int),[q[0]],660+i))
    save('sock',*yarn(bands(48,24,[(np.ones((4,1),bool),1,4)]),[INK,GOLD],690))
    y,x=np.mgrid[0:1024,0:256]; t=((x/256*1+y/1024*9)%1); c=np.where((t<.5)[...,None],INK,GOLD); cv2.imwrite('nn/cane.png',(cv2.GaussianBlur(c.astype(np.float32),(0,0),2)[...,::-1]*255).astype(np.uint8))
    json.dump([[list(map(float,b)),list(map(float,k))] for *_,(b,k),_ in N],open('nn/ink.json','w'))
