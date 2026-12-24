# The film without words, and the track that tells the TV where the words go.
# For every film frame and every label (ten hats and the banner) the track holds:
#   mesh   where a grid over the wool lands on the screen
#   light  how the wool is lit there (linear RGB before the wool's own colour) and how much the flames glow over it
#   vis    how much of the wool is in sight: hands, noses, neighbours and snow can cover a name
import sys,os,json,zlib,numpy as np,cv2
LOOK=os.environ.get('LOOK','jul'); os.environ.setdefault('NS',dict(jul='st/ns2',ny='st/ns3')[LOOK])
sys.path[:0]=['tool','st']; import look,choreo; _l=look.load; look.load=lambda d:_l(dict(jul='st/bnj',ny='st/bnn')[LOOK])
import nissar as N,comp; from nissar import HOME,FY,FPS; G=comp.G; N.S['c']=choreo.half_c
SH=float(os.environ.get('SH','.023'))      # the wool's sheen: a little of the light bounces off without taking its colour
lin=lambda c:np.float32(np.where(np.float64(c)<=.04045,np.float64(c)/12.92,((np.float64(c)+.055)/1.055)**2.4))
GU,GV=np.linspace(.27,.73,17),np.linspace(.95,.05,5); VW,VH=92,24; LW,LH=24,6; BC,BRW=65,7; BLW,BLH=64,6
TD=dict(jul='st/ntb/',ny='st/nn/')[LOOK]
ALB=[lin(cv2.imread(f'{TD}brim{i}.png').astype(np.float32)/255).reshape(-1,3).mean(0) for i in range(10)]      # BGR, linear, the wool itself
def up(g,w,h):      # a grid of points resampled at pixel centres of a w x h map over the same area
    H,W=g.shape[:2]; x=(np.arange(w)+.5)/w*(W-1); y=(np.arange(h)+.5)/h*(H-1); X,Y=np.meshgrid(x.astype(np.float32),y.astype(np.float32)); return cv2.remap(np.float32(g),X,Y,cv2.INTER_LINEAR)
uv_v=up(np.dstack(np.meshgrid(GU,GV)),VW,VH)
class Lab: pass
ACTIVE=[]           # labels drawn so far in this frame, so that whatever comes later can cover them
def cover(a,b,c,d,al):      # something with this opacity was drawn on rows a:b, columns c:d
    for L in ACTIVE:
        p,q,r,s=max(a,L.y0),min(b,L.y1),max(c,L.x0),min(d,L.x1)
        if p<q and r<s: L.see[p-L.y0:q-L.y0,r-L.x0:s-L.x0]*=1-al[p-a:q-a,r-c:s-c]
_b=N.blob
def blob(o,x,y,r,col,al,soft=1.):
    _b(o,x,y,r,col,al,soft); R=int(r*1.6+3); xi,yi=int(x),int(y); a,b,c,d=max(yi-R,0),min(yi+R+1,2160),max(xi-R,0),min(xi+R+1,3840)
    if a<b and c<d: Y,X=np.mgrid[a:b,c:d].astype(np.float32); q=np.sqrt((X-x)**2+(Y-y)**2)/r; cover(a,b,c,d,np.clip((1.12-q)/(.24*soft),0,1)*al)
N.blob=blob
_z={}
def extra(g,h):
    if (g,h) not in _z:
        if len(_z)>200: _z.clear()
        z=np.load(f'{N.SPR}/{g}_{h}.npz'); _z[g,h]=(np.nan_to_num(z['m'].astype(np.float32)),z['g']) if 'm' in z.files else None
    return _z[g,h]
def draw(o,g,s,sec,gr,f):       # nissar.draw, and it remembers the brim
    h,v=s.pose(g,sec); m=s.flat(g,sec); d,(x0,y0,wl,wu)=N.sprite(g,h); px,py=HOME[g]+m['X'],FY[g]+m['Y']; N.ground(o,px,py,m['lift'],v['h']<.1,g==9)
    H,W=d.shape[:2]; P=26; X0,Y0=int(np.floor(px))-wl+x0-P,int(np.floor(py-m['lift']))-wu+y0-P-10; X1,Y1=X0+W+2*P,min(Y0+H+2*P+10,2160); X0c,X1c=max(X0,0),min(X1,3840)
    Y,X=np.mgrid[Y0:Y1,X0c:X1c].astype(np.float32); u=X-px; q=(py-m['lift'])-Y; a=np.deg2rad(m['rot']); c,sn=np.cos(a),np.sin(a); u,q=u*c-q*sn,u*sn+q*c; sq=m['sq']; q=np.where(q>0,q/sq,q); u=u*np.sqrt(sq); u=u-m['wob']*np.clip((q-215)/230,0,1.2)**2
    mx,my=(u+wl-x0).astype(np.float32),(wu-q-y0).astype(np.float32); r=cv2.remap(d,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); al=np.clip(r[...,3:4],0,1); rgb=np.clip(r[...,:3],0,None)
    dr=1 if px<1440 else -1; w=np.clip(.62+.30*dr*(u/95),.30,.95)[...,None]; near=float(f[min(max(int(px)//G,0),len(f)-1)]); ff=.5*near+.5*float(f[600//G:2300//G].mean())
    lit=rgb*(gr*(1-w)+ff*w)/np.maximum(al,1e-3); c1=lit/(1+.35*lit); c1=cv2.pow(c1,1/2.2); b=o[Y0:Y1,X0c:X1c]
    qb=cv2.resize(b*(1-al),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA); wr=np.clip(cv2.resize(cv2.GaussianBlur(qb,(0,0),1.6)*.5+cv2.GaussianBlur(qb,(0,0),4)*.3,(b.shape[1],b.shape[0])),0,1); c1=1-(1-c1)*(1-.42*wr); b[:]=b*(1-al)+c1*al
    cover(Y0,Y1,X0c,X1c,al[...,0]); e=extra(g,h)
    if e is None: return
    M=cv2.remap(e[0],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); L=Lab(); L.g=g; L.y0,L.y1,L.x0,L.x1=Y0,Y1,X0c,X1c; L.see=np.ones(M.shape[:2],np.float32); L.M=M; L.lit=lit; L.wr=wr
    k=e[1]; u1,q1=k[...,0]-wl,wu-k[...,1]; u1=(u1+m['wob']*np.clip((q1-215)/230,0,1.2)**2)/np.sqrt(sq); q1=np.where(q1>0,q1*sq,q1); L.mesh=np.stack([px+u1*c+q1*sn,py-m['lift']-(-u1*sn+q1*c)],-1); ACTIVE.append(L)
def enc(l): return (np.sqrt(np.clip(l/8,0,1))*255+.5).astype(np.uint8)
def label(L):
    p=up(L.mesh,VW,VH)-np.float32([L.x0,L.y0]); s=cv2.remap(np.dstack([L.M,L.see]),p[...,0],p[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); a=s[...,2]; q=s[...,:2]/np.maximum(a,1e-3)[...,None]
    ok=(np.abs(q[...,0]-uv_v[...,0])<.022)&(np.abs(q[...,1]-uv_v[...,1])<.09); vis=np.clip(a*s[...,3]*ok,0,1)
    # Where the wool is hidden its light comes from the nearest wool in sight. A wide blur, done small: at full size it took two thirds of the film's time.
    H,W=L.see.shape; m=L.M[...,2:3]; far=np.dstack([cv2.resize(cv2.GaussianBlur(cv2.resize(z,(W//6,H//6),interpolation=cv2.INTER_AREA),(0,0),5),(W,H),interpolation=cv2.INTER_LINEAR) for z in (np.dstack([L.lit*m,m]),L.wr*m)])[...,[0,1,2,4,5,6,3]]
    w=L.M[...,2]*L.see; k=cv2.GaussianBlur(np.dstack([L.lit*w[...,None],L.wr*w[...,None],w]),(0,0),4)+1e-6*far
    p=up(L.mesh,LW,LH)-np.float32([L.x0,L.y0]); k=cv2.remap(k,p[...,0],p[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); k=k/np.maximum(k[...,6:7],1e-9)
    li=np.dstack([enc((k[...,:3]/(ALB[L.g]+SH))[...,::-1]),(np.clip(k[...,3:6].mean(-1),0,1)*255+.5).astype(np.uint8)]); return L.mesh,li,(vis*255+.5).astype(np.uint8)
# the banner: its wool is lit by the still room and by the flickering fire
BG=np.load(dict(jul='st/bnj',ny='st/bnn')[LOOK]+'/grid.npy'); BALB=lin(np.load(TD+'bannalb.npy'))       # RGB
def _bann():     # least squares per spot: which light explains the colours of the wool around it
    w,h=413,51; p=up(BG,w,h); al=cv2.remap(N.BL[...,6],p[...,0],p[...,1],cv2.INTER_LINEAR); u=.09+.82*(np.arange(w)+.5)/w; v=.94-.88*(np.arange(h)+.5)/h; X,Y=np.meshgrid((u*504-.5).astype(np.float32),((1-v)*58-.5).astype(np.float32)); A=cv2.remap(BALB,X,Y,cv2.INTER_LINEAR)[...,::-1]+SH; out=[]
    for k in (slice(0,3),slice(3,6)):
        x=cv2.remap(cv2.blur(N.BL[...,k],(5,5)),p[...,0],p[...,1],cv2.INTER_LINEAR); B=lambda q:cv2.GaussianBlur(q*al[...,None],(0,0),5); out.append(cv2.resize(B(x*A)/B(A*A),(BLW,BLH),interpolation=cv2.INTER_AREA))
    return up(BG,BLW,BLH),out[0],out[1]
def banner_label(g,f,t,T,o):
    s=2*np.pi*t/T; xx,yy=BG[...,0],BG[...,1]; v=np.clip((yy-70)/320,0,1.2)**1.3; dx=v*(2.6*np.sin(s*17+xx/420)+1.4*np.sin(s*29-xx/260)); dy=v*(1.7*np.sin(s*23+xx/300)+.9*np.sin(s*41+xx/170))
    p,r,fi=BL_; ff=np.interp(p[...,0]+130,np.arange(len(f))*G+G/2,f)[...,None]; L=(r*look.KR*g+fi*look.KF*ff)[...,::-1]
    return np.stack([xx-dx+130,yy-dy+look.Y0],-1),np.dstack([enc(L),np.zeros((BLH,BLW),np.uint8)])
BL_=_bann()
def frame(i,j,a,t,T,half):
    o=comp.frame(i,j,a,t,T).astype(np.float32); f,g=N.GF[i],N.GR[i]
    if j>=0: f=f*(1-a)+N.GF[j]*a; g=g*(1-a)+N.GR[j]*a
    o=N.banner(o,float(g),f,t,T); s=N.act(half,T); sec=t/FPS; ACTIVE.clear(); bl=banner_label(float(g),f,t,T,o)
    if not getattr(s,'idle',0):
        s.idle=1
        for q,(n,m) in enumerate(N.IDLE): s.add(q,-1,1e9,lambda u,n=n,m=m,q=q:dict(sq=1+.006*np.sin(2*np.pi*(n*(u-1)*FPS/T+q*.21)),rot=.45*np.sin(2*np.pi*(m*(u-1)*FPS/T+q*.37)),wob=1.8*np.sin(2*np.pi*(m*(u-1)*FPS/T+q*.37-.12))))
    for q in sorted(range(10),key=lambda q:(s.flat(q,sec)['Y'] if q!=9 else -5,-abs(q-4.5))): draw(o,q,s,sec,float(g),f)
    N.effects(o,s,sec); return np.clip(o,0,1),{L.g:label(L) for L in ACTIVE},bl
def pack(lab,bl):       # one frame as bytes: meshes in eighths of a film pixel, then lights, then what is in sight
    z=lambda s,t:np.zeros(s,t); q=lambda m:np.clip(np.round(m*8),-32768,32767).astype('<i2')
    ms=[q(lab[g][0]) if g in lab else z((5,17,2),'<i2') for g in range(10)]; li=[lab[g][1] if g in lab else z((LH,LW,4),np.uint8) for g in range(10)]; vi=[lab[g][2] if g in lab else z((VH,VW),np.uint8) for g in range(10)]
    return b''.join(m.tobytes() for m in ms)+q(bl[0]).tobytes()+b''.join(x.tobytes() for x in li)+bl[1].tobytes()+b''.join(x.tobytes() for x in vi)
SIZE=10*5*17*4+BRW*BC*4+10*LH*LW*4+BLH*BLW*4+10*VH*VW
