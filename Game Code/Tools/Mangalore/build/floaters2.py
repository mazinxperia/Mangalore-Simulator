import sys; sys.path[:0]=[r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Blender Models\scripts\photos\work\pylib',r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Game Project\NorthernSkyCity\Tools\Mangalore\build']
from mlib import *; from scipy.spatial import cKDTree
D=OUT+'inst/'; J=json.load(open(D+'index.json')); R=lambda f:np.fromfile(D+f['file']+'.bin','<f4').reshape(-1,10+f.get('cd',0))[:,:3]/100
p=np.load(OUT+'plan.npz'); print({k:p[k].shape for k in list(p.files)[:30]})
hz=np.load(OUT+'houses_z.npy') if os.path.exists(OUT+'houses_z.npy') else None; print('houses_z',None if hz is None else hz.shape)
k0=p['arch']>=0; hx,hy=p['x'][k0],p['y'][k0]; z0=p['z'][k0]; print('house level minus ground',np.percentile(p['z'][k0],[5,50,95])); T=cKDTree(np.c_[hx,hy]); BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); from scipy.ndimage import binary_dilation; NB=binary_dilation(BR,iterations=5); out=[]
for g in('Clutter','Details','StreetLife','People','PeopleDry','Street','Yards','YardTrees','Extras'):
    for f in J.get(g,[]):
        a=R(f)
        if not len(a): continue
        x,y,z=a[:,0],-a[:,1],a[:,2]; nb=NB[np.clip(((y+E)*2).astype(int),0,NB.shape[0]-1),np.clip(((x+E)*2).astype(int),0,NB.shape[1]-1)]
        if nb.sum()<30: continue
        d,i=T.query(np.c_[x[nb],y[nb]],k=3); h=z[nb][:,None]-z0[i]; j=np.abs(h).argmin(1); h=h[np.arange(len(h)),j]; out.append((round(float((h>1.15).mean()*100),1),g,f['mesh'].split('/')[-1],int(nb.sum()),round(float(np.median(h)),2),round(float(np.percentile(h,95)),2)))
out.sort(key=lambda t:-t[0]*t[3]); [print(o) for o in out[:40]]
