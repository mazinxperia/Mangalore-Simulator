"""Bus shelters stay free: carts, sellers, sacks and tyres that stand inside or right at a shelter go away together with their people (street life came later than the shelters). Then run a113_people_more.py (people under a shelter are dry).
rewrites the .bin lists of StreetLife (index) and inst/people_streetlife.json; the first lists are kept once as *.bin.nostop. args: <pylib>"""
import sys,os,shutil; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *
D=OUT+'inst/'; J=json.load(open(D+'index.json')); PS=json.load(open(D+'people_streetlife.json')); first=lambda f:D+f['file']+('.bin.nostop' if os.path.exists(D+f['file']+'.bin.nostop') else '.bin'); rows=lambda f:np.fromfile(first(f),'<f4').reshape(-1,10+f.get('cd',0))
b=np.concatenate([np.fromfile(D+f['file']+'.bin','<f4').reshape(-1,10+f.get('cd',0))[:,:10] for f in J['Life'] if 'Bus_Stop' in f['mesh']]); yaw=2*np.arctan2(b[:,5],b[:,6])
def inside(P,hx,hy):      # points (cm) in the box of any shelter
    r=np.zeros(len(P),bool)
    for q,a in zip(b,yaw): d=(P[:,:2]-q[:2])/100; c,s=math.cos(-a),math.sin(-a); r|=(np.abs(d[:,0]*c-d[:,1]*s)<hx)&(np.abs(d[:,0]*s+d[:,1]*c)<hy)&(np.abs(P[:,2]-q[2])<250)
    return r
A={i:rows(f) for i,f in enumerate(J['StreetLife'])}; bad=np.concatenate([a[inside(a,4.4,2.3)][:,:3] for a in A.values()]+[np.zeros((0,3))])
from scipy.spatial import cKDTree; T=cKDTree(bad[:,:2]) if len(bad) else None; near=lambda a:(T.query(a[:,:2])[0]<230) if T is not None and len(a) else np.zeros(len(a),bool); n=[0,0]
def keep(f,a,k):
    p=D+f['file']+'.bin'
    if not os.path.exists(p+'.nostop'): shutil.copy(p,p+'.nostop')
    a[~k].astype('<f4').tofile(p); f['n']=int((~k).sum()); return int(k.sum())
for i,f in enumerate(J['StreetLife']): n[0]+=keep(f,A[i],near(A[i]))
for f in PS: a=rows(f); n[1]+=keep(f,a,near(a))
json.dump(J,open(D+'index.json','w'),indent=0); json.dump(PS,open(D+'people_streetlife.json','w')); print('shelters',len(b),'things in them',len(bad),'taken away: things',n[0],'people',n[1])
