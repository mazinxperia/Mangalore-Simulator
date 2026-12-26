"""The two red-white barriers of the NorthernSky gate stand up, so that one can walk out. -> glb/gate_open.glb (SM_Gate_S3_Open, SM_Gate_S5_Open)"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *
src=open(__file__.replace('a30_gate_open.py','a25_old_highway.py')).read(); exec(src[src.index('def load(fn):'):src.index("NEW={")],globals()); D=load(MOD+'Gate.glb'); G=GLB()
ARM=[(np.array([-68.83,105.30]),np.array([-67.48,100.91])),(np.array([-67.06,99.25]),np.array([-65.55,94.29]))]; A=math.radians(80); n=0
for nm in('SM_Main_Gate_S3','SM_Main_Gate_S5'):
    L=[]
    for m,P,N,U,F in D[nm]:
        P,N=P.copy(),N.copy()
        if m in('MI_Goal_White','MI_Pipe_Red'):
            for h,e in ARM:
                d=(e-h)/np.linalg.norm(e-h); q=P[:,:2]-h; al=q@d; ac=np.abs(q@np.array([-d[1],d[0]])); k=(al>-.3)&(al<6)&(ac<.35)&(P[:,2]>-5.9)&(P[:,2]<-5.1); n+=int(k.sum()); z=P[k,2]+5.485; a=al[k]; na=a*math.cos(A)-z*math.sin(A); nz=a*math.sin(A)+z*math.cos(A); P[k,:2]+=np.outer(na-a,d); P[k,2]=-5.485+nz; b=N[k,:2]@d; c=N[k,2]; N[k,:2]+=np.outer(b*math.cos(A)-c*math.sin(A)-b,d); N[k,2]=b*math.sin(A)+c*math.cos(A)
        L.append(dict(mat=m,P=P,F=F,N=N,UV=[U]))
    G.add(nm.replace('Main_Gate','Gate')+'_Open',L)
G.save(OUT+'glb/gate_open.glb'); say('corners turned',n,'ALLDONE')
