"""Exchanges old plants, trees and vehicles on the map with the prepared free models: same place, same turning, same height, a natural mix of kinds. Reads the kept first list (inst/index_first.json), writes inst/index.json and new .bin files; measures the trunks for the collision (free/trunks.json).
args: <pylib> [trees] [plants] [vehicles] [details]   (none = all that is ready)"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import json,struct,shutil,os
I_=OUT+'inst/'; FR=OUT+'free/'; W=[a for a in sys.argv[2:]] or ['trees','plants','vehicles','details']
if not os.path.exists(I_+'index_first.json'): shutil.copy(I_+'index.json',I_+'index_first.json')
first=json.load(open(I_+'index_first.json')); J=json.load(open(I_+'index.json')); M=json.load(open(FR+'models.json')); M=M if isinstance(M,list) else M.get('models',list(M.values())); D={q['name']:q for q in M if q.get('usable',True) and os.path.exists(FR+'glb/'+q['name']+'.glb')}
old=json.loads(open(OUT+'old_sizes.json').read()); hold=lambda n:old[n][5]
def glb(n):
    b=open(FR+'glb/'+n+'.glb','rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); o=28+k; R=[]
    for m in j['meshes']:
        for p in m['primitives']: a=j['accessors'][p['attributes']['POSITION']]; v=j['bufferViews'][a['bufferView']]; q=np.frombuffer(b,'<f4',a['count']*3,o+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3); R.append((j['materials'][p['material']]['name'],np.stack([q[:,0],-q[:,2],q[:,1]],1)))
    return R
B7=['bush_leafy_'+c for c in 'abcdefg']; BR=['bush_broadleaf_'+c for c in 'abc']+['bush_roundleaf_'+c for c in 'abc']; sp=lambda L,w:[(n,w/len(L)) for n in L]
#        old mesh -> [(new, share)]; '' = the old one stays for this share
TREES=dict(SM_T_mango_0=[('mango_tree_c',.50),('mango_tree_a',.24),('mango_tree_fruits',.08),('tree_round',.18)],SM_T_mango_1=[('mango_tree_a',.44),('mango_tree_b',.44),('mango_tree_c',.12)],SM_T_jack_0=[('tree_round',.6),('mango_tree_b',.4)],SM_T_jack_1=[('tree_round',.42),('mango_tree_a',.33),('tree_tall_a',.25)],SM_T_neem_0=[('neem_tree',.62),('gulmohar_tree',.38)],SM_T_neem_1=[('neem_tree',.60),('cashew_tree_a',.14),('cashew_tree_b',.10),('fruit_tree_small',.16)],SM_T_teak_0=[('tree_tall_a',1.)],SM_T_teak_1=[('tree_tall_a',.7),('mango_tree_b',.3)],SM_T_rain_0=[('rain_tree_a',.42),('gulmohar_tree',.58)],SM_T_coco_0=[('',.68),('coconut_palm_bent',.32)],SM_T_coco_1=[('',.75),('coconut_palm_bent',.25)],SM_T_areca_0=[('palm_tall',.55),('coconut_palm_bent',.45)],SM_T_areca_1=[('palm_tall',.6),('coconut_palm_bent',.4)],SM_Part_banana=[('banana_plant_a',.5),('banana_plant_b',.5)],SM_Part_banana2=[('banana_plant_a',.45),('banana_plant_b',.55)])
BU=sp(B7,.55)+sp(BR,.38)+[('bush_feather',.07)]; PLANTS={k:BU for k in('SM_Part_bush1','SM_Part_bush2','SM_Part_bush3','SM_Real_Hedge_Bush','SM_Real_Hedge_Bush_Light')}; PLANTS['SM_Yellow_Canna']=[('',.45),('cordyline_palm',.15)]+sp(['calathea_a','calathea_b','calathea_c'],.20)+sp(['anthurium_a','anthurium_b','anthurium_c'],.20)
MEDIAN={k:[('oleander',.42)]+sp(B7[:4],.30)+sp(BR[3:],.28) for k in('SM_Real_Hedge_Bush','SM_Real_Hedge_Bush_Light')}
VEH=dict(SM_Car_vespa=sp(['scooter_blue','scooter_green','scooter_lightblue','scooter_pale'],1.),SM_Part_bike_gd=sp(['scooter_green','scooter_pale','scooter_blue'],.55)+[('',.45)],SM_Part_bicycle=sp(['bicycle_cruiser','bicycle_red','bicycle_blue'],1.))
size={n:max(D[n]['size'][2],.05) for n in D}; miss=set(); used={}; rep={}
def swap(g,T,same=False,keep_far=None):
    """same=True: real size (things and vehicles), else the height of the old one"""
    out=[]
    for q in first[g]:
        n=q['mesh'].split('/')[-1]; L=[(a,b) for a,b in T.get(n,[]) if a=='' or a in D]; [miss.add(a) for a,b in T.get(n,[]) if a and a not in D]
        if not L or all(a=='' for a,b in L): out.append(q); continue
        A=np.fromfile(I_+q['file']+'.bin',np.float32).reshape(q['n'],10+q['cd']); r=np.random.default_rng(zlib_(q['file'])).random(len(A)); p=np.cumsum([b for a,b in L]); p/=p[-1]; k=np.searchsorted(p,r).clip(0,len(L)-1)
        for i,(a,b) in enumerate(L):
            X=A[k==i].copy()
            if not len(X): continue
            if a=='': f=q['file']+'_rest'; X.tofile(I_+f+'.bin'); out.append(dict(q,file=f,n=len(X))); continue
            X=X[:,:10]
            if not same: X[:,7:10]*=hold(n)/size[a]*np.random.default_rng(i).uniform(.90,1.12,len(X))[:,None].astype(np.float32); X[:,2]+=4.
            else: X[:,7:10]=1.
            f=q['file']+'_'+a; X.astype(np.float32).tofile(I_+f+'.bin'); e={c:v for c,v in q.items() if c in('coll','shadow','df','far','wind','still')}; e.update(file=f,mesh='Free/'+a,n=int(len(X)),cd=0); out.append(e); used[a]=used.get(a,0)+len(X)
    J[g]=out; rep[g]=[len(out),sum(e['n'] for e in out)]
import zlib; zlib_=lambda s:zlib.crc32(s.encode())
if 'trees' in W: swap('Trees',{**TREES,**PLANTS}); swap('YardTrees',TREES)
if 'plants' in W: swap('Green',PLANTS); swap('Median',MEDIAN); swap('Extras',{'SM_Part_bush3':BU})
if 'vehicles' in W: swap('Vehicles',VEH,same=True)
DET=dict(SM_D_Chair=[('chair_plastic_white',.62),('chair_plastic_round',.18),('stool_metal_a',.20)],SM_D_PotCroton=sp(['leafy_pot','dracaena_pot','ficus_pot','geranium_pot','arrowhead_pot','heart_leaf_pot'],1.),SM_D_PotTulsi=[('tulsi_box',.4),('geranium_pot',.25),('ficus_pot',.2),('strelitzia_pot_b',.15)],SM_D_PotAloe=[('aloe_pot',.55),('succulent_bowl',.25),('haworthia_pot',.20)],SM_D_Bucket=[('',.62),('tub_blue',.24),('wooden_bucket',.14)],SM_D_Dustbin=[('trash_can_metal_a',.3),('trash_can_metal_b',.35),('',.35)],SM_D_Sacks=[('sacks_grain_50kg',1.)],SM_D_Fridge=[('fridge_drinks',1.)],SM_D_Stool=[('stool_wood_a',.35),('stool_metal_a',.35),('',.3)],SM_D_Bicycle=[('bicycle_cruiser',.6),('bicycle_red',.4)],SM_D_TileStack=[('bricks_stack',.5),('',.5)])
if 'details' in W: swap('Details',DET,same=True)
json.dump(J,open(I_+'index.json','w')); T={}
for n in used:
    q=D[n]
    if q['size'][2]<4.: continue
    V=np.concatenate([p for m,p in glb(n) if not m.endswith(('_leaf','_leaves','_petal'))] or [p for m,p in glb(n)]); s=V[(V[:,2]>.5)&(V[:,2]<1.3)]; s=s if len(s)>8 else V[(V[:,2]>.2)&(V[:,2]<2.)]; c=np.median(s[:,:2],0); r=float(np.percentile(np.hypot(*(s[:,:2]-c).T),70)); T[n]=[round(float(c[0]),3),round(float(c[1]),3),round(min(max(r,.06),.75),3)]
json.dump(T,open(FR+'trunks.json','w')); json.dump(sorted(used),open(FR+'used.json','w')); say('groups',rep); say('used',len(used),' '.join(sorted(used))); say('not ready',sorted(miss)); say('trunks',T,'ALLDONE')
