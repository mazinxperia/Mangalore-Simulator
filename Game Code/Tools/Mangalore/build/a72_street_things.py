"""The street itself: rubbish, building sites with sand, bricks and cement, road works with cones and barriers, electric boxes, benches, tyres, covered cars, manhole covers (scanned free models), beside the roads where the ground is free. Manholes replace the old ones at their places. -> group Street in inst/index.json, Life changed
args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import json,os,math; from scipy.spatial import cKDTree; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
I_=OUT+'inst/'; FR=OUT+'free/'; J=json.load(open(I_+'index.json')); first=json.load(open(I_+'index_first.json')); M=json.load(open(FR+'models.json')); M=M if isinstance(M,list) else M.get('models',list(M.values())); D={q['name']:q for q in M if q.get('usable',True) and os.path.exists(FR+'glb/'+q['name']+'.glb')}; rg=np.random.default_rng(72)
G=np.load(OUT+'ground.npy',mmap_mode='r'); DB=np.load(OUT+'dbuild.npy',mmap_mode='r'); CO=np.load(OUT+'compound.npy',mmap_mode='r'); F=np.asarray(Image.open(OUT+'tex/T_MG_GrassField.png')); z=np.load(OUT+'road_samples.npz',allow_pickle=True); CL=[str(c) for c in z['CL']]; cls=np.array(CL)[z['c']]; big=np.isin(cls,['trunk','primary','secondary','tertiary']); near=np.hypot(z['x'],z['y'])<4950
rd=lambda q:np.fromfile(I_+q['file']+'.bin',np.float32).reshape(q['n'],10+q['cd'])
occ=[rd(q)[:,:2]*[.01,-.01] for g in('Trees','YardTrees','Poles','Vehicles','Clutter','Yards','Life','Gates') for q in J.get(g,[]) if q['n']]; OT=cKDTree(np.concatenate(occ)); taken=[np.zeros((0,3))]; OUTL={}
cell=lambda x,y:(((E-y)/ST).round().astype(int).clip(0,N-1),((x+E)/ST).round().astype(int).clip(0,N-1)); fld=lambda x,y:F[((5080-y)*.80630).astype(int).clip(0,8191),((x+5080)*.80630).astype(int).clip(0,8191)]/255.*6-2
def spots(n,d0,d1,rad,which,gap,house=(0.,99.),freeof=.35,slope=.25):
    """places beside a road: d0..d1 metres behind the edge of road or footpath, on free ground"""
    I=np.flatnonzero(which&near&~z['br']); i=rg.choice(I,min(n*50,len(I))); sd=rg.choice([-1,1],len(i)); fw=np.where(sd>0,z['fL'][i],z['fR'][i]); d=rg.uniform(d0,d1,len(i))+z['hw'][i]+np.where(fw>.3,fw+.1,.15)+rad; x=z['x'][i]+z['nx'][i]*d*sd; y=z['y'][i]+z['ny'][i]*d*sd; r,c=cell(x,y); b=np.asarray(DB)[r,c]; ok=(fld(x,y)>min(rad*.8,3.6))&(b>house[0]+rad*.6)&(b<house[1])&~np.asarray(CO)[r,c]&(OT.query(np.stack([x,y],1))[0]>freeof+rad); T=np.concatenate(taken)
    if len(T): dd,ii=cKDTree(T[:,:2]).query(np.stack([x,y],1)); ok&=dd>T[ii,2]+rad+.3
    x,y,i,sd=x[ok],y[ok],i[ok],sd[ok]; h=np.stack([np.asarray(G)[cell(x+a*rad*.8,y+b_*rad*.8)] for a,b_ in((0,0),(1,0),(-1,0),(0,1),(0,-1))]); ok=h.max(0)-h.min(0)<.06+rad*slope; x,y,i,sd,h=x[ok],y[ok],i[ok],sd[ok],h[:,ok]; k=np.ones(len(x),bool); P=np.stack([x,y],1)
    if len(P):
        for a,b_ in cKDTree(P).query_pairs(gap):
            if k[a] and k[b_]: k[b_]=False
    f=np.flatnonzero(k)[:n]; taken.append(np.stack([x[f],y[f],np.full(len(f),rad)],1)); return x[f],y[f],h[:,f],np.arctan2(z['ny'][i[f]]*sd[f],-z['nx'][i[f]]*sd[f])-math.pi/2      # local front (+y in Unreal) looks at the road
def put(k,x,y,h,w,s=1.,far=90):
    if k in D: OUTL.setdefault(k,[far,[]])[1].append((x*100,-y*100,h*100,0,0,math.sin(w/2),math.cos(w/2),s,s,s))
def group(n,rad,kinds,d0,d1,which,gap,far=90,**kw):
    """kinds: list of (name, chance, side offset, outward offset, turn noise, stacked how many)"""
    x,y,h,w=spots(n,d0,d1,rad,which,gap,**kw)
    for a,b,hh,ww in zip(x,y,h.T,w):
        for k,ch,sx,sy,tn,st in kinds:
            if k not in D or rg.random()>ch: continue
            ox,oy=sx+rg.normal(0,.10),sy+rg.normal(0,.08); X=a+math.cos(ww)*ox-math.sin(ww)*oy; Y=b-(math.sin(ww)*ox+math.cos(ww)*oy); r,c=cell(np.array([X]),np.array([Y])); g0=float(np.asarray(G)[r,c][0]); z0=0.
            for t in range(rg.integers(1,st+1)): put(k,X,Y,g0+z0-.015,ww+rg.normal(0,tn),rg.uniform(.94,1.06),far); z0+=D[k]['size'][2]*.93
al=np.ones(len(z['x']),bool); lane=~big
group(2900,.55,[('trash_bag_a',.8,-.25,0,3.,1),('trash_bag_b',.75,.28,.05,3.,1),('carton_a',.3,.0,.45,1.,1),('bucket_debris',.12,.55,.1,3.,1)],.0,.9,al,9.,70)
group(640,1.9,[('junk_pile',1.,0,0,.5,1),('tyre_old',.4,1.5,.3,3.,2),('oil_tin',.4,-1.3,.4,3.,1)],.2,4.,al,28.,120)
group(150,2.7,[('street_corner_junk',1.,0,0,.2,1)],.2,3.,al,60.,130)
# building sites: sand, bricks, cement, planks, a ladder, a drum
group(330,2.2,[('sand_pile',1.,-.8,-.4,3.,1)],.2,3.,al,45.,150,house=(1.5,13.))
group(950,1.0,[('bricks_stack',1.,0,0,.3,1),('cement_bag',.55,.85,.1,.25,4),('brick_old',.7,-.6,.35,3.,1),('brick_piece',.7,-.75,-.2,3.,1),('barrel_blue_steel',.25,1.35,-.2,3.,1)],.1,2.6,al,22.,90,house=(.8,14.))
group(640,.6,[('wood_planks_a',1.,0,0,.3,1),('brick_old',.6,.4,.3,3.,1)],.1,2.,al,20.,80,house=(.6,9.))
# road works and closed edges
group(130,1.5,[('road_barrier_a',.8,-.9,0,.08,1),('road_barrier_b',.8,.9,0,.08,1),('cone_a',.7,-1.9,.35,3.,1),('cone_b',.6,1.9,.35,3.,1),('traffic_drum',.4,0,.8,3.,1)],.0,.5,big,120.,150)
group(260,.5,[('cone_a',.6,-.3,0,3.,1),('cone_post',.5,.3,0,3.,1),('barrier_hoop',.35,0,.5,.1,1)],.0,.4,al,70.,90)
# electric boxes on the verge
group(210,.7,[('electric_box_grey',1.,0,0,.05,1)],.0,.6,big,90.,130); group(230,.6,[('utility_box_blue',1.,0,0,.05,1)],.0,.6,al,90.,120); group(200,.7,[('utility_box_green',1.,0,0,.05,1)],.0,.6,al,90.,120); group(160,1.1,[('electric_box_thin_a',1.,0,0,.04,1)],.0,.6,big,120.,130); group(120,1.4,[('electric_box_green_scan',1.,0,0,.05,1)],.0,.8,al,140.,130)
# benches, covered cars, tyres at workshops
group(210,1.,[('bench_concrete_wood_a',1.,0,0,.06,1)],.1,.8,big,90.,110); group(170,1.1,[('bench_iron_wood_a',1.,0,0,.06,1)],.1,1.2,al,90.,110); group(230,2.4,[('car_covered',1.,0,0,.08,1)],.1,2.2,lane,60.,160)
group(520,.7,[('tyre_old',1.,-.2,0,.2,4),('wheel_rim_a',.6,.45,.05,.5,2),('tyre_truck',.3,.2,-.5,.3,2),('jerrycan_green',.3,-.8,.1,3.,1),('oil_can_spout',.3,-.5,.35,3.,1)],.1,1.4,al,40.,80,house=(.8,10.))
group(2000,.25,[('brick_old',.6,0,0,3.,1),('brick_piece',.8,.2,.1,3.,1),('can_rusted',.4,-.2,.15,3.,1)],.0,1.6,al,8.,45)
L=[]; used=json.load(open(FR+'used.json'))
for k,(far,v) in sorted(OUTL.items()): np.array(v,np.float32).tofile(I_+f'st2_{k}.bin'); L.append(dict(file='st2_'+k,mesh='Free/'+k,n=len(v),cd=0,coll=1 if D[k]['size'][2]>.30 else 0,shadow=1,df=1 if max(D[k]['size'][:2])>1.6 and D[k]['size'][2]>.7 else 0,far=far)); used.append(k)
J['Street']=L
if 'manhole_b' in D:      # covers lie at the old places, a little above the old plate
    o=[]
    for q in first['Life']:
        n=q['mesh'].split('/')[-1]
        if not n.startswith('SM_Manhole'): o.append(q); continue
        A=rd(q)[:,:10].copy(); A[:,7:10]=1.; k='manhole_b' if n.endswith(('0','2')) or 'manhole_old_patch' not in D else 'manhole_old_patch'; A[:,2]-=D[k]['size'][2]*100-1.2; A.tofile(I_+q['file']+'_new.bin'); o.append(dict(file=q['file']+'_new',mesh='Free/'+k,n=q['n'],cd=0,coll=0,shadow=0,df=0,far=90)); used.append(k)
    J['Life']=o
json.dump(J,open(I_+'index.json','w')); json.dump(sorted(set(used)),open(FR+'used.json','w')); say('street things',sum(q['n'] for q in L),{q['file'][4:]:q['n'] for q in L},'ALLDONE')
