"""Real small things (prepared free models) round the doors, taps and shop fronts of the whole city: crates and cartons at shops, tubs, drums, brooms and potted plants at houses. Places come from the old small things (inst/index_first.json, Details), so everything stands at a wall on the right floor; nothing in front of doors, nothing inside each other. -> group Clutter in inst/index.json
args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import json,os,math; from scipy.spatial import cKDTree
I_=OUT+'inst/'; FR=OUT+'free/'; first=json.load(open(I_+'index_first.json')); J=json.load(open(I_+'index.json')); M=json.load(open(FR+'models.json')); M=M if isinstance(M,list) else M.get('models',list(M.values())); D={q['name']:q for q in M if q.get('usable',True) and os.path.exists(FR+'glb/'+q['name']+'.glb')}; rg=np.random.default_rng(70)
def get(n): q=next(q for q in first['Details'] if q['mesh'].endswith('/SM_D_'+n)); return np.fromfile(I_+q['file']+'.bin',np.float32).reshape(q['n'],10+q['cd'])[:,:10].astype(float)
yaw=lambda A:np.arctan2(2*(A[:,6]*A[:,5]+A[:,3]*A[:,4]),1-2*(A[:,4]**2+A[:,5]**2))      # quaternion x y z w
SHOP=dict(carton_a=15,carton_b=9,carton_open=6,crate_red=9,crate_yellow=9,crate_maroon=7,storage_box_plastic=4,jerrycan_plastic=6,jerrycan_red=4,barrel_blue_plastic=6,broom_plastic=4,broom_wood=5,hand_truck=3,tub_blue=5,oil_tin=5,sacks_grain_50kg=6,sack_big=4,stool_wood_a=3,stool_metal_a=3,basket_bamboo_square=3,basket_woven_blue=2,generator=1.2)
HOME=dict(tub_blue=8,jerrycan_plastic=6,barrel_blue_plastic=8,watering_can=6,broom_wood=7,broom_plastic=3,wooden_bucket=4,spade=4,pickaxe=1.5,rubber_boots_a=2,rubber_boots_b=2,pot_broken=2.5,wooden_tub=2,matka_pile=2,aloe_pot=6,leafy_pot=6,heart_leaf_pot=5,ficus_pot=5,dracaena_pot=5,geranium_pot=5,arrowhead_pot=5,grass_pot=4,pot_terracotta_old=4,pot_clay=4,tulsi_box=5,planter_wood_a=3,planter_stone_long=2,monstera_pot=2,haworthia_pot=2,brick_old=2,toolbox_green=1,tyre_pump=.8)
STACK={'crate_red','crate_yellow','crate_maroon','carton_a','carton_b'}; LEAN={'broom_wood':11.,'broom_plastic':10.,'spade':13.,'pickaxe':12.,'hand_truck':0.}
doors=cKDTree(get('Slippers')[:,:2]/100); old=[]
for q in J['Details']: old.append(np.fromfile(I_+q['file']+'.bin',np.float32).reshape(q['n'],10+q['cd'])[:,:2]/100)
old=np.concatenate(old); OT=cKDTree(old); P=[]
def add(anchors,n0,n1,share,LIST,far):
    names=[k for k in LIST if k in D]; w=np.array([LIST[k] for k in names],float); w/=w.sum(); print(len(names),'kinds, missing',[k for k in LIST if k not in D])
    for a in anchors:
        A=get(a); A=A[rg.random(len(A))<share]; Y=yaw(A)
        for r,y in zip(A,Y):
            u=np.array([math.cos(y),math.sin(y)]); out=np.array([math.sin(y),-math.cos(y)]); x=rg.uniform(.45,.75); s=rg.choice([-1,1])
            for _ in range(rg.integers(n0,n1+1)):
                k=names[rg.choice(len(names),p=w)]; z=D[k]['size']; x+=z[0]/2+.05; p=r[:2]/100+u*s*x+out*(rg.uniform(-.05,.10)); x+=z[0]/2+rg.uniform(.02,.30); P.append((p[0],p[1],r[2]/100-(1.52 if a=='Snacks' else 0.),y+(rg.normal(0,.10) if k not in STACK else rg.normal(0,.18)),k,max(z[0],z[1])/2,far))
                if x>2.1: break
add(('Snacks','Crates','Board','Fridge'),2,5,.95,SHOP,75); add(('Bucket','Tap'),1,4,.55,HOME,70); add(('Slippers',),1,2,.16,{k:v for k,v in HOME.items() if 'pot' in k or 'planter' in k or 'tulsi' in k},70)
XY=np.array([p[:2] for p in P]); r_=np.array([p[5] for p in P]); ok=(doors.query(XY)[0]>.62)&(OT.query(XY)[0]>r_+.12)
T=cKDTree(XY); order=rg.permutation(len(P)); keep=ok.copy()
for a,b in T.query_pairs(1.1):
    if keep[a] and keep[b] and math.dist(XY[a],XY[b])<(r_[a]+r_[b])*.92: keep[max(a,b)]=False
say('places',len(P),'kept',int(keep.sum())); B={}
for i in np.flatnonzero(keep):
    x,y,z,w,k,r,far=P[i]; n=int(rg.choice([1,2,3],p=[.45,.35,.20])) if k in STACK else 1; h=0.
    for t in range(n):
        ww=w+(rg.normal(0,.10) if t else 0); tl=math.radians(LEAN.get(k,0.)); qz=(0,0,math.sin(ww/2),math.cos(ww/2)); qx=(math.sin(-tl/2)*-1,0,0,math.cos(tl/2)); ax,ay,az,aw=qz; bx,by,bz,bw=qx; q=(aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz); B.setdefault(k,[]).append((x*100,y*100,z*100+h*100,*q,1.,1.,1.)); h+=D[k]['size'][2]*.985
L=[]; used=json.load(open(FR+'used.json'))
for k,v in sorted(B.items()): np.array(v,np.float32).tofile(I_+f'cl_{k}.bin'); L.append(dict(file='cl_'+k,mesh='Free/'+k,n=len(v),cd=0,coll=1 if D[k]['size'][2]>.35 and not D[k].get('foliage') else 0,shadow=1,df=0,far=70)); used.append(k)
J['Clutter']=L; json.dump(J,open(I_+'index.json','w')); json.dump(sorted(set(used)),open(FR+'used.json','w')); say('things',sum(q['n'] for q in L),{q['file'][3:]:q['n'] for q in L},'ALLDONE')
