"""Invisible exact solid shape of all compound walls, one tile mesh per 400 m. -> glb/wallcol_XX.glb"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import glob,os
f0=np.load(OUT+'wall_pieces.npz'); f={k:f0[k] for k in f0.files}; n=len(f['px']); t=((f['px']+5200)//400).astype(int)*100+((f['py']+5200)//400).astype(int); V=np.stack([np.stack([f['px'],f['py'],f['za']],1),np.stack([f['qx'],f['qy'],f['zb']],1),np.stack([f['qx'],f['qy'],f['tb']],1),np.stack([f['px'],f['py'],f['ta']],1)],1); o=np.argsort(t,kind='stable'); t=t[o]; V=V[o]; T=np.unique(t); [os.remove(q) for q in glob.glob(OUT+'glb/wallcol_*.glb')]
for b in range(0,len(T),160):
    G=GLB()
    for k in T[b:b+160]: a,c=np.searchsorted(t,[k,k+1]); P=V[a:c].reshape(-1,3); F=(np.arange(c-a)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3); G.add(f'SM_WallCol_{k//100:02d}_{k%100:02d}',[dict(mat='W_Metal',P=P,F=F,N=np.tile([0,0,1.],(len(P),1)),UV=[np.zeros((len(P),2))])])
    G.save(OUT+f'glb/wallcol_{b//160:02d}.glb')
say('pieces',n,'tiles',len(T),'ALLDONE')
