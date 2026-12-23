# Puts the rendered stockings into one film frame. Used for the preview and by the film renderer.
import cv2,numpy as np
X0,X1,Y0,Y1=130,2830,460,1020
KR,KF,WRAP=1.0,1.0,.55
def load(d):
    r=[np.load(f'{d}/{n}.npy') for n in ('room','fire')]
    r=[cv2.resize(x,(X1-X0,Y1-Y0),interpolation=cv2.INTER_CUBIC) if x.shape[1]!=X1-X0 else x for x in r]
    r=[np.clip(cv2.GaussianBlur(x,(0,0),.75),0,None).astype(np.float32) for x in r]; a=np.clip(r[0][...,3:],0,1); return r[0][...,:3],r[1][...,:3],a
def shadow(a):   # soft shadow on the mantel, down and to the right, plus a tight one where the wool touches the tiles
    s=lambda dx,dy,g:cv2.GaussianBlur(cv2.warpAffine(a[...,0],np.float32([[1,0,dx],[0,1,dy]]),(a.shape[1],a.shape[0])),(0,0),g)
    d=1-(1-.50*s(22,26,16))*(1-.30*s(5,8,5)); y=np.arange(Y0,Y1)[:,None]; return (d*np.clip((818-y)/12,0,1))[...,None].astype(np.float32)
def over(o,room,fire,a,sh,gr,gf):
    """o: finished frame, 0..1 BGR. gr/gf: strength of the room light and the fire light in this frame."""
    b=o[Y0:Y1,X0:X1]; b*=1-sh
    # bright flames spill a little over the edge of the wool, as they do through a real lens
    q=cv2.resize(b*(1-a),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA); wr=cv2.resize(cv2.GaussianBlur(q,(0,0),2.2)*.55+cv2.GaussianBlur(q,(0,0),7)*.35,(X1-X0,Y1-Y0),interpolation=cv2.INTER_LINEAR)
    c=(room*(KR*gr)+fire*(KF*gf))/np.maximum(a,1e-3); c=c/(1+.35*c)          # soft shoulder instead of clipping
    b[:]=b*(1-a)+(1-(1-cv2.pow(c,1/2.2))*(1-WRAP*np.clip(wr,0,1)))*a; return o
if __name__=='__main__':
    import sys; KR,KF=float(sys.argv[2]),float(sys.argv[3]); d=sys.argv[1]
    o=cv2.imread('../r/o0.png').astype(np.float32)/255; r,f,a=load(d); print('room mean',(r.sum((0,1))/a.sum()),'fire',(f.sum((0,1))/a.sum()))
    o=over(o,r,f,a,shadow(a),1,1); cv2.imwrite('p.png',(o*255+.5).clip(0,255).astype(np.uint8)); cv2.imwrite('p_crop.png',(o[430:1100,130:1500]*255).clip(0,255).astype(np.uint8)); cv2.imwrite('p_crop2.png',(o[430:1100,1460:2830]*255).clip(0,255).astype(np.uint8))
