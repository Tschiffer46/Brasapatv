# filmtitt.py <look> <half+part> <banner text> <frame>... : finished film frames with the words painted from the track, as a contact sheet
import sys,os,subprocess; look,q=sys.argv[1:3]; os.environ['LOOK']=look; sys.path[:0]=['tool','st']
import numpy as np,cv2,paint,track,tv
L,M,S=track.labels(look); N=['Astrid','Bo','Cilla','Dag','Ebba','Folke','Greta','Hugo','Ida','Jöns']; f=open(f'r5/{look}_{q}.trk','rb'); R=[]
A=[paint.art(n,*paint.HAT) for n in N]+[paint.art(sys.argv[3],*paint.BAN)]
for t in map(int,sys.argv[4:]):
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(t/24),'-i',f'r5/{look}_{q}.mp4','-frames:v','1','-vf','scale=in_color_matrix=bt709','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout
    o=np.frombuffer(p,np.uint8).reshape(2160,3840,3).astype(np.float32)/255; f.seek(t*tv.SIZE); raw=np.frombuffer(f.read(tv.SIZE),np.uint8)
    for i,l in enumerate(L):
        m=np.frombuffer(raw[l['meshOffset']:l['meshOffset']+l['rows']*l['cols']*4].tobytes(),np.int16).reshape(l['rows'],l['cols'],2)/8.; g=raw[l['lightOffset']:][:l['lightWidth']*l['lightHeight']*4].reshape(l['lightHeight'],l['lightWidth'],4); v=raw[l['visOffset']:][:l['visWidth']*l['visHeight']].reshape(l['visHeight'],l['visWidth']) if l['visWidth'] else None
        paint.put(o,m,g,v,A[i],np.float32(l['ink']))
    R.append(cv2.resize((np.clip(o[1500:2160,100:2860],0,1)*255+.5).astype(np.uint8),(1380,330),interpolation=cv2.INTER_AREA))
cv2.imwrite('st/t.png',np.vstack(R))
