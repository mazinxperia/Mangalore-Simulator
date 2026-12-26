"""Points on every road where somebody walks (middle and both sides, every 2.5 m) for q_walls.py. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
import numpy as np; from roadfield import *
R=Roads(step=2.5); P=[]
for f in(-.62,0.,.62): P.append(np.stack([R.x+R.nx*R.hw*f,R.y+R.ny*R.hw*f,R.z],1))
P=np.concatenate(P); P=np.concatenate([[[-655.,645.,.0]],P]); P=np.stack([P[:,0]*100,-P[:,1]*100,P[:,2]*100],1).astype('<f4'); P.tofile(OUT+'walk_points.bin'); print(len(P),P[0],P.min(0),P.max(0))
