import cv2,numpy as np,sys
# Track the camera move on the firebox/mantel, fit it as a smooth curve, then look at how still the result is.
c=cv2.VideoCapture('cand/m_2707.mp4'); fr=[]
while True:
    ok,f=c.read()
    if not ok: break
    fr.append(cv2.cvtColor(cv2.resize(f,(1920,1080),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY))
n=len(fr); clahe=cv2.createCLAHE(3); o=cv2.SIFT_create(4000)
def kp(g,region):
    m=np.zeros_like(g); x0,y0,x1,y1=region; m[y0:y1,x0:x1]=255
    return o.detectAndCompute(clahe.apply(g),m)
idx=list(range(0,n,6))+[n-1]; R={}
for name,reg in dict(full=(0,0,1920,1080)).items():
    # chain: match each sampled frame to frame 0 and to the middle frame
    k0,d0=kp(fr[0],reg); P=[]
    for i in idx:
        k,d=kp(fr[i],reg); m=[x for x,y in cv2.BFMatcher().knnMatch(d,d0,k=2) if x.distance<.72*y.distance]
        a=np.float32([k[x.queryIdx].pt for x in m]); b=np.float32([k0[x.trainIdx].pt for x in m])
        for zone,sel in dict(mantel=b[:,1]<400,fire=(b[:,1]>420)&(b[:,0]>230)&(b[:,0]<1240),right=b[:,0]>1420).items():
            if sel.sum()<12: continue
            A,inl=cv2.estimateAffinePartial2D(a[sel],b[sel],ransacReprojThreshold=1.2)
            R.setdefault(zone,[]).append((i,A[0,0],A[0,2],A[1,2],int(inl.sum())))
for z,v in R.items():
    v=np.array(v); print(z); 
    for r in v[::6]: print('  ',int(r[0]),r[1].round(4),r[2].round(1),r[3].round(1),int(r[4]))
np.save('r/fit.npy',np.array(R['fire'])); np.save('r/fitm.npy',np.array(R['mantel']))
