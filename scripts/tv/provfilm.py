# provfilm.py <look> <half> <second> <film name>: two seconds of real fire with everybody standing still, small enough for git
import sys,os,subprocess; look,h,sec,name=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]; os.environ['LOOK']=look; sys.path[:0]=['tool','st']; O='tests/film'; os.makedirs(O,exist_ok=True)
import numpy as np,cv2,tv,track
cv2.setNumThreads(1); s=np.load('r/seq.npy'); T=len(s); t=int(round(sec*24)); N=48; raw=b''
x=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','27','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',f'{O}/{name}-1080.mp4'],stdin=subprocess.PIPE)
for n in range(N):
    q=s[t+n]; o,lab,bl=tv.frame(int(q[0]),int(q[1]),np.float32(q[2]),t,T,h); assert len(lab)==10; raw+=tv.pack(lab,bl); x.stdin.write((cv2.resize(o,(1920,1080),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8).tobytes())
x.stdin.close(); assert x.wait()==0; d,_=track.pack(look,raw); open(f'{O}/{name}.spar','wb').write(d); print('KLAR',name,len(d),flush=True)
