# still.py <look> <half> <second>: the phone's picture with its one-frame track, and a tile for the theme picker
import sys,os; look,h,sec=sys.argv[1],sys.argv[2],float(sys.argv[3]); os.environ['LOOK']=look; sys.path[:0]=['tool','st']
import numpy as np,cv2,tv,track
s=np.load('r/seq.npy'); T=len(s); t=int(round(sec*24)); o,lab,bl=tv.frame(int(s[t][0]),int(s[t][1]),np.float32(s[t][2]),t,T,h); assert len(lab)==10; raw=tv.pack(lab,bl); u=(o*255+.5).astype(np.uint8)
cv2.imwrite(f'r5/{look}-still.png',u); cv2.imwrite(f'r5/{look}-still.jpg',cv2.resize(u,(1920,1080),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88]); d,_=track.pack(look,raw); open(f'r5/{look}-still.spar','wb').write(d); open(f'r5/{look}-still.trk','wb').write(raw)
x,y,w=940,1560,1060; cv2.imwrite(f'r5/{look}-tile.jpg',cv2.resize(u[y:y+w*9//16,x:x+w],(1060,596),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,86]); print(look,'stillbild',len(d))
