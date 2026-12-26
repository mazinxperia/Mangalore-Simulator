"""Meadow pieces for the automatic grass: many tufts, weeds and clover of the prepared free models (free/glb) put together by chance to round pieces with a thin rim, so few copies cover much ground. Blade colours for the wind stay as they are. -> glb/grass_patches.glb
args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import json,struct,math
FR=OUT+'free/glb/'; CT={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}; MEM={}
def load(n):
    if n in MEM: return MEM[n]
    b=open(FR+n+'.glb','rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); o=28+k; R=[]
    def acc(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; q=np.frombuffer(b,CT[a['componentType']],a['count']*NC[a['type']],o+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,NC[a['type']]).astype(np.float64); return q/({5121:255.,5123:65535.}[a['componentType']]) if a.get('normalized') else q
    for m in j['meshes']:
        for p in m['primitives']:
            t=p['attributes']; P,N=acc(t['POSITION']),acc(t['NORMAL']); z=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1); c=acc(t['COLOR_0']) if 'COLOR_0' in t else np.ones((len(P),4)); c=c if c.shape[1]==4 else np.concatenate([c,np.ones((len(c),1))],1); R.append((j['materials'][p['material']]['name'],z(P),z(N),acc(t['TEXCOORD_0']),c,acc(p['indices']).astype(np.int64).reshape(-1,3)))
    MEM[n]=R; return R
def patch(seed,rad,mix):
    """mix: (names, how many, size from, to, how far out 0..1, tilt)"""
    rg=np.random.default_rng(seed); B={}; pts=[]
    for names,k,a,b_,out_,tilt in mix:
        for _ in range(k):
            for t in range(30):      # keep a little distance, denser in the middle
                r=rad*out_*math.sqrt(rg.random())*(.72+.28*rg.random()); w=rg.uniform(0,6.283); x,y=r*math.cos(w),r*math.sin(w)
                if all((x-p)**2+(y-q)**2>(.045*rad/.9)**2 for p,q in pts): break
            pts.append((x,y)); s=rg.uniform(a,b_)*(1.-.30*(r/rad)**2); f=rg.uniform(0,6.283); tl=rg.normal(0,tilt); ca,sa=math.cos(f),math.sin(f); R=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1.]])@np.array([[1,0,0],[0,math.cos(tl),-math.sin(tl)],[0,math.sin(tl),math.cos(tl)]]); h=rg.random()
            for m,P,N,U,C,F in load(str(rg.choice(names))): c=C.copy(); c[:,0]=np.mod(c[:,0]+h,1.); B.setdefault(m,[]).append((P@R.T*s+[x,y,-.012],N@R.T,U,c,F))
    pr=[]
    for m,L in B.items():
        o=np.cumsum([0]+[len(l[0]) for l in L]); N=np.concatenate([l[1] for l in L]); N=N*.45+np.array([0,0,1.])*.75; N/=np.linalg.norm(N,axis=1)[:,None]      # blades take most of their light like the ground, no dark noise
        pr.append(dict(mat=m,P=np.concatenate([l[0] for l in L]),N=N,UV=[np.concatenate([l[2] for l in L])],C=np.concatenate([l[3] for l in L]),F=np.concatenate([l[4]+q for l,q in zip(L,o)])))
    return pr
E3=lambda n,k:[f'{n}_{c}' for c in 'abcdef'[:k]]; U=E3('grass_uncut',3); L_=E3('grass_large',3); T=['grass_thin']; W=E3('weed_tall',4); WS=E3('weed_small',2); WB=E3('weed_broad',5); R_=E3('weed_round',3); CL=E3('clover',3); FE=E3('fern',4); MI=E3('grass_mid',3); LO=E3('grass_low',2); SE=E3('grass_seed',3); BL_=E3('grass_blades',5); TU=E3('grass_tuft',6); FL=E3('grass_flat',2); TA=E3('grass_tall',2); PE=E3('periwinkle_pink',6)
G=GLB(); K={}
def put(n,p): G.add('SM_G_'+n,p); K[n]=sum(len(q['F']) for q in p)
for i in range(3): put(f'Meadow_{i}',patch(10+i,.95,[(MI,9,.8,1.35,1.,.10),(U,12,.9,1.5,1.,.10),(BL_,7,.8,1.3,1.,.10),(['grass_clump_green'],2,.7,1.1,.9,.06),(SE,3,.7,1.15,.9,.08),(TU,2,.6,1.,.9,.08),(WB,3,.7,1.2,.9,.08),(WS,2,.6,1.1,.9,.08),(CL,1,.8,1.1,.8,0),(R_,1,.9,1.4,.9,.05)]))
for i in range(3): put(f'Rough_{i}',patch(30+i,.95,[(TA,2,.45,.80,.6,.08),(['grass_clump_wide'],2,.8,1.3,.8,.08),(SE,5,.9,1.5,1.,.10),(LO,3,.9,1.4,.9,.08),(MI,6,1.,1.6,1.,.12),(WS,4,.8,1.5,.9,.10),(W,3,.8,1.4,.9,.10),(WB,4,.9,1.6,1.,.10),(FE,1 if i else 0,.8,1.2,.6,.05),(PE,1 if i==1 else 0,.7,1.,.6,.05),(BL_,5,1.,1.7,1.,.12)]))
for i in range(2): put(f'Short_{i}',patch(50+i,.95,[(U,17,.55,.95,1.,.08),(FL,6,.7,1.1,1.,.06),(CL,3,.7,1.1,.9,0),(R_,3,.7,1.1,.9,.05),(MI,2,.5,.8,.9,.08),(WB,1,.5,.8,.8,.05)]))
for i in range(2): put(f'Dry_{i}',patch(70+i,.95,[(['grass_dry_tall'],3,.8,1.3,.8,.06),(BL_,15,.8,1.5,1.,.12),(['grass_clump_green'],2,.6,1.,.9,.06),(T,3,1.,1.7,1.,.12),(WB,1,.6,1.,.6,.05)]))
for i,(a,b,c) in enumerate(((U,2,R_),(MI,1,BL_),(BL_,2,WB),(WS,1,U),(WB,2,R_),(['grass_clump_green'],1,U))): put(f'Edge_{i}',patch(90+i,.15,[(a,b,.6,1.05,1.,.12),(c,1,.6,1.,.8,.10)]))
b=G.save(OUT+'glb/grass_patches.glb'); say('pieces',K,'MB %.0f'%(b/1e6),'ALLDONE')
