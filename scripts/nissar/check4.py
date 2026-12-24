import subprocess,numpy as np,cv2
w,h=960,540
import sys; D=sys.argv[1]; H=int(sys.argv[2]); s=np.concatenate([np.load('r/seq.npy')]*H); mids=[i for i in range(len(s)) if s[i][1]>=0 and abs(s[i][2]-.5)<.06]
p=subprocess.Popen(['ffmpeg','-v','error','-i',D+'/brasa-4k.mp4','-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
d=[];room=[];keep={};first=prev=None;i=0
while True:
    b=p.stdout.read(w*h*3)
    if len(b)<w*h*3: break
    f=np.frombuffer(b,np.uint8).reshape(h,w,3); g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)
    if prev is None: first=g; keep[0]=f
    else: d.append(float(np.abs(g-prev).mean()))
    if i in mids[:4]: keep[i]=f
    room.append(g[20:180,60:680].mean()); prev=g; last=f; i+=1
d.append(float(np.abs(first-prev).mean())); n=i; d=np.array(d); room=np.array(room)
print('frames',n,'step median %.2f p99 %.2f max %.2f at %d'%(np.median(d),np.percentile(d,99),d.max(),d.argmax()),'| loop seam %.2f'%d[-1],'| segment seams',[round(float(d[n*q//(4*H)-1]),2) for q in range(1,4*H)])
r=np.abs(np.diff(np.append(room,room[0]))); print('room %.1f..%.1f, biggest step %.2f, at loop seam %.2f'%(room.min(),room.max(),r.max(),r[-1])); print('cross-fades (s):',[round(i/24,1) for i in mids])
t=[last,keep[0]]+[keep[i] for i in mids[:4]]; cv2.imwrite(D+'/seams.png',np.vstack([np.hstack(t[k:k+2]) for k in (0,2,4)]))
