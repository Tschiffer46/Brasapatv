import numpy as np,sys,wave
# x-fade the 3 s after the end into the start, so end -> start is the recording's own continuation
i,o,L=sys.argv[1],sys.argv[2],int(sys.argv[3])*48000; X=3*48000
a=np.fromfile(i,np.float32).reshape(-1,2); assert len(a)>=L+X,len(a)
h=a[:L].copy(); t=np.linspace(0,np.pi/2,X)[:,None]; h[:X]=h[:X]*np.sin(t)+a[L:L+X]*np.cos(t)
print('peak',abs(h).max(),'jump',abs(h[0]-h[-1]).max()); h=np.tanh(h*1.0/0.9)*0.9 if abs(h).max()>0.9 else h
h.astype(np.float32).tofile(o)
