# The banner and the ten gnomes in every film frame.
import sys,os,numpy as np,cv2,functools
sys.path[:0]=['tool','st']; import comp,look,choreo
from choreo import HOME,FY,FPS
look.Y1=900; look.KR,look.KF,look.WRAP=1.45,2.7,.45; G=comp.G; lum=comp.lum; SPR=os.environ.get('NS','st/ns'); HALF=os.environ.get('HALF','a')
BR,BF,BA=look.load('st/bnf'); BL=np.dstack([BR,BF,BA]).astype(np.float32); BS=look.shadow(BA)
box=comp.L[:,840//G:1900//G,:]; p=lum(box).mean(1); p=cv2.GaussianBlur(p,(0,0),sigmaX=11,sigmaY=.01,borderType=cv2.BORDER_REPLICATE)
k5=np.float32([1,2,3,2,1])/9; p=np.stack([sum(k5[d+2]*p[min(max(i+d,0),len(p)-1)] for d in range(-2,3)) for i in range(len(p))]); p=p[:,360//G:2600//G]
GF=np.clip((p/p.mean(0))**3.0,.5,1.8).astype(np.float32); GF=np.stack([np.interp(np.arange(comp.gw)*G+12,np.arange(360//G,2600//G)*G+12,q) for q in GF]).astype(np.float32)
gr=comp.gain[:,460//G:900//G,130//G:2830//G].mean((1,2)); GR=gr/gr.mean()
yy,xx=np.mgrid[0:440,0:2700].astype(np.float32)
def banner(o,g,f,t,T):
    s=2*np.pi*t/T; v=np.clip((yy-70)/320,0,1.2)**1.3        # hangs still at the cord, sways a little at the bottom in the warm air
    dx=v*(2.6*np.sin(s*17+xx/420)+1.4*np.sin(s*29-xx/260)); dy=v*(1.7*np.sin(s*23+xx/300)+.9*np.sin(s*41+xx/170))
    mx,my=(xx+dx).astype(np.float32),(yy+dy).astype(np.float32); A=cv2.remap(BL[...,:4],mx,my,cv2.INTER_LINEAR); B=cv2.remap(BL[...,4:],mx,my,cv2.INTER_LINEAR)
    ff=cv2.resize(f[None],(3840,1),interpolation=cv2.INTER_LINEAR)[:,130:2830,None]; return look.over(o,A[...,:3],np.dstack([A[...,3:4],B[...,:2]]),B[...,2:3],BS,g,ff)
S={'a':choreo.half_a,'b':getattr(choreo,'half_b',None)}
ACT={}
def act(h,T):
    if h not in ACT: ACT[h]=S[h](T/FPS)
    return ACT[h]
@functools.lru_cache(160)
def sprite(g,h):
    z=np.load(f'{SPR}/{g}_{h}.npz'); d=np.nan_to_num(z['a'].astype(np.float32)); return d,tuple(int(q) for q in z['o'])
SC=.80
def ground(o,x,y,lift,sit,seat):
    k=1-min(lift/70,.65); w=150; a,b=max(int(y)-50,0),min(int(y)+46,2160); xi=int(x)
    if a>=b: return
    Y,X=np.mgrid[a:b,xi-w:xi+w].astype(np.float32); v=o[a:b,xi-w:xi+w]; side=-1 if x<1440 else 1
    if seat: d=.62*np.exp(-(((X-x)/76)**2+((Y-(y+3))/11)**2))
    else: d=.74*k*np.exp(-(((X-x)/(88 if sit else 70))**2+((Y-(y+0))/10)**2))+.36*k*np.exp(-(((X-x-side*24)/98)**2+((Y-(y+12))/20)**2))
    v*=1-np.clip(d,0,.85)[...,None]
def draw(o,g,s,sec,gr,f):
    h,v=s.pose(g,sec); m=s.flat(g,sec); d,(x0,y0,wl,wu)=sprite(g,h); px,py=HOME[g]+m['X'],FY[g]+m['Y']; seat=(g==9)
    ground(o,px,py,m['lift'],v['h']<.1,seat)
    H,W=d.shape[:2]; P=26; X0,Y0=int(np.floor(px))-wl+x0-P,int(np.floor(py-m['lift']))-wu+y0-P-10; X1,Y1=X0+W+2*P,min(Y0+H+2*P+10,2160); X0c,X1c=max(X0,0),min(X1,3840)
    Y,X=np.mgrid[Y0:Y1,X0c:X1c].astype(np.float32); u=X-px; q=(py-m['lift'])-Y        # u: right of the feet, q: above the ground
    a=np.deg2rad(m['rot']); c,sn=np.cos(a),np.sin(a); u,q=u*c-q*sn,u*sn+q*c; sq=m['sq']; q=np.where(q>0,q/sq,q); u=u*np.sqrt(sq); u=u-m['wob']*np.clip((q-215)/230,0,1.2)**2
    r=cv2.remap(d,(u+wl-x0).astype(np.float32),(wu-q-y0).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); al=np.clip(r[...,3:4],0,1); rgb=np.clip(r[...,:3],0,None)
    # the side that faces the fire flickers the most
    dr=1 if px<1440 else -1; w=np.clip(.62+.30*dr*(u/95),.30,.95)[...,None]; near=float(f[min(max(int(px)//G,0),len(f)-1)]); ff=.5*near+.5*float(f[600//G:2300//G].mean())
    c=rgb*(gr*(1-w)+ff*w)/np.maximum(al,1e-3); c=c/(1+.35*c); c=cv2.pow(c,1/2.2); b=o[Y0:Y1,X0c:X1c]
    qb=cv2.resize(b*(1-al),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA); wr=np.clip(cv2.resize(cv2.GaussianBlur(qb,(0,0),1.6)*.5+cv2.GaussianBlur(qb,(0,0),4)*.3,(b.shape[1],b.shape[0])),0,1); c=1-(1-c)*(1-.42*wr); b[:]=b*(1-al)+c*al
def blob(o,x,y,r,col,al,soft=1.):
    R=int(r*1.6+3); xi,yi=int(x),int(y); a,b,c,d=max(yi-R,0),min(yi+R+1,2160),max(xi-R,0),min(xi+R+1,3840)
    if a>=b or c>=d: return
    Y,X=np.mgrid[a:b,c:d].astype(np.float32); q=np.sqrt((X-x)**2+(Y-y)**2)/r; m=np.clip((1.12-q)/(.24*soft),0,1)*al; sh=np.clip(1.04-.34*((X-x)*(.5 if x>1440 else -.5)+(Y-y)*.75)/r*.9-.12*q*q,.45,1.15); v=o[a:b,c:d]; v[:]=v*(1-m[...,None])+np.clip(np.float32(col)*sh[...,None],0,1)*m[...,None]
from PIL import Image,ImageDraw,ImageFont
FT='st/fonts/fontsource-pacifico-5.3.1/package/files/pacifico-latin-400-normal.woff'
def zed(k): im=Image.new('L',(120,140)); ImageDraw.Draw(im).text((20,8),'z',font=ImageFont.truetype(FT,k),fill=255); return cv2.GaussianBlur(np.asarray(im).astype(np.float32)/255,(0,0),1.1)
ZI=[zed(k) for k in (38,52,68)]; SNOW=(.62,.80,.93)
def effects(o,s,sec):
    for e in s.fx:
        kind,t0=e[0],e[1]; u=sec-t0
        if kind in ('throw','drop') and 0<=u<e[2]:
            q=u/e[2]; (xa,ya),(xb,yb)=e[3],e[4]; x=xa+(xb-xa)*q; y=ya+(yb-ya)*(q if kind=='throw' else q*q)-(4*e[5]*q*(1-q) if kind=='throw' else 0); blob(o,x,y,26,SNOW,1)
        if kind in ('puff','sneeze') and 0<=u<1.1:
            if kind=='puff': x0,y0=e[2],e[3]; n,sp,rr=34,190,8
            else: x0,y0=HOME[e[2]],FY[e[2]]-125; n,sp,rr=16,120,5
            r=np.random.default_rng(int(t0*10)); an=r.uniform(0,2*np.pi,n); ve=r.uniform(.3,1,n)*sp; sz=r.uniform(.4,1.15,n)*rr
            if kind=='puff' and u<.35: blob(o,x0,y0,30+90*u,SNOW,.75*(1-u/.35),5)
            for q in range(n): blob(o,x0+np.cos(an[q])*ve[q]*u,y0+np.sin(an[q])*ve[q]*u*.8-70*u+330*u*u,sz[q],SNOW,(1-(u/1.1)**2)*(.95 if kind=='puff' else .55),1.4)
        if kind=='zz' and 0<=u<e[2]-t0:
            g=e[3]; al0=min(u/1.,1,(e[2]-t0-u)/.4)
            for q0 in range(3):
                q=(u/3.2+q0/3)%1
                if u<q*3.2: continue
                al=al0*.85*np.sin(np.pi*q); x=int(HOME[g]+34+58*q+11*np.sin(q*7)); y=int(FY[g]-430-150*q); z=ZI[min(int(q*3),2)]; v=o[y:y+140,x:x+120]; v[:]=v*(1-al*z[...,None])+np.float32([.66,.86,1.])*al*z[...,None]
IDLE=[(27,11),(24,9),(29,13),(21,7),(26,12),(23,10),(28,8),(25,14),(22,9),(27,10)]
def frame(i,j,a,t,T,half=None):
    o=comp.frame(i,j,a,t,T).astype(np.float32); f,g=GF[i],GR[i]
    if j>=0: f=f*(1-a)+GF[j]*a; g=g*(1-a)+GR[j]*a
    o=banner(o,float(g),f,t,T); s=act(half or HALF,T); sec=t/FPS
    if not getattr(s,'idle',0):
        s.idle=1
        for q,(n,m) in enumerate(IDLE): s.add(q,-1,1e9,lambda u,n=n,m=m,q=q:dict(sq=1+.006*np.sin(2*np.pi*(n*(u-1)*FPS/T+q*.21)),rot=.45*np.sin(2*np.pi*(m*(u-1)*FPS/T+q*.37)),wob=1.8*np.sin(2*np.pi*(m*(u-1)*FPS/T+q*.37-.12))))
    for q in sorted(range(10),key=lambda q:(s.flat(q,sec)['Y'] if q!=9 else -5,-abs(q-4.5))): draw(o,q,s,sec,float(g),f)
    effects(o,s,sec); return np.clip(o,0,1)
if __name__=='__main__':
    import time; sq=np.load('r/seq.npy'); T=len(sq); out=[]; full=sys.argv[1]=='full'
    for sec in map(float,sys.argv[2:]):
        k=int(round(sec*24))%T; t0=time.time(); o=frame(int(sq[k][0]),int(sq[k][1]),np.float32(sq[k][2]),k,T); print(sec,round(time.time()-t0,2),flush=True); out.append(o if full else cv2.resize(o[1540:2160,260:2760],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    if full: cv2.imwrite('st/full.png',(out[0]*255+.5).astype(np.uint8))
    else: cv2.imwrite('st/m.png',(np.vstack(out)*255+.5).astype(np.uint8))
