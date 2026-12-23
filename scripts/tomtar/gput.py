# Puts the gnomes into a frame. Each layer is moved by a small matrix or warp, so they can wave, nod and hop.
import numpy as np,cv2
P=[(512,2112,.93,(210,190,540,40)),(742,2114,.90,(180,230,540,40)),(985,2116,.93,(180,420,540,40)),(2212,2114,.93,(290,190,540,40)),(2482,1934,.90,(190,190,560,215))]
KR,KF=1.0,1.6
def load(d,i):
    x0,x1,y0,y1=P[i][0]-P[i][3][0],P[i][0]+P[i][3][1],P[i][1]-P[i][3][2],P[i][1]+P[i][3][3]; L={}
    for l in 'abc':
        try: r,f=[np.load(f'{d}/{i}{l}_{n}.npy') for n in ('room','fire')]
        except FileNotFoundError: continue
        r,f=[np.clip(cv2.GaussianBlur(cv2.resize(q,(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC) if q.shape[1]!=x1-x0 else q,(0,0),.75),0,None).astype(np.float32) for q in (r,f)]
        L[l]=np.dstack([r[...,:3],f[...,:3],np.clip(r[...,3],0,1)])
    return (x0,x1,y0,y1),L
def paint(b,s,gr,gf,wrap=None):     # b: view into the frame, s: 7-channel layer (room, fire, alpha)
    a=s[...,6:7]; c=(s[...,:3]*(KR*gr)+s[...,3:6]*(KF*gf))/np.maximum(a,1e-3); c=np.clip(c,0,None); c=c/(1+.35*c); d=cv2.pow(c,1/2.2)
    if wrap is not None: d=1-(1-d)*(1-.45*wrap)
    b[:]=b*(1-a)+d*a
def glow(b,al):
    q=cv2.resize(b*(1-al),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA); return np.clip(cv2.resize(cv2.GaussianBlur(q,(0,0),2)*.5+cv2.GaussianBlur(q,(0,0),6)*.3,(b.shape[1],b.shape[0])),0,1)
def ground(o,i,lift=0):             # contact shadow on the hearth, plus a longer one away from the fire
    x,y,s,_=P[i]; k=1-min(lift/90,.6)
    yy,xx=np.mgrid[y-60:min(y+48,2160),x-210:x+210].astype(np.float32); v=o[y-60:min(y+48,2160),x-210:x+210]; side=-1 if x<1400 else 1
    if i==4: d=.60*np.exp(-(((xx-x)/92)**2+((yy-(y+4))/13)**2))
    else: d=.72*k*np.exp(-(((xx-x)/88)**2+((yy-(y+1))/12)**2))+.38*k*np.exp(-(((xx-x-side*28)/120)**2+((yy-(y+14))/24)**2))
    v*=1-np.clip(d,0,.85)[...,None]
if __name__=='__main__':
    import sys; d=sys.argv[1]; KR,KF=float(sys.argv[2]),float(sys.argv[3]); o=cv2.imread('p.png').astype(np.float32)/255
    for i in range(5):
        try: (x0,x1,y0,y1),L=load(d,i)
        except Exception as e: print(i,e); continue
        if 'a' not in L: continue
        ground(o,i); y1=min(y1,2160); b=o[y0:y1,x0:x1]; al=L['a'][:y1-y0,:,6:7]; g=glow(b.copy(),al)
        for l in 'abc':
            if l in L: paint(b,L[l][:y1-y0],1,1,g)
    cv2.imwrite('g.png',(o*255+.5).clip(0,255).astype(np.uint8)); cv2.imwrite('g1.png',(o[1480:2160,250:1450]*255).clip(0,255).astype(np.uint8)); cv2.imwrite('g2.png',(o[1300:2160,1850:2850]*255).clip(0,255).astype(np.uint8))
