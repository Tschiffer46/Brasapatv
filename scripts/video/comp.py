import cv2,numpy as np
N=262; X0,Y0,X1,Y1=360,680,2620,2160; H,W=2160,3840; G=24; gh,gw=H//G,W//G
F=np.memmap('r/fire.u8',np.uint8,'r',shape=(N,Y1-Y0,X1-X0,3)); L=np.array(np.memmap('r/low.f32',np.float32,'r',shape=(N,gh,gw,4)))
P=np.load('r/plate.npy')
bad=P.sum(2)==0
if bad.any():
    c=cv2.VideoCapture('cand/m_2707.mp4'); _,f0=c.read(); P[bad]=f0[bad]
# soft mask of the area taken from the moving clip: firebox and hearth
m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.int32([[455,800],[2495,800],[2540,2070],[2560,2160],[430,2160],[445,2070]])],1.0)
m=cv2.GaussianBlur(m,(0,0),14)[...,None]; m3=m[Y0:Y1,X0:X1]
# how the room brightens and dims with the fire: low-pass ratio to the average, measured outside the firebox
lum=lambda a:a[...,:3]@np.float32([.114,.587,.299])
box=np.ones((gh,gw),np.float32); box[760//G:2160//G,380//G:2600//G]=0
Pl=lum(cv2.resize(P,(gw,gh),interpolation=cv2.INTER_AREA))
gain=np.zeros((N,gh,gw),np.float32)
for i in range(N):
    v=box*(L[i,...,3]>.98)*(Pl>12); a=cv2.GaussianBlur(lum(L[i])*v,(0,0),14); b=cv2.GaussianBlur(Pl*v,(0,0),14)
    g0=(lum(L[i])*v).sum()/(Pl*v).sum(); gain[i]=(a+3*g0)/(b+3)
k=np.float32([1,2,3,2,1])/9; gain=np.stack([sum(k[d+2]*gain[min(max(i+d,0),N-1)] for d in range(-2,3)) for i in range(N)]); gain=np.clip(gain,.6,1.6)
# string lights: small bright warm spots outside the firebox
g=P@np.float32([.114,.587,.299]); top=g-cv2.GaussianBlur(g,(0,0),30); lt=((top>45)&(P[...,2]>150)&(P[...,0]<P[...,2]*.85)).astype(np.uint8); lt[780:2160,400:2580]=0; lt[:,3000:]*=1
lt=cv2.morphologyEx(lt,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,lab,st,cen=cv2.connectedComponentsWithStats(lt); lights=[(int(cen[i][0]),int(cen[i][1]),int(st[i,4])) for i in range(1,n) if 12<st[i,4]<1500 and max(st[i,2:4])<60]
def grade(x):  # less magenta, warmer; x is 0..1 BGR float32
    M=np.float32([[.80,.02,.00],[.00,1.0,.055],[.00,.00,1.0]]); y=cv2.transform(x,M); return y
# let the door post and picture frame on the right sink into the dark, so the eye stays on the fire and the tree
xx=np.arange(W,dtype=np.float32); q=np.clip((xx-3090)/330,0,1); q=q*q*(3-2*q); V=1-.80*q
def frame(i,j,a,t,T):
    """Composite source frame i (cross-faded to j by a) at output time t of T; returns uint16 BGR."""
    f=F[i].astype(np.float32); gg=gain[i]
    if j>=0: f=f*(1-a)+F[j].astype(np.float32)*a; gg=gg*(1-a)+gain[j]*a
    g=cv2.resize(gg,(W,H),interpolation=cv2.INTER_CUBIC)
    for q,(x,y,s) in enumerate(lights):
        w=1+.22*np.sin(2*np.pi*((3+q*7%11)*t/T+q*.37)); r=46; ya,yb,xa,xb=max(y-r,0),min(y+r,H),max(x-r,0),min(x+r,W)
        yy,xx=np.mgrid[ya:yb,xa:xb]; g[ya:yb,xa:xb]*=1+(w-1)*np.exp(-((xx-x)**2+(yy-y)**2)/(2*(r/2.6)**2)).astype(np.float32)
    o=P*(g*V)[...,None]; o[Y0:Y1,X0:X1]=o[Y0:Y1,X0:X1]*(1-m3)+f*m3
    return np.clip(grade(o/255),0,1)
if __name__=='__main__':
    print('gain range',gain.min(),gain.max(),'lights',len(lights))
    s=np.load('r/seq.npy'); T=len(s)
    import time
    for n,k in enumerate((0,300,700,1500)):
        t0=time.time(); o=frame(int(s[k][0]),int(s[k][1]),np.float32(s[k][2]),k,T); print(time.time()-t0); cv2.imwrite(f'r/o{n}.png',(o*255+.5).astype(np.uint8))
