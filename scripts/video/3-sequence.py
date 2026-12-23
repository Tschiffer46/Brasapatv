import numpy as np,cv2
# Video texture: a long walk through the clip that only jumps between moments where the flames look and move alike.
N,H,W=262,1480,2260; F=np.memmap('r/fire.u8',np.uint8,'r',shape=(N,H,W,3))
f=np.stack([cv2.GaussianBlur(cv2.resize(F[i],(113,74),interpolation=cv2.INTER_AREA),(0,0),1.2) for i in range(N)]).astype(np.float32).reshape(N,-1); np.save('r/feat.npy',f)
D=((f[:,None,:]-f[None,:,:])**2).mean(-1) if False else (lambda g:(g+g.T)/1)((f**2).mean(1)[:,None]*0.5+(f**2).mean(1)[None]*0.5-f@f.T/f.shape[1])
D=np.maximum(D,0); X=10  # cross-fade length
C=np.full((N,N),np.inf)
for i in range(X,N-X):
    for j in range(X,N-X): C[i,j]=np.mean([D[i+k,j+k] for k in range(X)])
adj=np.mean([D[i,i+1] for i in range(N-1)]); print('neighbour frames',adj.round(1),'random pair',np.median(D).round(1))
T=2160; best=None
for seed in range(300):
    r=np.random.default_rng(seed); s=[]; cost=[]; cur=X; used=np.zeros(N); jumps=[]
    # segments [start,end): at end we fade X frames into the next start
    st=int(r.integers(X,N//2)); seq=[]; pos=st; first=st
    while True:
        rem=T-len(seq); 
        lo=max(pos+40,X); hi=N-X
        if lo>=hi: break
        opts=[(C[e,j]+90*used[max(0,j):j+60].mean()+(1e9 if abs(e-j)<30 else 0),e,j) for e in range(lo,hi) for j in range(X,N-X-60,2)]
        opts.sort(); c,e,j=opts[int(r.integers(0,6))]
        if len(seq)+(e-pos)+100>=T: break
        seq+= [(k,-1,0.) for k in range(pos,e)]; used[pos:e]+=1; jumps.append((len(seq),e,j,C[e,j])); 
        seq+= [(e+k,j+k,(k+1)/(X+1)) for k in range(X)]; pos=j+X
        cost.append(C[e,j])
        if len(cost)>60: break
    # close the loop: run on until the best exit into the very first frame
    c,e=min((C[e,first],e) for e in range(min(pos+30,N-X-1),N-X)); seq+=[(k,-1,0.) for k in range(pos,e)]; seq+=[(e+k,first+k,(k+1)/(X+1)) for k in range(X)]; cost.append(c)
    # the file therefore starts at first+X
    seq=seq[X:]
    sc=np.mean(cost)+0.5*np.max(cost)+8*used.std()
    if best is None or sc<best[0]: best=(sc,seed,seq,cost,used)
    if seed==11: break
sc,seed,seq,cost,used=best
print('frames',len(seq),'sec',len(seq)/24,'jumps',len(cost),'cost mean/max',np.mean(cost).round(1),np.max(cost).round(1),'use min/max',used[X:-X].min(),used.max()); np.save('r/seq.npy',np.array(seq))
