# The knitted banner: Nordic borders, the greeting embroidered on top, a banana in a Santa hat at each end.
import sys; LOOK=sys.argv[1]; sys.argv=['x']
src=open('textures.py').read(); exec(src[:src.index("names=[n.strip()")])
F='fonts/fontsource-pacifico-5.3.1/package/files/pacifico-latin-400-normal.woff'
rows,cols=29,252
g=np.zeros((rows,cols),int); mid=cols//2
g[1]=1
t=tile(ZIG,cols,mid); g[2:5][t]=2
g[rows-2]=1; g[rows-5:rows-2][t[::-1]]=2
C,H=yarn(g,[RED,CRM,lin('e0b048')] if LOOK=='jul' else [lin('10162c'),lin('e0a83a'),lin('c9ced6')],900); h,w=H.shape; big=2
def stitch(mask,ink,C,H,puff=9):      # satin stitch: threads across, slightly raised, a small shadow around
    d=cv2.distanceTransform((mask>.5).astype(np.uint8),cv2.DIST_L2,5); y,x=np.mgrid[0:h,0:w]; th=.80+.20*np.sin((x*.9+y*.45)*1.25); pad=np.clip(d/puff,0,1)**.5*th
    sh=cv2.GaussianBlur(mask,(0,0),7)*(1-mask); C=C*(1-.60*sh[...,None]); m=mask[...,None]
    return C*(1-m)+np.array(ink)*(.62+.38*th[...,None])*m,H*(1-mask)+mask*(.55+.45*pad)
H=H*.55
def shape(draw):
    im=Image.new('L',(w*2,h*2)); draw(ImageDraw.Draw(im)); return cv2.resize(np.asarray(im),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def curve(pts,rad,n=80):    # thick curve with varying width
    pts=np.float64(pts); q=np.linspace(0,1,n); b=[(1-q)**3,3*q*(1-q)**2,3*q*q*(1-q),q**3]; P=sum(k[:,None]*p for k,p in zip(b,pts)); r=np.interp(q,np.linspace(0,1,len(rad)),rad)
    return lambda d:[d.ellipse([2*(x-s),2*(y-s),2*(x+s),2*(y+s)],fill=255) for (x,y),s in zip(P,r)]

GOLD,PINE=lin('e0a83a'),lin('1f6b38')
def star(cx,cy,r,p,q,a0=-90):
    return lambda d:d.polygon([(2*(cx+(r if n%2==0 else r*q)*np.cos(np.radians(a0+180*n/p))),2*(cy+(r if n%2==0 else r*q)*np.sin(np.radians(a0+180*n/p)))) for n in range(2*p)],fill=255)
for side in (-1,1):
    cx,cy=w/2+side*w*.446,h*.5
    if LOOK=='jul':     # a gingerbread heart with icing and two sprigs
        H0=lambda r:[(cx+r*16*np.sin(t)**3/16,cy-r*(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))/16-6) for t in np.linspace(0,2*np.pi,90)]
        for a in (-1,1): C,H=stitch(shape(curve([(cx+a*30,cy+70),(cx+a*70,cy+96),(cx+a*104,cy+80),(cx+a*128,cy+44)],[13,17,15,7])),PINE,C,H,8)
        C,H=stitch(shape(lambda d:d.polygon([(2*x,2*y) for x,y in H0(112)],fill=255)),lin('8a4a1c'),C,H,14)
        for r in (88,): C,H=stitch(shape(lambda d:d.line([(2*x,2*y) for x,y in H0(r)]+[(2*H0(r)[0][0],2*H0(r)[0][1])],fill=255,width=22,joint='curve')),CRM,C,H,5)
        C,H=stitch(shape(star(cx,cy-8,30,5,.45)),CRM,C,H,6)
    else:               # fireworks: a burst of gold with silver tips
        for n in range(12):
            t=np.radians(30*n+15); a,b=(34,106) if n%2 else (34,80); C,H=stitch(shape(curve([(cx+np.cos(t)*q,cy+np.sin(t)*q) for q in (a,a+(b-a)*.33,a+(b-a)*.66,b)],[3.5,6,7,4])),GOLD if n%2 else lin('c9ced6'),C,H,5)
            C,H=stitch(shape(curve([(cx+np.cos(t)*(b+13),cy+np.sin(t)*(b+13))]*4,[6.5,6.5])),lin('c9ced6') if n%2 else GOLD,C,H,5)
        C,H=stitch(shape(star(cx,cy,30,6,.5)),GOLD,C,H,8)
T='ntb' if LOOK=='jul' else 'nn'
cv2.imwrite(f'{T}/bann.png',(np.clip(C,0,1)[...,::-1]*255+.5).astype(np.uint8)); cv2.imwrite(f'{T}/bannh.png',(np.clip(H,0,1)*65535).astype(np.uint16)); cv2.imwrite(f'bt_{LOOK}.png',cv2.resize((np.clip(C,0,1)[...,::-1]*255).astype(np.uint8),(1500,int(1500*h/w)),interpolation=cv2.INTER_AREA))
np.save(f'{T}/bannalb.npy',cv2.resize(np.clip(C,0,1).astype(np.float32),(504,58),interpolation=cv2.INTER_AREA))
