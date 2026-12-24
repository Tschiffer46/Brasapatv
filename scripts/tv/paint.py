# What the TV does with a blank frame and its track, step by step in numpy. Used to check the track before Swift gets it.
import sys,os; sys.path[:0]=['tool','st']
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
FT='st/fonts/fontsource-pacifico-5.3.1/package/files/pacifico-latin-400-normal.woff'
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(np.float32)
SH=float(os.environ.get('SH','.023'))
def art(txt,w,h,bw,bh,mx,sc):
    size=mx
    while True:
        f=ImageFont.truetype(FT,int(size)); im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); x0,y0,x1,y1=d.textbbox((0,0),txt,font=f); y1=max(y1,f.getmetrics()[0]+.2*int(size)) if sc!=1 else y1      # room for a g or a y on the banner
        if x1-x0<=bw and y1-y0<=bh: break
        size*=.97
    d.text((w/2-(x0+x1)/2,h/2-(y0+y1)/2),txt,font=f,fill=255,stroke_width=max(1,round(4.5*sc)),stroke_fill=255); m=np.asarray(im).astype(np.float32)/255
    y,x=np.mgrid[0:h,0:w]; th=.80+.20*np.sin((x*.9+y*.45)*1.25/sc); wide=cv2.GaussianBlur(m,(0,0),5*sc); near=cv2.GaussianBlur(m,(0,0),3*sc); return np.dstack([m,.55*wide*(1-m),(.62+.38*th)*(.84+.16*np.sqrt(np.clip(near*2-1,0,1)))]).astype(np.float32)
def put(o,mesh,light,vis,a,ink):     # o: BGR 0..1 frame, changed in place
    R,C=mesh.shape[:2]; x0,y0=np.floor(mesh.reshape(-1,2).min(0)).astype(int)-1; x1,y1=np.ceil(mesh.reshape(-1,2).max(0)).astype(int)+2; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,o.shape[1]),min(y1,o.shape[0]); w,h=x1-x0,y1-y0; U=np.full((h,w),-1,np.float32); V=U.copy()
    for r in range(R-1):
        for c in range(C-1):
            q=[mesh[r,c],mesh[r+1,c],mesh[r,c+1],mesh[r+1,c+1]]; t=[(c,r),(c,r+1),(c+1,r),(c+1,r+1)]
            for i,j,k in ((0,1,2),(2,1,3)):
                P=np.float64([q[i],q[j],q[k]]); a0=np.floor(P.min(0)).astype(int); a1=np.ceil(P.max(0)).astype(int)+1; X,Y=np.meshgrid(np.arange(max(a0[0],x0),min(a1[0],x1)),np.arange(max(a0[1],y0),min(a1[1],y1)))
                if X.size==0: continue
                D=np.array([P[1]-P[0],P[2]-P[0]]).T
                if np.linalg.det(D)>-1e-6: continue       # the far side of the hat, seen through it
                s=np.linalg.solve(D,np.stack([X.ravel()+.5-P[0][0],Y.ravel()+.5-P[0][1]])); ok=(s[0]>=-1e-6)&(s[1]>=-1e-6)&(s.sum(0)<=1+1e-6); T=np.float64([t[i],t[j],t[k]]); uv=T[0]+s[0][:,None]*(T[1]-T[0])+s[1][:,None]*(T[2]-T[0]); yy,xx=Y.ravel()[ok]-y0,X.ravel()[ok]-x0; U[yy,xx]=uv[ok,0]/(C-1); V[yy,xx]=uv[ok,1]/(R-1)
    on=U>=0; f=lambda t,b=cv2.BORDER_REPLICATE:cv2.remap(t,(U*t.shape[1]-.5).astype(np.float32),(V*t.shape[0]-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=b)
    k=max(1,int(a.shape[1]/max(np.hypot(*(mesh[R//2,-1]-mesh[R//2,0])),1))); A=f(cv2.blur(a,(k,k))); L=f(light.astype(np.float32)/255); S=(f(vis.astype(np.float32)/255) if vis is not None else 1)*on
    c=(lin(np.float32(ink)*A[...,2:3])+SH)*L[...,:3]**2*8; c=c/(1+.35*c); c=c**(1/2.2); c=1-(1-c)*(1-.42*L[...,3:4]); al=(A[...,0]*S)[...,None]; sh=(A[...,1]*S)[...,None]; v=o[y0:y1,x0:x1]; v[:]=c[...,::-1]*al+v*(1-(al+(1-al)*sh))
HAT=(800,308,583,286,240,1.); BAN=(4096,422,3990,384,430,.826)
