"""After a40/a47/a48_station_more: old small houses, trees, gates, poles and house parts that stand on the new platforms, footbridges or the new front of Central go away; the corrected mast, pier and bench lists are taken. args: <pylib> [write]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from a9_instances import index; import shutil
W='write' in sys.argv; J=json.load(open(OUT+'inst/index.json')); P=dict(np.load(OUT+'plan.npz')); C=.5; B=[]
for f,pre in(('stations','SM_Station_Platform_'),('stations2','SM_')):
    for n,L in glb_load(OUT+f'glb/{f}.glb').items():
        if not n.startswith(pre) or 'Bridge_13' in n: continue
        for q in L: V=np.stack([q[1][:,0],-q[1][:,2]],1); T=V[q[2]]; B.append(T)
T=np.concatenate(B); T=T[(np.ptp(T[...,0],1)<60)&(np.ptp(T[...,1],1)<60)|True]; occ=set()
for t in T:          # every triangle seen from above, in half metre cells
    a,b=t.min(0),t.max(0); nx,ny=int((b[0]-a[0])/C)+2,int((b[1]-a[1])/C)+2; gx,gy=np.meshgrid(np.arange(nx)*C+np.floor(a[0]/C)*C+C/2,np.arange(ny)*C+np.floor(a[1]/C)*C+C/2); d=lambda p,q:(q[0]-p[0])*(gy-p[1])-(q[1]-p[1])*(gx-p[0]); s=[d(t[i],t[(i+1)%3]) for i in range(3)]; m=((s[0]>=0)&(s[1]>=0)&(s[2]>=0))|((s[0]<=0)&(s[1]<=0)&(s[2]<=0)); occ.update(zip(np.floor(gx[m]/C).astype(int).tolist(),np.floor(gy[m]/C).astype(int).tolist()))
key=np.array(sorted(occ)); H=np.unique(key[:,0]*100003+key[:,1]); on=lambda x,y:np.isin(np.floor(np.asarray(x)/C).astype(np.int64)*100003+np.floor(np.asarray(y)/C).astype(np.int64),H); print('platform cells',len(H))
near=np.flatnonzero((P['arch']>=0)&((np.hypot(P['x']+2725,P['y']+170)<420)|(np.hypot(P['x']-1265,P['y']-293)<420)|(np.hypot(P['x']-2792,P['y']-1273)<160))); g=np.linspace(-.5,.5,9); gx,gy=np.meshgrid(g,g); drop=[]
for k in near:
    y=np.radians(P['yaw'][k]); a,b=P['a'][k],P['b'][k]; u,v=gx.ravel()*a,gy.ravel()*b; f=on(P['x'][k]+u*np.cos(y)-v*np.sin(y),P['y'][k]+u*np.sin(y)+v*np.cos(y)).mean()
    if f>.02: drop.append((int(k),round(float(f),2)))
print('houses to drop',len(drop),drop); D=np.array([k for k,_ in drop if k!=6643]); R_=np.hypot(P['a'][D],P['b'][D])/2+1.2; ch={}
for grp in('Details','YardTrees','Trees','Gates','Poles','Extras','Green','Life','Vehicles','Litter','Median','Potholes'):
    for q in J[grp]:
        p=OUT+f"inst/{q['file']}.bin"; w=10+q['cd']; A=np.fromfile(p,'<f4').reshape(-1,w); x,y=A[:,0]/100,-A[:,1]/100; m=on(x,y)
        if grp in('Details','Gates'):
            for k,r in zip(D,R_): m|=(np.abs(x-P['x'][k])<r)&(np.abs(y-P['y'][k])<r)&(np.hypot(x-P['x'][k],y-P['y'][k])<r)
        if m.any():
            ch[grp]=ch.get(grp,0)+int(m.sum())
            if W: A[~m].tofile(p); q['n']=int((~m).sum())
print('taken away',ch)
if W:
    if not os.path.exists(OUT+'plan_before_station.npz'): shutil.copy(OUT+'plan.npz',OUT+'plan_before_station.npz')
    P['arch'][D]=-1; np.savez(OUT+'plan.npz',**P); rep={'mast':'mast2','pier_rail':'pier2',**{f'st_station_{k}':f'st_station_{k}2' for k in('bench','dustbin','lamp','trolley')}}
    for grp in('Rails','Piers','Stations'):
        for q in J[grp]:
            if q['file'] in rep: q['file']=rep[q['file']]; q['n']=os.path.getsize(OUT+f"inst/{q['file']}.bin")//(4*(10+q['cd'])); print(q['file'],q['n'])
    json.dump(J,open(OUT+'inst/index.json','w'),indent=0); json.dump([[float(P['x'][k]),float(P['y'][k]),float(P['z'][k])] for k in D],open(OUT+'drop_houses.json','w')); print('written')
