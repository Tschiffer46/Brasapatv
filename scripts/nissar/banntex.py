# The knitted banner: Nordic borders, the greeting embroidered on top, a banana in a Santa hat at each end.
import sys; sys.argv=['x']
src=open('textures.py').read(); exec(src[:src.index("names=[n.strip()")])
F='fonts/fontsource-pacifico-5.3.1/package/files/pacifico-latin-400-normal.woff'
TXT=open('banderoll.txt').read().strip(); rows,cols=29,252
g=np.zeros((rows,cols),int); mid=cols//2
g[1]=1
t=tile(ZIG,cols,mid); g[2:5][t]=2
g[rows-2]=1; g[rows-5:rows-2][t[::-1]]=2
C,H=yarn(g,[RED,CRM,lin('e0b048')],900); h,w=H.shape; big=2
def stitch(mask,ink,C,H,puff=9):      # satin stitch: threads across, slightly raised, a small shadow around
    d=cv2.distanceTransform((mask>.5).astype(np.uint8),cv2.DIST_L2,5); y,x=np.mgrid[0:h,0:w]; th=.80+.20*np.sin((x*.9+y*.45)*1.25); pad=np.clip(d/puff,0,1)**.5*th
    sh=cv2.GaussianBlur(mask,(0,0),7)*(1-mask); C=C*(1-.60*sh[...,None]); m=mask[...,None]
    return C*(1-m)+np.array(ink)*(.62+.38*th[...,None])*m,H*(1-mask)+mask*(.55+.45*pad)
H=H*.55
im=Image.new('L',(w*big,h*big)); dr=ImageDraw.Draw(im); size=520*big
while True:
    f=ImageFont.truetype(F,int(size)); x0,y0,x1,y1=dr.textbbox((0,0),TXT,font=f)
    if x1-x0<=w*.835*big and y1-y0<=h*.80*big: break
    size*=.985
dr.text((w*big/2-(x0+x1)/2,h*big*.50-(y0+y1)/2),TXT,font=f,fill=255,stroke_width=int(3*big),stroke_fill=255)
m=cv2.resize(np.asarray(im),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255; C,H=stitch(m,CRM,C,H)
print('text',TXT,'size',int(size/big),'width',round((x1-x0)/big/w,3),'height',round((y1-y0)/big/h,3))
def shape(draw):
    im=Image.new('L',(w*2,h*2)); draw(ImageDraw.Draw(im)); return cv2.resize(np.asarray(im),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def curve(pts,rad,n=80):    # thick curve with varying width
    pts=np.float64(pts); q=np.linspace(0,1,n); b=[(1-q)**3,3*q*(1-q)**2,3*q*q*(1-q),q**3]; P=sum(k[:,None]*p for k,p in zip(b,pts)); r=np.interp(q,np.linspace(0,1,len(rad)),rad)
    return lambda d:[d.ellipse([2*(x-s),2*(y-s),2*(x+s),2*(y+s)],fill=255) for (x,y),s in zip(P,r)]
YEL,BRN=lin('f0bd2c'),lin('4a2a10')
for side in (-1,1):
    cx=w/2+side*w*.440; X=lambda px,py:(cx+side*px*1.45,h*.555+(py+26)*1.42)
    body=[X(-62,-92),X(62,-60),X(66,72),X(-66,96)]
    C,H=stitch(shape(curve(body,[22,46,57,57,46,18])),YEL,C,H,16)
    C,H=stitch(shape(curve([X(-66,96),X(-72,98),X(-76,99),X(-80,100)],[18,15,12])),BRN,C,H,6)
    # hat on the upper end, tilted
    a,b,c=X(-88,-86),X(2,-116),X(-118,-160); C,H=stitch(shape(lambda d:d.polygon([(2*x,2*y) for x,y in (a,b,X(-50,-176),c)],fill=255)),lin('1f6b38'),C,H,12)
    C,H=stitch(shape(curve([X(-96,-80),X(-60,-94),X(-30,-104),X(8,-114)],[21,23,21])),CRM,C,H,10); C,H=stitch(shape(curve([c,c,c,c],[30,30])),CRM,C,H,14)
    for ex,ey in ((-14,-66),(14,-58)):      # two eyes and a smile
        C,H=stitch(shape(curve([X(ex,ey)]*4,[8.5,8.5])),BRN,C,H,4)
    C,H=stitch(shape(curve([X(-10,-36),X(-4,-22),X(12,-20),X(20,-30)],[4.6,5.2,4.6])),BRN,C,H,4)
cv2.imwrite('tex/bann.png',(np.clip(C,0,1)[...,::-1]*255+.5).astype(np.uint8)); cv2.imwrite('tex/bannh.png',(np.clip(H,0,1)*65535).astype(np.uint16)); cv2.imwrite('bt.png',cv2.resize((np.clip(C,0,1)[...,::-1]*255).astype(np.uint8),None,fx=.33,fy=.33,interpolation=cv2.INTER_AREA))
