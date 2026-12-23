# The gnomes in every film frame. Every movement starts and ends inside the loop, or repeats a whole
# number of times in it, so the last frame still runs into the first.
import sys,os,numpy as np,cv2
sys.path[:0]=['tool','st']; import stock,gput
from PIL import Image,ImageDraw,ImageFont
gput.KR,gput.KF=.92,2.7
D=os.environ.get('GN','st/gnf'); S=[gput.load(D,i) for i in range(5)]; P=gput.P; FPS=24
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
env=lambda s,a,b,u=.35,v=.35:float(sm((s-a)/u)*sm((b-s)/v))          # fades in at a and out at b
class Pose:
    def __init__(p): p.rot=p.lift=p.wob=0.; p.sq=1.; p.arm=0.; p.leg=[0.,0.]
def hop(p,s,t0,h=34,d=.40):    # crouch, jump, land, and the hat swings on for a while
    u=s-t0
    if -.24<u<0: p.sq*=1-.085*np.sin(np.pi*(u+.24)/.24)
    elif 0<=u<d: p.lift+=4*h*(u/d)*(1-u/d); p.sq*=1+.035*np.sin(np.pi*u/d)
    elif d<=u<d+.26: p.sq*=1-.095*np.sin(np.pi*(u-d)/.26)
    if d<=u<d+1.9: q=u-d; p.wob+=24*np.exp(-2.6*q)*np.sin(2*np.pi*2.4*q)
def poses(t,T):
    s=t/FPS; w=lambda n,f=0.:np.sin(2*np.pi*(n*t/T+f)); G=[Pose() for _ in range(5)]
    for i,(n,m) in enumerate(((27,11),(24,9),(29,13),(21,7),(26,12))):
        G[i].sq*=1+.0065*w(n,i*.21); G[i].rot+=.55*w(m,i*.37); G[i].wob+=2.2*w(m,i*.37-.12)
    waver,cane,toaster,sleeper,sitter=G
    for a,b in ((4,7.6),(36,39.2),(61,64.6)): e=env(s,a,b); waver.arm+=e*(9+20*np.sin(2*np.pi*1.7*(s-a))); waver.rot-=1.6*e; waver.wob+=5*e*np.sin(2*np.pi*1.7*(s-a)-1)
    for a in (14.0,14.62,50.0,50.62): hop(cane,s,a)
    toaster.arm+=1.6*w(16)
    for a in (22.5,55.5):       # holds the marshmallow a little too close, and snatches it back
        e=float(sm((s-a)/1.6)*(1-sm((s-a-3.4)/.16))); toaster.arm+=6.5*e; toaster.rot+=2.4*e; u=s-a-3.4
        if 0<u<2.2: toaster.arm-=11*np.exp(-2.4*u)*abs(np.sin(2*np.pi*1.1*u+.4))
        hop(toaster,s,a+3.45,42)
    for a in (10.0,10.55,11.1,42.0,42.5): sleeper.arm+=6*np.exp(-((s-a)/.10)**2)      # changes channel on the fire
    z=0
    for a,b in ((17,32),(45,59)):   # dozes off, wakes with a start
        e=float(sm((s-a)/6.5)*(1-sm((s-b)/.18))); z=max(z,e*(s>a+3.5)*sm((s-a-3.5)/2)); sleeper.rot+=e*(7.0+1.3*np.sin(2*np.pi*(s-a)/3.4)); sleeper.wob+=e*4; sleeper.arm-=e*15; sleeper.sq*=1+e*.014*np.sin(2*np.pi*(s-a)/3.4)
        hop(sleeper,s,b+.05,46); hop(sitter,s,b+.30,20,.32)
    sitter.leg=[.5+.5*w(41),.5+.5*w(41,.5)]; sitter.rot+=1.1*w(20,.1)
    for r in (69.0,72.2):           # the wave
        for i,g in enumerate(G): hop(g,s,r+.38*i,44 if i<4 else 26)
        waver.arm+=14*env(s,r-.1,r+.9); 
    return G,z
ZF=[ImageFont.truetype('st/fonts/fontsource-pacifico-5.3.1/package/files/pacifico-latin-400-normal.woff',k) for k in (42,56,72)]
def zed(k):
    im=Image.new('L',(120,140)); ImageDraw.Draw(im).text((20,8),'z',font=ZF[k],fill=255); return cv2.GaussianBlur(np.asarray(im).astype(np.float32)/255,(0,0),1.1)
ZI=[zed(k) for k in range(3)]
def warp(L,mx,my):
    mx,my=np.float32(mx),np.float32(my)
    a=cv2.remap(L[...,:4],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); b=cv2.remap(L[...,4:],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); r=np.dstack([a,b]); np.clip(r,0,None,out=r); r[...,6]=np.minimum(r[...,6],1); return r
PIV={0:(-.72,1.10),1:None,2:(.70,1.10),3:(-.72,1.12)}
PAD=70
def draw(o,i,p,gr,gf):
    (x0,x1,y0,y1),L=S[i]; px,py,sc,_=P[i]; gput.ground(o,i,p.lift)
    X0,X1,Y0,Y1=x0-PAD,x1+PAD,y0-PAD,min(y1+6,2160); yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32); b=o[Y0:Y1,X0:X1]
    seat=py; x=xx-px; h=seat-(yy+p.lift); a=np.deg2rad(p.rot); c,s=np.cos(a),np.sin(a); u=x*c-h*s; v=x*s+h*c          # leans to the right for a positive angle
    v=np.where(v>0,v/p.sq,v); u=u*np.sqrt(p.sq); lo=215*sc; u2=u-p.wob*np.clip((v-lo)/(300*sc),0,1.3)**2
    A=warp(L['a'],u2+px-x0,seat-v-y0); g=gput.glow(b.copy(),A[...,6:7]); gput.paint(b,A,gr,gf,g)
    if i==4:
        for k,l in enumerate('bc'):     # swings the lower legs towards the room: they look shorter
            kz=.20*sc*100; f=1-.20*p.leg[k]; q=x; hv=seat-(yy+p.lift); hs=np.where(hv<kz,kz-(kz-hv)/f,hv); gput.paint(b,warp(L[l],q+px-x0,seat-hs-y0),gr,gf,g)
    elif 'b' in L:
        if PIV[i] is not None and p.arm:
            cx,cz=PIV[i][0]*100*sc,PIV[i][1]*100*sc; t=np.deg2rad(p.arm); c,s=np.cos(t),np.sin(t); U,V=u-cx,v-cz; u,v=U*c-V*s+cx,U*s+V*c+cz
        gput.paint(b,warp(L['b'],np.float32(u+px-x0),np.float32(seat-v-y0)),gr,gf,g)
def frame(i,j,a,t,T):
    o=stock.frame(i,j,a,t,T); f,g=stock.GF[i],stock.GR[i]
    if j>=0: f=f*(1-a)+stock.GF[j]*a; g=g*(1-a)+stock.GR[j]*a
    G,z=poses(t,T); m=float(f.mean())
    for k in (0,1,2,4,3): near=float(f[min(max((P[k][0]-130)//stock.G,0),len(f)-1)]); draw(o,k,G[k],float(g),.5*near+.5*m)
    if z>0:
        for k in range(3):
            q=(t/FPS/3.4+k/3)%1; al=z*.80*np.sin(np.pi*q); x=int(2235-60*q+12*np.sin(q*7)); y=int(1590-170*q); n=ZI[min(int(q*3),2)]; v=o[y:y+140,x:x+120]; v[:]=v*(1-al*n[...,None])+np.float32([.66,.86,1.])*al*n[...,None]
    return np.clip(o,0,1)
if __name__=='__main__':
    import time; s=np.load('r/seq.npy'); T=len(s); out=[]
    for sec in map(float,sys.argv[1:]):
        k=int(sec*24); t0=time.time(); o=frame(int(s[k][0]),int(s[k][1]),np.float32(s[k][2]),k,T); print(sec,round(time.time()-t0,2)); c=o[1380:2160,240:2760]; out.append(cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    cv2.imwrite('st/m.png',(np.vstack(out)*255+.5).astype(np.uint8))
