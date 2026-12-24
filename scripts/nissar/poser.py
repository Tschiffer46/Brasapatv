# The resting poses, shared by the choreography and the test renders.
import copy
STAND=dict(yaw=0,h=.34,bx=0,roll=0,pitch=0,hy=0,hp=0,hr=0,LH=(-.92,-.80,.62),RH=(.92,-.80,.62),LF=(-.38,-.30,.20),RF=(.38,-.30,.20),tl=0,tr=0,splay=14,leg=.32,prop=None,ps=1,pr=0,px=0)
SIT=dict(STAND,h=-.16,LH=(-.98,-.92,.40),RH=(.98,-.92,.40),LF=(-.56,-1.42,.36),RF=(.56,-1.42,.36),tl=68,tr=68,splay=20,leg=.62)
DANGLE=dict(STAND,h=-.18,LH=(-1.02,-.66,.32),RH=(1.02,-.66,.32),LF=(-.44,-1.18,-1.02),RF=(.44,-1.18,-1.02),tl=12,tr=12,splay=10,leg=.70)
