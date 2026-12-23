# Knitted hats, brims with names and sweaters for the gnomes. Same yarn and charts as the stockings.
import sys; sys.argv=['x']; 
import numpy as np,cv2,re
src=open('textures.py').read(); exec(src[:src.index("names=[n.strip()")])
F='fonts/fontsource-pacifico-5.3.1/package/files/pacifico-latin-400-normal.woff'
SLATE,TEAL,MUS=lin('4b5563'),lin('1f6f78'),lin('c98a1b')
def save(n,C,H):
    cv2.imwrite(f'tex/{n}.png',(np.clip(C,0,1)[...,::-1]*255+.5).astype(np.uint8)); cv2.imwrite(f'tex/{n}h.png',(np.clip(H,0,1)*65535).astype(np.uint16))
def bands(rows,cols,seq,centre=None):
    g=np.zeros((rows,cols),int); y=0; k=0
    while y<rows:
        c,col,gap=seq[k%len(seq)]; k+=1
        if c is not None:
            t=tile(c,cols,centre or cols//2); n=min(len(t),rows-y); g[y:y+n][t[:n]]=col; y+=n
        y+=gap
    return g
def name(n,base,ink,seed,tag):
    cr,cc=17,72; C,H=yarn(np.zeros((cr,cc),int),[base],seed); h,w=H.shape; big=3; im=Image.new('L',(w*big,h*big)); dr=ImageDraw.Draw(im); size=240*big
    while True:
        f=ImageFont.truetype(F,int(size)); x0,y0,x1,y1=dr.textbbox((0,0),n,font=f)
        if x1-x0<=w*.315*big and y1-y0<=h*.80*big: break
        size*=.97
    dr.text((w*big/2-(x0+x1)/2,h*big*.5-(y0+y1)/2),n,font=f,fill=255,stroke_width=int(3*big),stroke_fill=255)
    m=cv2.resize(np.asarray(im),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); y,x=np.mgrid[0:h,0:w]; th=.80+.20*np.sin((x*.9+y*.45)*1.25); pad=np.clip(d/9,0,1)**.5*th; sh=cv2.GaussianBlur(m,(0,0),5)*(1-m)
    C=C*(1-.55*sh[...,None]); C=C*(1-m[...,None])+ink*(.62+.38*th[...,None])*m[...,None]; H=H*.55*(1-m)+m*(.55+.45*pad); save(tag,C,H)
two=lambda c:np.repeat(ch(c),1,0); BAR=np.ones((5,1),bool); THIN=np.ones((2,1),bool)
names=[n.strip() for n in open('tomtar.txt') if n.strip()]
hats=[([RED,CRM],[(None,0,3),(ch(SNOW),1,3),(THIN,1,2),(ZIG,1,2),(THIN,1,3)]),([GRN,CRM,RED],[(None,0,3),(ch(HEART),1,3),(CHK,2,3)]),([TEAL,CRM,RED],[(BAR,1,5),(BAR,2,5)]),
      ([BUR,CRM,GLD],[(None,0,4),(DOT,1,3)]),([CRM,RED,GRN],[(None,0,2),(ch(TREE),1,2),(THIN,2,2)])]
brim=[(CRM,RED),(CRM,GRN),(RED,CRM),(CRM,BUR),(GRN,CRM)]
body=[([GRN,CRM],[(None,0,6),(ZIG,1,3)]),([RED,CRM],[(None,0,2),(LICE,1,2)]),([SLATE,CRM,RED],[(None,0,3),(ch(SNOW),1,2),(THIN,2,2)]),([GRN,CRM,RED],[(None,0,2),(ch(DEER),1,3),(THIN,2,2)]),([RED,CRM],[(None,0,2),(ch(HEART),1,4)])]
for i,n in enumerate(names):
    p,s=hats[i]; save(f'hat{i}',*yarn(bands(60,56,s),p,300+i)); name(n,*brim[i],320+i,f'brim{i}'); p,s=body[i]; save(f'body{i}',*yarn(bands(34,64,s),p,340+i)); save(f'slv{i}',*yarn(np.zeros((20,24),int),[p[0]],360+i))
save('sock',*yarn(bands(48,24,[(np.ones((4,1),bool),1,4)]),[RED,CRM],390))
# candy cane stripes
y,x=np.mgrid[0:1024,0:256]; t=((x/256*1+y/1024*9)%1); c=np.where((t<.5)[...,None],np.array(lin('b80f1c')),np.array(lin('f4ede0'))); cv2.imwrite('tex/cane.png',(cv2.GaussianBlur(c.astype(np.float32),(0,0),2)[...,::-1]*255).astype(np.uint8))
