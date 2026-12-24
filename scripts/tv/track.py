# track.py <look> <out.spar> <raw track files…>: packs the track the apps read. See LabelTrack.swift for the other half.
import sys,json,zlib,struct,numpy as np
q=lambda h:[round(int(h[i:i+2],16)/255,4) for i in (0,2,4)]
def labels(look):
    J=dict(GRN='1f6b38',CRM='efe3cc',BUR='7a1022',PINE='1d5c50',RED='b3161b',NAVY='2f4562')
    if look=='jul': hat=[q(J[k]) for k in ('GRN','CRM','RED','CRM','CRM','GRN','CRM','CRM','CRM','RED')]; ink=[q(J[k]) for k in ('CRM','BUR','CRM','GRN','PINE','CRM','BUR','RED','NAVY','CRM')]; ban=(q(J['RED']),q(J['CRM']))
    else: hat,ink=map(list,zip(*json.load(open('st/nn/ink.json')))); ban=(q('10162c'),[1.14,1.04,.80])     # over 1: gold thread shines, and the dark wool behind it makes the light look weaker than it is
    L=[]; m=l=v=0; M=10*5*17*4+7*65*4; LL=10*24*6*4+64*6*4
    for i in range(10): L.append(dict(rows=5,cols=17,lightWidth=24,lightHeight=6,visWidth=92,visHeight=24,meshOffset=m,lightOffset=M+l,visOffset=M+LL+v,ink=ink[i],hat=hat[i])); m+=340; l+=576; v+=2208
    L.append(dict(rows=7,cols=65,lightWidth=64,lightHeight=6,visWidth=0,visHeight=0,meshOffset=m,lightOffset=M+l,visOffset=0,ink=ban[1],hat=ban[0])); return L,M,M+LL+v
def pack(look,raw,chunk=24):
    L,M,S=labels(look); assert len(raw)%S==0; n=len(raw)//S; a=np.frombuffer(raw,np.uint8).reshape(n,S); out=[]; off=[0]
    for c in range(0,n,chunk):
        b=a[c:c+chunk]; m=b[:,:M].copy().view('<u2'); r=b[:,M:].copy(); m[1:]=m[1:]-b[:-1,:M].copy().view('<u2'); r[1:]=r[1:]-b[:-1,M:]
        d=np.hstack([m.view(np.uint8).reshape(len(b),M),r]).tobytes(); z=zlib.compressobj(9,zlib.DEFLATED,-15); out.append(z.compress(d)+z.flush()); off.append(off[-1]+len(out[-1]))
    h=json.dumps(dict(frames=n,fps=24,chunk=chunk,frameSize=S,meshSize=M,film=[3840,2160],labels=L,offsets=off),separators=(',',':')).encode(); return b'SPAR'+struct.pack('<I',len(h))+h+b''.join(out),n
if __name__=='__main__':
    raw=b''.join(open(f,'rb').read() for f in sys.argv[3:]); d,n=pack(sys.argv[1],raw); open(sys.argv[2],'wb').write(d); print(sys.argv[2],n,'rutor',round(len(raw)/1e6,1),'->',round(len(d)/1e6,2),'MB')
