# fog.py <look> <q1> <q2> <n1>: frame-to-frame change in the gnome band around the join of two quarters
import subprocess,sys,numpy as np,cv2
look,a,b,n=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
def fr(q,ss,k):
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss/24:.4f}','-i',f'r5/{look}_{q}.mp4','-frames:v',str(k),'-vf','scale=1920:1080','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(-1,1080,1920,3)
A,B=fr(a,n-12,14),fr(b,0,12); print(len(A),len(B)); F=np.concatenate([A,B]); g=F[:,850:1060,150:1000].astype(np.float32).mean(3)
d=[round(float(np.abs(g[i+1]-g[i]).mean()),1) for i in range(len(g)-1)]; print('före',d[:len(A)-1],'FOG',d[len(A)-1],'efter',d[len(A):])
j=len(A); cv2.imwrite('st/t.png',np.vstack([F[k][820:1070,130:1020] for k in (j-3,j-2,j-1,j,j+1,j+2)]))
