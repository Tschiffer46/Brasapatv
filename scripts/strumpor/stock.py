# Hangs the stockings in every film frame. The room light on them follows the room,
# and the glow on the toes follows the flames right behind each stocking.
import sys,numpy as np,cv2
sys.path[:0]=['tool','st']; import comp,look
look.KR,look.KF,look.WRAP=.88,3.2,.55
R,FI,A=look.load(__import__('os').environ.get('ST','st/full')); SH=look.shadow(A)
G=comp.G; lum=comp.lum
box=comp.L[:,840//G:1900//G,look.X0//G:look.X1//G]; p=lum(box).mean(1); p=cv2.GaussianBlur(p,(0,0),sigmaX=11,sigmaY=.01,borderType=cv2.BORDER_REPLICATE)
k=np.float32([1,2,3,2,1])/9; p=np.stack([sum(k[d+2]*p[min(max(i+d,0),len(p)-1)] for d in range(-2,3)) for i in range(len(p))])
GF=np.clip((p/p.mean(0))**3.5,.45,2.0).astype(np.float32)          # fire light per frame and column
gr=comp.gain[:,look.Y0//G:look.Y1//G,look.X0//G:look.X1//G].mean((1,2)); GR=gr/gr.mean()
def frame(i,j,a,t,T):
    o=comp.frame(i,j,a,t,T).astype(np.float32); f,g=GF[i],GR[i]
    if j>=0: f=f*(1-a)+GF[j]*a; g=g*(1-a)+GR[j]*a
    f=cv2.resize(f[None],(look.X1-look.X0,1),interpolation=cv2.INTER_LINEAR)[...,None]
    return np.clip(look.over(o,R,FI,A,SH,g,f),0,1)
if __name__=='__main__':
    import time; print('fire',GF.min(),GF.max(),GF.std(),'room',GR.min(),GR.max()); s=np.load('r/seq.npy'); T=len(s)
    for n,kk in enumerate((0,420,900,1500)):
        t0=time.time(); o=frame(int(s[kk][0]),int(s[kk][1]),np.float32(s[kk][2]),kk,T); print(round(time.time()-t0,2)); cv2.imwrite(f'st/f{n}.png',(o*255+.5).astype(np.uint8))
