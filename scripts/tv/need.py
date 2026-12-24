# which poses are needed: all, or only those at the given seconds
import sys,json; from choreo import *
h=sys.argv[1]; T=1961/FPS; s=dict(a=half_a,b=half_b,c=half_c)[h](T); ts=[float(x) for x in sys.argv[2:]] or [n/12 for n in range(981)]; ts=[round(t*24)/24 for t in ts]; tot=0
for g in range(10): d={}; [d.setdefault(*s.pose(g,t)) for t in ts]; json.dump(list(d.items()),open(f'p{h}{g}.json','w')); tot+=len(d)
print(tot,'poses')
