import sys; sys.path[:0]=[r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Blender Models\scripts\photos\work\pylib',r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Game Project\NorthernSkyCity\Tools\Mangalore\build']
from mlib import *; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates
D=OUT+'inst/'; J=json.load(open(D+'index.json')); Z=np.load(OUT+'ground.npy',mmap_mode='r'); q=np.load(OUT+'road_samples.npz',allow_pickle=True); X,Y,RZ,HW,BRD=q['x'],q['y'],q['z'],q['hw'],q['br'].astype(bool); T=cKDTree(np.c_[X,Y][::2]); BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool)
from scipy.ndimage import binary_dilation; NB=binary_dilation(BR,iterations=5)      # up to 2.5 m around houses
R=lambda f:np.fromfile(D+f['file']+'.bin','<f4').reshape(-1,10+f.get('cd',0))[:,:3]/100
def gz(x,y): r=(E-y)/ST; c=(x+E)/ST; r0=np.clip(r.astype(int),0,N-2); c0=np.clip(c.astype(int),0,N-2); fr,fc=r-r0,c-c0; return Z[r0,c0]*(1-fr)*(1-fc)+Z[r0+1,c0]*fr*(1-fc)+Z[r0,c0+1]*(1-fr)*fc+Z[r0+1,c0+1]*fr*fc
out=[]
for g in('Clutter','Details','StreetLife','Street','Extras','Life','Litter','People','PeopleDry','Vehicles','Animals','Yards','YardTrees','Green','Trees','Median','Shore','Landmarks','Poles'):
    for f in J.get(g,[]):
        if 'Glass' in f['mesh']: continue
        a=R(f); s=np.random.default_rng(1).permutation(len(a))[:4000]; a=a[s]
        if not len(a): continue
        x,y,z=a[:,0],-a[:,1],a[:,2]; G=np.array(gz(x,y)); d,i=T.query(np.c_[x,y],workers=-1); i=i*2; on=d<HW[i]+3.; top=np.where(on&(np.abs(RZ[i]-z)<np.abs(G-z)),RZ[i],G); h=z-top; nb=NB[np.clip(((y+E)*2).astype(int),0,NB.shape[0]-1),np.clip(((x+E)*2).astype(int),0,NB.shape[1]-1)]
        fl=(h>.45)&~nb; un=(h<-.45)&~nb; out.append((round(float(fl.mean()*100),1),round(float(un.mean()*100),1),g,f['mesh'].split('/')[-1],f['n'],round(float(np.median(h[~nb])) if (~nb).any() else 0,2)))
out.sort(key=lambda t:-t[0]*t[4]); print('% over the ground, % under, group, mesh, pieces, middle height'); [print(o) for o in out[:34]]; out.sort(key=lambda t:-t[1]*t[4]); print('--- under'); [print(o) for o in out[:16]]
