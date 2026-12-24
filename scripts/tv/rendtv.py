# rendtv.py <look> <half> <part 0-3>: a quarter of one lap, as 4K film without words and as raw track frames
import sys,os,subprocess; look,h,p=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.environ['LOOK']=look; sys.path[:0]=['tool','st']
import numpy as np,cv2,tv
cv2.setNumThreads(1); s=np.load('r/seq.npy'); T=len(s); a,b=T*p//4,T*(p+1)//4; out=f'r5/{look}_{h}{p}'
x=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr48le','-s','3840x2160','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le','-c:v','libx265','-preset','medium','-crf','21.5','-x265-params','log-level=error:pools=2:frame-threads=1:open-gop=0:keyint=48:vbv-maxrate=16000:vbv-bufsize=20000:colorprim=bt709:transfer=bt709:colormatrix=bt709:aq-mode=3','-tag:v','hvc1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',out+'.part.mp4'],stdin=subprocess.PIPE)
with open(out+'.part.trk','wb') as f:
    for t in range(a,b):
        o,lab,bl=tv.frame(int(s[t][0]),int(s[t][1]),np.float32(s[t][2]),t,T,h); assert len(lab)==10,(t,sorted(lab)); f.write(tv.pack(lab,bl)); x.stdin.write((o*65535+.5).astype(np.uint16).tobytes())
        if (t-a)%20==0: print(t-a,b-a,flush=True)
x.stdin.close(); r=x.wait(); assert r==0 and os.path.getsize(out+'.part.trk')==(b-a)*tv.SIZE
for e in ('mp4','trk'): os.replace(f'{out}.part.{e}',f'{out}.{e}')
print('KLAR',out,flush=True)
