"""Which plants of the first map stand on a new road, in a house or in the air? -> old_plants_out.json"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from collections import Counter
K=json.load(open(OUT+'old_plants.json')); A=np.fromfile(OUT+'old_plants.bin','<f4').reshape(-1,3); Z=np.load(OUT+'ground.npy',mmap_mode='r'); DR=np.load(OUT+'droad.npy',mmap_mode='r'); DB=np.load(OUT+'dbuild.npy',mmap_mode='r'); CM=np.load(OUT+'compound.npy',mmap_mode='r'); x,y,z=A[:,0]/100,-A[:,1]/100,A[:,2]/100; r=((E-y)/ST).round().astype(int); c=((x+E)/ST).round().astype(int); g=np.asarray(Z[r,c],float); dr=np.asarray(DR[r,c],float); db=np.asarray(DB[r,c],float); cm=np.asarray(CM[r,c])>0
road=~cm&(dr<.35); house=~cm&(db<.4); air=~cm&(np.abs(z-g)>.45); bad=road|house|air; print('plants',len(A),'in the compound',cm.sum(),'on roads',road.sum(),'in houses',house.sum(),'too high or low',air.sum(),'all out',bad.sum()); o=0; J={}; T=Counter()
for n,k in K:
    q=np.flatnonzero(bad[o:o+k]); o+=k
    if len(q): J[n]=q.tolist(); T[n.split('|')[0]]+=len(q)
json.dump(J,open(OUT+'old_plants_out.json','w')); print(T.most_common(12))
