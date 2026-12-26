"""Big things that stand on a driving lane (boats, stalls, gates, poles, clutter, yard things) go out. args: <pylib> [do]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from scipy.spatial import cKDTree; import os,shutil,glob
z=np.load(OUT+'life/lanes.npz'); rk=np.repeat(z['rank'],np.diff(z['first'])); P=z['P'][rk<=3]; T=cKDTree(P); D=OUT+'inst/'; J=json.load(open(D+'index.json')); SZ={}
for f in glob.glob(OUT+'glb/*.glb')+glob.glob(OUT+'free/glb/*.glb'):
    b=open(f,'rb').read(1<<22); n=struct.unpack('<I',b[12:16])[0]; b=b if len(b)>20+n else open(f,'rb').read(20+n); j=json.loads(b[20:20+n])
    for m in j['meshes']: a=[j['accessors'][p['attributes']['POSITION']] for p in m['primitives']]; SZ[m['name']]=(np.min([q['min'] for q in a],0),np.max([q['max'] for q in a],0))
for g in('Shore','Life','StreetLife','Street','Clutter','Extras','Details','Poles','Trees','YardTrees','Gates','Yards','Dress','Landmarks','Animals'):
    for k in J[g]:
        s=SZ.get(k['mesh'].split('/')[-1])
        if s is None or not k['n'] or k['mesh'].endswith('_wood'): continue
        a=np.fromfile(D+k['file']+'.bin','<f4').reshape(-1,10+k['cd']); tree=g in('Trees','YardTrees','Poles'); x0,z0,y0=s[0]; x1,z1,y1=s[1]; y0,y1=-y1,-y0
        if z1<.35: continue
        if tree: x0=y0=-.15; x1=y1=.15
        yaw=-2*np.arctan2(a[:,5],a[:,6]); c,n_=np.cos(yaw),np.sin(yaw); hit=np.zeros(len(a),bool)
        for u in np.linspace(x0,x1,2 if x1-x0<1 else 6):
            for v in np.linspace(y0,y1,2 if y1-y0<1 else 5): u_,v_=u*a[:,7],v*a[:,8]; d,i=T.query(np.stack([a[:,0]/100+u_*c-v_*n_,-a[:,1]/100+u_*n_+v_*c,a[:,2]/100+max(z0,0)*a[:,9]],1),distance_upper_bound=3.); hit|=d<(1.05 if not tree else .9)
        if hit.any():
            print(g,k['mesh'],int(hit.sum()),'of',len(a),'size',round(float(x1-x0),1),round(float(y1-y0),1))
            if 'do' in sys.argv:
                for q in J[g]:      # wood and leaves of one tree together
                    if q is k or(q['n']==k['n'] and q['mesh']==k['mesh']+'_wood' and np.allclose(np.fromfile(D+q['file']+'.bin','<f4').reshape(-1,10+q['cd'])[:,:2],a[:,:2])): b=np.fromfile(D+q['file']+'.bin','<f4').reshape(-1,10+q['cd'])[~hit]; b.tofile(D+q['file']+'.bin'); q['gone']=1; q['m']=len(b)
if 'do' in sys.argv:
    for L in J.values():
        for q in L:
            if q.pop('gone',0): q['n']=q.pop('m')
    json.dump(J,open(D+'index.json','w'))
