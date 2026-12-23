import cv2,numpy as np,sys,os
from multiprocessing import Process
S='cand/m_2707.mp4'; N=262; X0,Y0,X1,Y1=360,680,2620,2160; H,W=2160,3840; G=24
f=np.load('r/fit.npy'); f=f[f[:,0]<262]; t=f[:,0]; w=np.sqrt(f[:,4])
pz=np.polyfit(t,1/f[:,1],2,w=w); px=np.polyfit(t,f[:,2],3,w=w); py=np.polyfit(t,f[:,3],3,w=w)
print('resid',np.abs(1/np.polyval(pz,t)-f[:,1]).max().round(5),np.abs(np.polyval(px,t)-f[:,2]).max().round(2),np.abs(np.polyval(py,t)-f[:,3]).max().round(2))
def M(i):
    s=1/np.polyval(pz,i); return np.float32([[s,0,2*np.polyval(px,i)+(s-1)*0.5],[0,s,2*np.polyval(py,i)+(s-1)*0.5]])
gh,gw=H//G,W//G
# firebox opening (outer edge), used to keep flames out of the room-light estimate
box=np.zeros((gh,gw),np.float32); box[(780//G):(2090//G),(420//G):(2530//G)]=1
def work(p):
    cv2.setNumThreads(1); c=cv2.VideoCapture(S); fire=np.memmap('r/fire.u8',np.uint8,'r+',shape=(N,Y1-Y0,X1-X0,3)); low=np.memmap('r/low.f32',np.float32,'r+',shape=(N,gh,gw,4))
    acc=np.zeros((H,W,3),np.float32); cnt=np.zeros((H,W,1),np.float32)
    for i in range(N):
        if i%4!=p: c.grab(); continue
        ok,a=c.read(); m=M(i)
        o=cv2.warpAffine(a,m,(W,H),flags=cv2.INTER_LANCZOS4); v=cv2.warpAffine(np.full((H,W),255,np.uint8),m,(W,H),flags=cv2.INTER_LINEAR); v=cv2.erode(v,np.ones((9,9)))>250
        fire[i]=o[Y0:Y1,X0:X1]; acc+=o*v[...,None]; cnt+=v[...,None]
        low[i,...,:3]=cv2.resize(o*v[...,None].astype(np.uint8),(gw,gh),interpolation=cv2.INTER_AREA); low[i,...,3]=cv2.resize(v.astype(np.float32),(gw,gh),interpolation=cv2.INTER_AREA)
    np.save(f'r/acc{p}.npy',acc); np.save(f'r/cnt{p}.npy',cnt)
if __name__=='__main__':
    np.memmap('r/fire.u8',np.uint8,'w+',shape=(N,Y1-Y0,X1-X0,3)); np.memmap('r/low.f32',np.float32,'w+',shape=(N,gh,gw,4))
    P=[Process(target=work,args=(p,)) for p in range(4)]; [x.start() for x in P]; [x.join() for x in P]
    acc=sum(np.load(f'r/acc{p}.npy') for p in range(4)); cnt=sum(np.load(f'r/cnt{p}.npy') for p in range(4))
    np.save('r/plate.npy',(acc/np.maximum(cnt,1)).astype(np.float32)); print('min frames per pixel',cnt.min())
    cv2.imwrite('r/plate.png',np.clip(acc/np.maximum(cnt,1),0,255).astype(np.uint8))
