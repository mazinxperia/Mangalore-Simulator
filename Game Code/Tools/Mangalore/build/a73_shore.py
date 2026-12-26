"""River banks, sea shore and the old port: rocks along the water line, containers, crane, drums, ropes, anchors and boats at Bunder, buoys on the river (scanned free models). -> group Shore in inst/index.json
args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import json,os,math; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt as edt
I_=OUT+'inst/'; FR=OUT+'free/'; J=json.load(open(I_+'index.json')); M=json.load(open(FR+'models.json')); M=M if isinstance(M,list) else M.get('models',list(M.values())); D={q['name']:q for q in M if q.get('usable',True) and os.path.exists(FR+'glb/'+q['name']+'.glb')}; rg=np.random.default_rng(73); LV=-15.6
G=np.load(OUT+'ground.npy').astype(np.float32); w=np.unpackbits(np.load(OUT+'water.npz')['mask'],count=N*N).reshape(N,N).astype(bool); DR=np.load(OUT+'droad.npy',mmap_mode='r'); DB=np.load(OUT+'dbuild.npy',mmap_mode='r'); wet=w&(G<LV+.4); dw=(edt(~wet)*ST).astype(np.float32); inn=(edt(wet)*ST).astype(np.float32); XY=lambda r,c:(-E+c*ST,E-r*ST); O={}
def put(k,x,y,z,yaw,s,far): O.setdefault(k,[far,[]])[1].append((x*100,-y*100,z*100,0,0,math.sin(yaw/2),math.cos(yaw/2),s,s,s))
def have(*n): return [k for k in n if k in D]
# rocks: dense nests, then bare stretches
R=have('coast_rocks_land_a','coast_rocks_land_b','coast_rocks_land_c','coast_rocks_a','coast_rocks_b','coast_rocks_c','coast_rock_small','boulder_brown','rock_group_moss','rock_brown','rock_small','stone_small','sand_rocks')
if R:
    r,c=np.nonzero((dw<2.6)&(inn<1.4)&(np.asarray(DR)>1.5)&(np.asarray(DB)>1.5)); say('shore points',len(r)); nest=np.random.default_rng(5).random((N//24+2,N//24+2))[r//24,c//24]<.42; r,c=r[nest],c[nest]; f=rg.choice(len(r),min(5200,len(r)),replace=False); x,y=XY(r[f],c[f]); x=x+rg.uniform(-.6,.6,len(x)); y=y+rg.uniform(-.6,.6,len(y)); T=cKDTree(np.stack([x,y],1)); k_=np.ones(len(x),bool)
    for a,b in T.query_pairs(1.5):
        if k_[a] and k_[b]: k_[b]=False
    for a,b,rr,cc in zip(x[k_],y[k_],r[f][k_],c[f][k_]):
        k=str(rg.choice(R)); z=D[k]['size']; m=max(z[0],z[1]); s=float(np.clip(rg.lognormal(0,.35)*1.5/m,.25,1.6)); put(k,a,b,float(G[rr,cc])-max(.22*z[2],D[k].get('sink',0) or 0)*s-.05,rg.uniform(0,6.28),s,170 if m*s>1. else 90)
# old port at Bunder: the bank between the town and the river
r,c=np.nonzero((dw>1.8)&(dw<16.)&(np.asarray(DR)>1.2)&(np.asarray(DB)>2.5)); x,y=XY(r,c); q=(x>-4400)&(x<-3500)&(y>-1500)&(y<450); r,c,x,y=r[q],c[q],x[q],y[q]; say('port points',len(r)); gy,gx=np.gradient(dw,ST); P=[]
def spot(n,rad,dmin,dmax):
    o=[]; idx=rg.permutation(np.flatnonzero((dw[r,c]>dmin)&(dw[r,c]<dmax)))
    for i in idx:
        if len(o)>=n: break
        rr,cc=r[i],c[i]; k=int(rad/ST)+1; g=G[max(rr-k,0):rr+k+1,max(cc-k,0):cc+k+1]
        if g.max()-g.min()>.10+rad*.16 or any((x[i]-a)**2+(y[i]-b)**2<(rad+e+.6)**2 for a,b,e in P): continue
        P.append((x[i],y[i],rad)); a=math.atan2(gy[rr,cc],gx[rr,cc]); o.append((x[i],y[i],float(g.min()),a))      # a: away from the water
    return o
if len(r):
    for k,n,rad in((have('container_green'),13,3.6),(have('container_red'),12,3.6)):
        for x_,y_,z,a in spot(n if k else 0,rad,4.,15.):
            for t in range(int(rg.integers(1,3))): put(k[0],x_,y_,z+t*D[k[0]]['size'][2]*.995,a+math.pi/2+rg.normal(0,.05),1.,420)
    if have('harbour_crane'): [put('harbour_crane',a,b,z,w_+math.pi/2,1.,700) for a,b,z,w_ in spot(2,4.5,3.,12.)]
    for names,n,rad,dm,far in((('barrel_red','barrel_blue_steel','barrel_blue_plastic'),60,.5,2.,120),(('rope',),34,.6,2.,90),(('anchor',),10,.9,2.,120),(('life_jacket','lifebuoy'),18,.5,2.,80),(('crate_red','crate_yellow','tub_blue'),70,.5,2.,80),(('ibc_tank',),12,.9,3.,130),(('canoe_wood',),30,2.2,1.8,200)):
        K=have(*names)
        for a,b,z,w_ in spot(n if K else 0,rad,dm,14. if names[0]!='canoe_wood' else 6.):
            for t in range(int(rg.integers(1,4)) if 'barrel' in names[0] or 'crate' in names[0] else 1): k=str(rg.choice(K)); put(k,a+rg.normal(0,.35)*(t>0),b+rg.normal(0,.35)*(t>0),z-.02,rg.uniform(0,6.28),1.,far)
B_=have('buoy_red','sea_marker')
if B_:
    r2,c2=np.nonzero((inn>45)&(inn<130)); f=rg.choice(len(r2),26,replace=False)
    for a,b in zip(*XY(r2[f],c2[f])): k=str(rg.choice(B_)); put(k,a,b,LV-.28*D[k]['size'][2],rg.uniform(0,6.28),1.,900)
L=[]; used=json.load(open(FR+'used.json'))
for k,(far,v) in sorted(O.items()): np.array(v,np.float32).tofile(I_+f'sh_{k}.bin'); L.append(dict(file='sh_'+k,mesh='Free/'+k,n=len(v),cd=0,coll=1 if max(D[k]['size'])>.4 else 0,shadow=1,df=1 if D[k]['size'][2]>1.8 else 0,far=far)); used.append(k)
J['Shore']=L; json.dump(J,open(I_+'index.json','w')); json.dump(sorted(set(used)),open(FR+'used.json','w')); say('shore',{q['file'][3:]:q['n'] for q in L},'ALLDONE')
