import sys,subprocess,numpy as np,cv2
sys.path[:0]=['tool','st']; import nissar as comp
cv2.setNumThreads(1); h,p=sys.argv[1],int(sys.argv[2]); s=np.load('r/seq.npy'); T=len(s); a,b=T*p//4,T*(p+1)//4
x=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr48le','-s','3840x2160','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le','-c:v','libx265','-preset','medium','-crf','20','-x265-params','log-level=error:pools=2:frame-threads=1:open-gop=0:keyint=48:vbv-maxrate=24000:vbv-bufsize=24000:colorprim=bt709:transfer=bt709:colormatrix=bt709:aq-mode=3','-tag:v','hvc1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',f'r4/{h}{p}.mp4'],stdin=subprocess.PIPE)
for t in range(a,b):
    o=comp.frame(int(s[t][0]),int(s[t][1]),np.float32(s[t][2]),t,T,h); x.stdin.write((o*65535+.5).astype(np.uint16).tobytes())
    if (t-a)%20==0: print(t-a,b-a,flush=True)
x.stdin.close(); sys.exit(x.wait())
