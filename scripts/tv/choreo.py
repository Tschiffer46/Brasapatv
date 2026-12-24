# Who does what, when. Every gnome starts and ends the loop in the same position, so the film can start over.
# Poses are stepped at 12 per second (like stop motion), position and hops run at the film's 24.
import math,hashlib,json,numpy as np
from poser import STAND,SIT,DANGLE
FPS,PF=24,12; HOME=[500,714,928,1142,1356,1570,1784,1998,2212,2475]; FY=[2112]*9+[1934]; REST=[SIT,STAND,STAND,SIT,STAND,SIT,STAND,STAND,SIT,DANGLE]
N0,N1,N2,N3,N4,N5,N6,N7,N8,N9=range(10)
D3=list(STAND); D2=dict(X=0.,Y=0.,lift=0.,wob=0.,sq=1.,rot=0.)
ez=lambda q:q*q*(3-2*q)
def wl(yaw,x,y,z,h=.34): c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); return (x*c+y*s,-x*s+y*c,z-h)
class Act:
    def __init__(s): s.K=[[] for _ in range(10)]; s.O=[[] for _ in range(10)]; s.A=[[] for _ in range(10)]; s.fx=[]; s.busy=[[] for _ in range(10)]
    def key(s,g,t,dur=.4,lin=False,**kw): s.K[g].append((t,dur,lin,kw))
    def over(s,g,a,b,fn): s.O[g].append((a,b,fn))            # replaces values while it lasts (pose clock)
    def add(s,g,a,b,fn): s.A[g].append((a,b,fn))             # adds to the flat movement (film clock)
    def state(s,g,t,keys):
        v=dict(REST[g],**D2); v={k:v[k] for k in keys}
        for t0,dur,lin,kw in sorted(s.K[g],key=lambda k:k[0]):
            if t<t0: break
            q=1. if dur<=0 else min((t-t0)/dur,1.); q=q if lin else ez(q)
            for k,w in kw.items():
                if k not in v: continue
                a=v[k]
                if k in ('prop','ps'): v[k]=w
                elif isinstance(w,(tuple,list)): v[k]=tuple(x+(y-x)*q for x,y in zip(a,w))
                else: v[k]=a+(w-a)*q
        return v
    def pose(s,g,t):
        tq=math.floor(t*PF+1e-6)/PF; v=s.state(g,tq,D3)
        for a,b,fn in s.O[g]:
            if a<=tq<b:
                for k,w in fn(tq-a).items(): v[k]=w(v[k]) if callable(w) else w
        r=lambda k,x: x if isinstance(x,(str,type(None))) else (tuple(round(round(y/.03)*.03,2) for y in x) if isinstance(x,(tuple,list)) else (round(round(x/3)*3,1) if k in ('yaw','roll','pitch','hy','hp','hr','pr','px','splay','tl','tr') else round(round(x/.03)*.03,2)))
        v={k:r(k,x)+0 if not isinstance(r(k,x),(str,tuple,type(None))) else r(k,x) for k,x in v.items()}
        if v['prop'] is None: v['ps']=1; v['pr']=v['px']=0
        return hashlib.md5(json.dumps(v,sort_keys=True).encode()).hexdigest()[:12],v
    def flat(s,g,t):
        v=s.state(g,t,D2)
        for a,b,fn in s.A[g]:
            if a<=t<b:
                for k,w in fn(t-a).items(): v[k]=v[k]*w if k=='sq' else v[k]+w
        return v
    # building blocks
    def hop(s,g,t0,h=26,d=.36):
        def f(u):
            u-=.18; o={}
            if u<0: o['sq']=1-.07*math.sin(math.pi*(u+.18)/.18)
            elif u<d: o['lift']=4*h*(u/d)*(1-u/d); o['sq']=1+.03*math.sin(math.pi*u/d)
            elif u<d+.22: o['sq']=1-.08*math.sin(math.pi*(u-d)/.22)
            if u>=d: q=u-d; o['wob']=14*math.exp(-2.8*q)*math.sin(2*math.pi*2.4*q)
            return o
        s.add(g,t0-.18,t0+d+1.6,f)
    def stand(s,g,t,d=.55): R=STAND; s.key(g,t,d,**{k:R[k] for k in ('h','LF','RF','tl','tr','splay','leg','LH','RH','roll','hr','hp','hy','yaw')}); s.over(g,t,t+d,lambda u:dict(pitch=lambda p:p+16*math.sin(math.pi*u/d)))
    def rest(s,g,t,d=.55): R=REST[g]; s.key(g,t,d,**{k:R[k] for k in R if k not in ('prop','ps','pr','px','bx')}); s.over(g,t,t+d,lambda u:dict(pitch=lambda p:p+16*math.sin(math.pi*u/d)) if R is not DANGLE else {})
    def sit(s,g,t,d=.55): s.key(g,t,d,**{k:SIT[k] for k in ('h','LF','RF','tl','tr','splay','leg','LH','RH')}); s.over(g,t,t+d,lambda u:dict(pitch=lambda p:p+16*math.sin(math.pi*u/d)))
    def shake(s,a,b,t,dur=2.0,step=10):       # a stands to the left of b
        gap=(HOME[b]-HOME[a]-2*step)/80/2
        for g,sg,S in ((a,1,'RH'),(b,-1,'LH')):
            H=lambda z,sg=sg:wl(27*sg,sg*(gap-.10),-.98,z); s.key(g,t,.45,yaw=27*sg,X=step*sg); s.key(g,t+.25,.4,**{S:H(1.24)})
            s.over(g,t+.75,t+.75+dur,lambda u,H=H,S=S:{S:H(1.24+.18*math.sin(2*math.pi*2*u)),'hp':round(4*math.sin(2*math.pi*2*u))})
            s.key(g,t+.9+dur,.4,**{S:STAND[S]}); s.key(g,t+1.1+dur,.45,yaw=0,X=0); s.busy[g].append((t-.3,t+dur+1.8))
    def run(s,g,t0,t1,x1,arms=True):
        x0=s.state(g,t0,D2)['X']; dr=1 if x1>x0 else -1; s.key(g,t0,.22,yaw=72*dr); s.key(g,t0,t1-t0,lin=True,X=x1)
        def f(u):
            p=2*math.pi*((math.floor(u*PF+.01)%6)/6); c,q=math.cos(p),math.sin(p); o=dict(LF=(-.36,-.30-.62*c,.20+.34*max(0,q)),RF=(.36,-.30+.62*c,.20+.34*max(0,-q)),tl=-30*max(0,q)+18*max(0,c)*(q<=0),tr=-30*max(0,-q)+18*max(0,-c)*(q>0),roll=5*q,pitch=9)
            if arms: o['LH']=(-.95,-.60+.5*c,.95)
            if arms=='both': o['RH']=(.95,-.60-.5*c,.95)
            return o
        s.over(g,t0+.1,t1,f); s.add(g,t0+.1,t1,lambda u:dict(lift=9*abs(math.sin(2*math.pi*u)))); s.busy[g].append((t0-.3,t1+.6))
def half_a(T):
    s=Act(); k,ov=s.key,s.over
    # a wave to whoever is on the sofa
    k(N7,2.2,.35,RH=(1.40,-.60,1.90)); ov(N7,2.6,5.2,lambda u:dict(RH=(1.40+.18*math.sin(2*math.pi*2*u),-.60,1.90),hr=round(5*math.sin(2*math.pi*u)))); k(N7,5.2,.4,RH=STAND['RH']); s.busy[N7].append((1.8,5.8))
    # 1 and 2 shake hands
    s.shake(N1,N2,5.6,2.0); s.busy[N1].append((5,10.2))
    # the snowball
    s.stand(N3,11.0); k(N3,11.9,.3,RH=(1.0,.15,.75),hy=-34); k(N3,12.7,.35,hy=30); k(N3,13.05,0,prop='ball'); k(N3,13.4,.35,RH=(1.22,-.30,1.85),yaw=26,roll=-9,hy=14); ov(N3,13.9,14.7,lambda u:dict(RH=(1.22+.05*math.sin(2*math.pi*2.5*u),-.30,1.85+.06*math.sin(2*math.pi*2.5*u))))
    k(N3,14.7,.20,RH=(1.15,-1.0,1.35),roll=8); k(N3,14.83,0,prop=None); s.fx.append(('throw',14.83,.52,(1142+105,1925),(1570-52,1925),95)); s.busy[N3].append((10.8,24))
    s.key(N4,14.62,.20,h=.02,pitch=20,hp=14); s.key(N4,15.45,.4,h=.34,pitch=0,hp=0); s.busy[N4].append((14,24))
    hit=15.35; s.fx.append(('puff',hit,1570-50,1925)); k(N5,hit,.10,roll=13,hr=10); k(N5,hit+.2,.5,roll=0,hr=0); ov(N5,hit+.75,hit+1.75,lambda u:dict(hy=round(22*math.sin(2*math.pi*2*u)))); s.hop(N5,hit+.05,16); s.busy[N5].append((14.4,24.5))
    k(N3,15.5,.35,yaw=-24,roll=0,hy=-26,hp=-12,RH=(.55,.45,.5),LH=(-.55,.45,.5)); ov(N3,16.2,20.4,lambda u:dict(roll=round(4*math.sin(2*math.pi*.5*u))))       # who, me?
    k(N5,17.4,.35,hy=-46); k(N4,17.9,.3,yaw=14,hy=20); ov(N4,18.1,19.0,lambda u:dict(hy=20+round(20*math.sin(2*math.pi*2*u)))); k(N4,19.1,.3,yaw=0,hy=-20,LH=(-1.55,-.60,1.35)); s.hop(N4,19.2,14)
    k(N5,20.0,.3,LH=(-1.38,-.75,1.75)); ov(N5,20.3,21.8,lambda u:dict(LH=(-1.38+.15*math.sin(2*math.pi*3*u),-.75,1.75))); k(N5,21.9,.4,LH=SIT['LH'],hy=0); k(N4,21.2,.4,LH=STAND['LH'],hy=0); k(N3,20.6,.3,hy=20,hp=0); s.hop(N3,20.9,12); s.hop(N3,21.4,12); s.rest(N3,22.6)
    # 1 nods off, 0 has a twig
    s.sit(N1,20.5); k(N1,21.8,1.2,hr=12,hp=12,roll=5); s.fx.append(('zz',23.4,31.6,N1)); s.add(N1,22.6,32.0,lambda u:dict(sq=1+.012*math.sin(2*math.pi*u/3),rot=.8*math.sin(2*math.pi*u/3))); s.busy[N1].append((20,40.5))
    s.stand(N0,25.0); k(N0,26.0,.3,RH=(1.0,.15,.7),hy=22); k(N0,26.3,0,prop='twig',pr=0); k(N0,26.5,.1,Y=3); k(N0,31.7,.2,Y=0); k(N0,26.6,.5,RH=wl(48,1.15,-.55,1.15),yaw=48,X=34,prop='twig',pr=57,px=10); ov(N0,27.5,31.4,lambda u:dict(pr=57+9*round(math.sin(2*math.pi*2*u)))); s.busy[N0].append((24.5,41))
    for a in (28.6,29.9): ov(N1,a,a+.5,lambda u:dict(hy=round(16*math.sin(2*math.pi*2*u))))
    k(N1,30.7,.6,hp=-20,hr=0,roll=0); k(N1,31.5,.12,hp=26,pitch=16); s.fx.append(('sneeze',31.55,N1)); s.hop(N1,31.6,30); k(N1,31.95,.4,hp=0,pitch=0)
    k(N0,31.6,.25,yaw=0,X=-10,RH=(1.0,.2,.7),pr=0,px=0,hp=-8); k(N0,31.85,0,prop=None); s.hop(N0,31.65,34); s.stand(N1,32.6); k(N1,33.3,.35,yaw=-46,LH=(-1.05,-.35,.75),RH=(1.05,-.35,.75)); ov(N1,33.8,35.3,lambda u:dict(hy=round(18*math.sin(2*math.pi*1.5*u)))); k(N0,33.2,.3,hp=0,hy=-30); k(N0,34.4,.3,hy=24)
    for a in (34.9,35.3,35.7): s.hop(N0,a,9,.22)
    k(N1,35.6,.4,yaw=0,LH=STAND['LH'],RH=STAND['RH']); s.shake(N0,N1,36.4,1.5); s.rest(N0,39.8)
    # 9 drops one on 8
    k(N9,34.0,.35,LH=(-.9,.1,.7),hy=20); k(N9,34.5,0,prop='ball',ps=0); k(N9,34.7,.45,LH=(-1.95,-.55,1.25),hy=-32,roll=-9); k(N9,36.2,0,prop=None); s.fx.append(('drop',36.2,.42,(2475-165,1800),(2212+38,1735))); k(N9,36.5,.4,LH=DANGLE['LH'],roll=0,hy=28,hp=-10); s.busy[N9].append((33.6,43))
    hit=36.62; s.fx.append(('puff',hit,2212+34,1745)); k(N8,hit,.12,h=-.30,hr=8); k(N8,hit+.2,.3,h=-.16,hr=0); s.hop(N8,hit+.1,20); s.stand(N8,37.5); k(N8,38.2,.35,yaw=36,hp=-14); k(N8,38.6,.3,RH=(1.38,-.60,1.9)); ov(N8,38.9,40.4,lambda u:dict(RH=(1.38+.14*math.sin(2*math.pi*3*u),-.60,1.9))); k(N8,40.5,.4,RH=STAND['RH'],yaw=0,hp=0); k(N9,40.6,.4,hy=-20,hp=0); ov(N9,41.2,42.4,lambda u:dict(hr=round(7*math.sin(2*math.pi*1.5*u)))); k(N9,42.6,.4,hy=0); s.rest(N8,42.4); s.busy[N8].append((36.4,43.2))
    # 6 takes 7's candy cane and runs
    k(N7,41.6,.3,LH=(-1.0,.1,.7)); k(N7,41.9,0,prop='cane',ps=0); k(N7,42.1,.4,LH=(-1.08,-.80,1.15)); k(N7,43.0,.4,hy=26); s.busy[N7].append((41.4,59)); s.busy[N6].append((42.5,59))
    k(N6,43.4,.4,hy=30); k(N6,44.2,.35,yaw=40,RH=wl(40,1.28,-.55,1.45),X=26); k(N7,44.62,0,prop=None); k(N6,44.62,0,prop='cane',ps=1); k(N6,44.8,.3,RH=(1.0,-.75,1.45),X=10); k(N7,45.0,.25,hy=-30,LH=STAND['LH']); s.hop(N7,45.2,22); k(N6,45.1,.2,Y=24); k(N7,45.6,.2,Y=28)
    s.run(N6,45.3,50.2,-1330); s.run(N7,46.1,50.9,-1390,'both'); s.run(N6,50.5,55.0,-40); s.run(N7,51.2,55.6,-10,'both')
    for g,t in ((N6,55.0),(N7,55.6)): k(g,t,.3,**{q:STAND[q] for q in ('LF','RF','tl','tr','roll','pitch','yaw')},LH=STAND['LH'],RH=(STAND['RH'] if g==N7 else (1.0,-.75,1.45)))
    k(N6,55.8,.35,yaw=40,X=26,Y=0,RH=wl(40,1.28,-.55,1.45)); k(N7,55.9,.35,yaw=-30,X=0,Y=0); k(N7,56.3,.3,LH=(-1.08,-.80,1.15)); k(N6,56.65,0,prop=None); k(N7,56.65,0,prop='cane',ps=0); k(N6,56.8,.35,yaw=0,hy=0,X=0,RH=STAND['RH']); k(N7,57.0,.35,yaw=0,hy=0); s.hop(N7,57.3,16); k(N7,58.2,.25,LH=(-.9,.1,.7)); k(N7,58.45,0,prop=None); k(N7,58.5,.3,LH=STAND['LH'])
    def watch(g):
        def f(u):
            t=45.5+u; x=HOME[N6]+s.state(N6,t,D2)['X']; a=math.degrees(math.atan2(x-HOME[g],230)); return dict(hy=12*round(max(-58,min(58,a))/12),hp=6)
        return f
    for g in (N0,N1,N2,N3,N4,N5,N8,N9): ov(g,45.5,55.6,watch(g)); s.busy[g].append((45,56))
    # everybody dances
    ears=lambda q:dict(LH=(-1.44,-.50,1.66+.20*q),RH=(1.44,-.50,1.66-.20*q),roll=4*q); tail=lambda q:dict(LH=(-.80,.42,.62+.12*q),RH=(.80,.42,.62-.12*q),roll=6*q,pitch=9)
    for g in range(10):
        a=59.0+.06*g; s.busy[g].append((58.6,81))
        if g!=N9: s.stand(g,a) if REST[g] is not STAND else None
        for t0,fn in ((60.4,ears),(63.4,tail),(68.4,ears)): ov(g,t0,t0+3.0-(.6 if fn is ears and t0>68 else 0),lambda u,fn=fn:{x:y for x,y in fn(round(math.sin(2*math.pi*1.0*u),1)).items() if g!=N9 or x not in ('pitch',)})
        if g!=N9:
            s.add(g,60.4,66.4,lambda u:dict(lift=15*abs(math.sin(2*math.pi*u)),X=26*math.sin(math.pi*u),sq=1-.03*abs(math.cos(2*math.pi*u)))); s.add(g,68.4,70.8,lambda u:dict(lift=15*abs(math.sin(2*math.pi*u)),X=26*math.sin(math.pi*u/1.2)))
            ov(g,66.6+.08*g,67.8+.08*g,lambda u:dict(yaw=(30*round(u*PF/14.4*12))%360,LH=(-1.3,-.3,1.35),RH=(1.3,-.3,1.35))); s.add(g,66.6+.08*g,67.8+.08*g,lambda u:dict(lift=12*abs(math.sin(math.pi*u/.4))))
        else: s.add(g,60.4,70.8,lambda u:dict(lift=5*abs(math.sin(2*math.pi*u))))
        b=71.2+.13*g; k(g,b,.25,LH=(-1.50,-.55,2.05),RH=(1.50,-.55,2.05),hp=-6); s.hop(g,b+.1,34 if g!=N9 else 14); s.hop(g,b+1.4,34 if g!=N9 else 14)
        k(g,b+3.0,.5,LH=STAND['LH'] if g!=N9 else DANGLE['LH'],RH=STAND['RH'] if g!=N9 else DANGLE['RH'],hp=0)
        if REST[g] is SIT: s.rest(g,76.2+.17*g)
    idle(s,T,12); return s
def half_c(T):
    """Midnight: everybody jumps, dances and spins. Starts and ends with the arms in the air."""
    s=Act(); k,ov=s.key,s.over; UP=dict(LH=(-1.50,-.55,2.05),RH=(1.50,-.55,2.05)); N=5; P=T/N; r=np.random.default_rng(31)
    ears=lambda q:dict(LH=(-1.44,-.50,1.66+.20*q),RH=(1.44,-.50,1.66-.20*q),roll=4*q)
    pump=lambda q:dict(LH=(-1.50,-.55,2.05-.24*max(q,0)),RH=(1.50,-.55,2.05-.24*max(-q,0)),roll=3*q)
    for g in range(10):
        D=g==N9; s.busy[g].append((-9,T+9)); k(g,0,0,hp=-6,**({} if D else {x:STAND[x] for x in ('h','LF','RF','tl','tr','splay','leg')}),**UP); H=12 if D else 30; ph=r.uniform(0,.5)
        dn=dict(LH=(DANGLE if D else STAND)['LH'],RH=(DANGLE if D else STAND)['RH'])
        for n in range(N):
            a=n*P+.3
            for lo,hi in ((0,4.6),(12.6,14.2)):
                ov(g,a+lo,a+hi,lambda u,ph=ph:pump(round(math.sin(2*math.pi*(1.25*u+ph)),1)))
                t=a+lo+.2+ph
                while t<a+hi-.5: s.hop(g,t,H*r.uniform(.7,1.1)); t+=r.uniform(1.0,1.5)
            ov(g,a+5.2,a+8.4,lambda u:ears(round(math.sin(2*math.pi*1.25*u),1))); s.add(g,a+5.2,a+8.4,lambda u,D=D:dict(lift=(5 if D else 14)*abs(math.sin(2*math.pi*1.25*u)),X=0 if D else 24*math.sin(2*math.pi*u/3.2)))
            if not D: ov(g,a+8.7+.07*g,a+9.9+.07*g,lambda u:dict(yaw=(30*round(u*PF/14.4*12))%360,LH=(-1.3,-.3,1.35),RH=(1.3,-.3,1.35))); s.add(g,a+8.7+.07*g,a+9.9+.07*g,lambda u:dict(lift=12*abs(math.sin(math.pi*u/.4))))
            w=a+10.9+.11*g; k(g,w-.35,.25,hp=6,**dn); k(g,w,.18,hp=-6,**UP); s.hop(g,w+.05,H*1.15)
    return s
def idle(s,T,seed):
    k,ov=s.key,s.over
    # small glances in between, for whoever has nothing to do
    r=np.random.default_rng(seed)
    for g in range(10):
        t=r.uniform(1,4)
        while t<T-3:
            if not any(a-2.4<t<b+.3 for a,b in s.busy[g]): a=float(r.choice([-21,-15,15,21])); k(g,t,.35,hy=a); k(g,t+r.uniform(1.1,1.9),.35,hy=0)
            t+=r.uniform(3.2,6.5)
        if REST[g] is SIT:       # toes
            t=r.uniform(2,5)
            while t<T-4:
                if not any(a-2.2<t<b+.3 for a,b in s.busy[g]): ov(g,t,t+2,lambda u:dict(tl=68+12*round(math.sin(2*math.pi*u),0),tr=68-12*round(math.sin(2*math.pi*u),0)))
                t+=r.uniform(5,9)
    sw=20/ T*round(T/1.8)/20     # the legs of 9 swing a whole number of times
    def legs(u):
        p=math.floor((u*sw%1)*10)/10*2*math.pi; q=math.sin(p); return dict(LF=(-.44,-1.18-.26*max(q,0),-1.02+.12*max(q,0)),tl=12+22*max(q,0),RF=(.44,-1.18-.26*max(-q,0),-1.02+.12*max(-q,0)),tr=12+22*max(-q,0))
    ov(N9,0,T,legs)
def half_b(T):
    s=Act(); k,ov=s.key,s.over
    up=lambda S:(1.40 if S=='RH' else -1.40,-.60,1.90)
    def wave(g,a,b,S='RH'):
        sg=1 if S=='RH' else -1; k(g,a,.35,**{S:up(S)}); ov(g,a+.4,b,lambda u:{S:(sg*(1.40+.18*math.sin(2*math.pi*2*u)),-.60,1.90),'hr':round(5*math.sin(2*math.pi*u))}); k(g,b,.4,**{S:REST[g][S]}); s.busy[g].append((a-.4,b+.6))
    # 8 and 9: high five between the floor and the gift box
    s.stand(N8,2.0); k(N8,2.8,.35,yaw=24,hp=-9); k(N9,2.8,.35,hy=-30,roll=-6)
    for t in (3.6,4.5,5.4): k(N8,t,.22,RH=wl(24,1.62,-.70,2.42)); k(N8,t+.28,.3,RH=(1.05,-.8,1.15)); k(N9,t,.22,LH=(-1.62,-.60,.72)); k(N9,t+.28,.3,LH=(-1.35,-.6,1.45)); s.hop(N8,t-.05,22,.3)
    k(N8,6.3,.4,yaw=0,hp=0,RH=STAND['RH']); k(N9,6.3,.4,hy=0,roll=0,LH=DANGLE['LH']); s.rest(N8,7.2); s.busy[N8].append((1.6,8)); s.busy[N9].append((2.4,7))
    # 1 has the remote. Dance - pause - a little push - play
    k(N1,8.6,.35,RH=(1.0,.15,.7)); k(N1,9.0,0,prop='remote',pr=0,px=20); k(N1,9.0,.1,Y=3); k(N1,22.6,.2,Y=0); k(N1,9.1,.4,RH=(1.05,-.75,1.15),prop='remote',pr=8,px=20); s.busy[N1].append((8.2,25))
    a,p,q,e=10.4,14.4,18.6,21.6      # dance, pause, play, end
    def clock(t): return min(t,p) if t<q else t-(q-p)
    for g in (N0,N2,N3,N4,N5,N6,N7,N8):
        if REST[g] is SIT: s.stand(g,a-1.0+.05*g)
        def f(u,g=g): t=clock(a+u)-a; w=round(math.sin(2*math.pi*(t+.07*g)),1); return dict(LH=(-1.44,-.50,1.55+.35*w),RH=(1.44,-.50,1.55-.35*w),roll=5*w,yaw=round(12*w))
        ov(g,a,e,f); s.add(g,a,e,lambda u,g=g:(lambda t:dict(lift=17*abs(math.sin(2*math.pi*(t+.07*g))),X=16*math.sin(math.pi*(t+.07*g))))(clock(a+u)-a)); s.busy[g].append((a-1.5,e+1.6))
        k(g,e,.35,yaw=0,roll=0,LH=STAND['LH'],RH=STAND['RH'])
        if REST[g] is SIT: s.rest(g,e+.5+.06*g)
    ov(N9,a,e,lambda u:(lambda t:dict(LH=(-1.3,-.4,1.45+.3*round(math.sin(2*math.pi*t),1)),RH=(1.3,-.4,1.45-.3*round(math.sin(2*math.pi*t),1)),**({} if not p<=a+u<q else dict(LF=(-.44,-1.30,-.96),tl=24,RF=(.44,-1.18,-1.02),tr=12))))(clock(a+u)-a)); s.busy[N9].append((a-1,e+1))
    for t in (p-.25,q-.25): k(N1,t-.35,.25,yaw=30,RH=(1.28,-.80,1.45),pr=34); k(N1,t+.15,.08,RH=(1.34,-.80,1.40)); k(N1,t+.5,.3,RH=(1.05,-.75,1.15),pr=8,yaw=0)
    k(N1,p+.9,.3,hy=30); k(N1,p+1.5,.35,yaw=34,RH=wl(34,1.62,-.55,1.55),pr=60,X=16); s.add(N2,p+1.75,q,lambda u:dict(rot=(9*math.exp(-1.3*u)*math.sin(2*math.pi*1.25*u)*1.4),wob=0.)); k(N1,p+2.2,.3,X=0,RH=(1.05,-.75,1.15),pr=8); ov(N1,p+2.6,q-.7,lambda u:dict(roll=4*round(math.sin(2*math.pi*2*u))))
    k(N1,22.4,.35,RH=(1.0,.15,.7),pr=0,hy=0,yaw=0); k(N1,22.8,0,prop=None,pr=0,px=0); k(N1,22.9,.35,RH=STAND['RH'])
    # 5 gives 4 a present, with a snowball in it
    s.stand(N5,25.0); k(N5,25.8,.3,LH=(-1.0,.15,.7)); k(N5,26.1,0,prop='gift',ps=0); k(N5,26.3,.4,yaw=-27,LH=wl(-27,-1.0,-1.05,1.15)); k(N4,26.6,.4,yaw=27,hy=6); s.busy[N5].append((24.6,38)); s.busy[N4].append((26,38))
    k(N4,27.5,.4,RH=wl(27,1.22,-1.05,1.15)); k(N5,28.0,0,prop=None); k(N4,28.0,0,prop='gift',ps=1); k(N5,28.1,.4,LH=STAND['LH']); k(N4,28.3,.4,yaw=0,RH=(1.10,-.85,1.35),hy=0,hr=12); ov(N4,29.0,30.4,lambda u:dict(RH=(1.10+.09*round(math.sin(2*math.pi*3*u),1),-.85,1.35))); s.hop(N4,30.6,14)
    k(N4,30.5,.3,RH=(.55,-1.05,1.0),hr=0,hp=10); s.fx.append(('puff',31.4,1356+30,1950)); k(N4,31.4,0,prop=None); k(N4,31.4,.10,hp=-20,pitch=-8); s.hop(N4,31.42,26); k(N4,31.8,.4,hp=0,pitch=0,RH=STAND['RH']); ov(N4,32.3,33.3,lambda u:dict(hy=round(20*math.sin(2*math.pi*2*u))))
    k(N5,31.6,.3,yaw=0,LH=(-.60,-1.0,1.05),RH=(.60,-1.0,1.05))
    for t in (31.9,32.25,32.6,32.95,33.3): s.hop(N5,t,8,.2)
    k(N4,33.6,.35,yaw=27); k(N4,33.9,.25,RH=(1.38,-.7,1.7)); ov(N4,34.2,35.0,lambda u:dict(RH=(1.38+.14*math.sin(2*math.pi*3*u),-.7,1.7))); k(N4,35.0,.3,RH=STAND['RH'],yaw=0); k(N5,35.0,.35,LH=STAND['LH'],RH=STAND['RH']); s.rest(N5,36.6)
    # sit down together and sway to a song
    for g in range(10):
        if REST[g] is STAND: s.sit(g,38.4+.12*g)
        ov(g,41.0,50.0,lambda u:(lambda w:dict(roll=9*w,hr=6*w))(round(math.sin(2*math.pi*u/3),1))); s.busy[g].append((38,52))
        if REST[g] is STAND: s.stand(g,50.6+.10*g)
    # 3 falls asleep; 2 sneaks up
    k(N3,53.0,1.2,hr=-12,hp=12,roll=-5); s.fx.append(('zz',54.6,60.2,N3)); s.busy[N3].append((52.5,66)); s.add(N3,53.6,60.2,lambda u:dict(sq=1+.012*math.sin(2*math.pi*u/3)))
    k(N2,55.8,.4,yaw=27,hy=8,LH=(-.5,-1.05,1.25),RH=(.5,-1.05,1.25)); ov(N2,56.4,58.4,lambda u:dict(h=.34-.10*abs(round(math.sin(2*math.pi*u),1)),roll=5*round(math.sin(2*math.pi*u)))); k(N2,56.4,2.0,lin=True,X=44); s.busy[N2].append((55.4,66))
    k(N2,59.8,.16,LH=(-1.45,-.6,2.0),RH=(1.45,-.6,2.0),hp=-10); s.hop(N2,59.9,30); k(N3,60.15,.10,hr=0,hp=-14,roll=0,LH=(-1.45,-.5,1.8),RH=(1.45,-.5,1.8)); s.hop(N3,60.2,58,.5); k(N3,60.9,.4,LH=SIT['LH'],RH=SIT['RH'],hp=0); k(N3,61.4,.35,hy=-34)
    k(N2,60.7,.35,LH=(-.60,-1.0,1.05),RH=(.60,-1.0,1.05),hp=0)
    for g in (N1,N2,N4,N5,N6): [s.hop(g,t+.05*g,8,.2) for t in (61.0,61.4,61.8,62.2)]
    k(N2,62.8,.6,X=0,yaw=0,hy=0,LH=STAND['LH'],RH=STAND['RH']); k(N3,63.0,.35,hy=0)
    # everybody waves, one after the other
    for g in range(10): wave(g,67.0+.28*g,73.6+.10*g); s.hop(g,67.2+.28*g,18 if g!=N9 else 8)
    idle(s,T,31); return s
if __name__=='__main__':
    import sys; T=1961/FPS; s=dict(a=half_a,b=half_b,c=half_c)[sys.argv[1]](T); tot=0; o=[]
    for g in range(10):
        P={}
        for n in range(1961): h,v=s.pose(g,n/FPS); P[h]=P.get(h,0)+1; last=h; first=first if n else h
        tot+=len(P); o.append((g,len(P))); assert s.pose(g,0)[1]=={**s.pose(g,(1960)/FPS)[1],**{k:s.pose(g,0)[1][k] for k in (('LF','RF','tl','tr') if g==9 else ())}},(g,'loop does not close')
        d={}; [d.setdefault(*s.pose(g,n/FPS)) for n in range(1961)]; json.dump(list(d.items()),open(f'chk_{g}.json','w'))
        f0,f1=s.flat(g,0),s.flat(g,1960/FPS); assert all(abs(f0[k]-f1[k])<.6 for k in f0),(g,f0,f1)
    print(o,'poses',tot,'=> min',round(tot*1.7/60,1))
