"""Petrol pumps at their real places with their real companies. Clears the plot, makes it flat, builds one station per brand and size.
 -> glb/pumps.glb, inst Pumps, pumps.json; changes ground.npy, plan.npz, bld_final.npy (first versions are kept as *_0)"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import MB,frame,wall,window,door; from a9_instances import save,index,quat; from roadfield import Roads; import shutil,os
for f in('ground.npy','plan.npz','bld_final.npy'):
    if not os.path.exists(OUT+f.replace('.','_0.')) or 'fresh' in sys.argv: shutil.copy(OUT+f,OUT+f.replace('.','_0.'))
Z=np.load(OUT+'ground_0.npy'); _p=np.load(OUT+'plan_0.npz'); P={k:_p[k] for k in _p.files}; BR=np.unpackbits(np.load(OUT+'bld_final_0.npy'),axis=1); RD=Roads(); CM=np.load(OUT+'compound.npy'); from a2_roads import HT
rgh_=np.random.default_rng(7); DRG=np.load(OUT+'droad.npy').astype(np.float32); drg=lambda x,y:DRG[((E-y)/ST).round().astype(int).clip(0,N-1),((x+E)/ST).round().astype(int).clip(0,N-1)]
q_s=np.load(OUT+'road_samples.npz',allow_pickle=True) if False else None; RLr=Roads(rails=True); railm=np.zeros((N,N),bool); kr=(abs(RLr.x)<E-9)&(abs(RLr.y)<E-9); railm[((E-RLr.y[kr])/ST).astype(int),((RLr.x[kr]+E)/ST).astype(int)]=True; from scipy.ndimage import binary_dilation; railm=binary_dilation(railm,iterations=2); from a2_roads import HW as HWq; hwm=np.zeros((N,N),bool); kh=(abs(HWq[:,0])<E-9)&(abs(HWq[:,1])<E-9); hwm[((E-HWq[kh,1])/ST).astype(int),((HWq[kh,0]+E)/ST).astype(int)]=True; hwm=binary_dilation(hwm,iterations=2)
def bad_at(x,y): r,c=((E-y)/ST).round().astype(int).clip(0,N-1),((x+E)/ST).round().astype(int).clip(0,N-1); return (DRG[r,c]<.30)|railm[r,c]|hwm[r,c]|CM[r,c]
G9=np.linspace(-.5,.5,11); GU,GV=np.meshgrid(G9,G9); H_=np.flatnonzero(P['arch']>=0); cu,su=np.cos(P['yaw'][H_]),np.sin(P['yaw'][H_]); px=P['x'][H_,None]+(GU.ravel()[None]*P['a'][H_,None])*cu[:,None]-(GV.ravel()[None]*P['b'][H_,None])*su[:,None]; py=P['y'][H_,None]+(GU.ravel()[None]*P['a'][H_,None])*su[:,None]+(GV.ravel()[None]*P['b'][H_,None])*cu[:,None]; BD=bad_at(px,py).reshape(-1,11,11); nb=BD.sum((1,2)); cut=0; gone=0
for t in np.flatnonzero(nb>0):
    i=H_[t]; M=BD[t]; best=(0,None)
    for u0 in range(0,8):
        for u1 in range(u0+3,11):
            q=M[:,u0:u1+1].any(1); v0=0
            while v0<11:
                if q[v0]: v0+=1; continue
                v1=v0
                while v1+1<11 and not q[v1+1]: v1+=1
                ar=(u1-u0)*(v1-v0); best=max(best,(ar,(u0,u1,v0,v1)),key=lambda z_:z_[0]); v0=v1+1
    if best[1] is None or best[0]<100*.34: P['arch'][i]=-1; gone+=1; continue
    u0,u1,v0,v1=[G9[k] for k in best[1]]; e0=.02 if u0>-.49 else 0; e1=.02 if u1<.49 else 0; u0+=e0;u1-=e1; a0,b0=P['a'][i],P['b'][i]; na,nb_=(u1-u0)*a0,(v1-v0)*b0
    if min(na,nb_)<2.6: P['arch'][i]=-1; gone+=1; continue
    mu,mv=(u0+u1)/2*a0,(v0+v1)/2*b0; c,s_=math.cos(P['yaw'][i]),math.sin(P['yaw'][i]); P['x'][i]+=mu*c-mv*s_; P['y'][i]+=mu*s_+mv*c; P['sx'][i]*=na/a0; P['sy'][i]*=nb_/b0; P['a'][i],P['b'][i]=na,nb_; cut+=1
say('houses cut back from a road',cut,'taken away',gone); m=np.isin(P['kind'],['flats','office','inst']); C8=np.array([[((v/255+.055)/1.055)**2.4 for v in c] for c in((240,236,226),(228,216,190),(206,206,200),(222,196,166),(214,184,160),(196,206,212),(232,222,206),(186,170,150))]); P['cd'][m,:3]=(C8[rgh_.choice(8,m.sum(),p=[.24,.20,.14,.12,.08,.07,.10,.05])]*rgh_.uniform(.85,1.03,(m.sum(),1))).astype(np.float32); P['cd'][m,6]=np.clip(P['cd'][m,6]*.8,.05,.8)
BR[:]=0; from PIL import Image,ImageDraw; im_=Image.new('L',(20320,20320),0); g_=ImageDraw.Draw(im_)
for i in np.flatnonzero(P['arch']>=0): c,s_=math.cos(P['yaw'][i]),math.sin(P['yaw'][i]); a2,b2=P['a'][i]/2,P['b'][i]/2; g_.polygon([((P['x'][i]+u*c-v*s_+E)*2,(P['y'][i]+u*s_+v*c+E)*2) for u,v in((-a2,-b2),(a2,-b2),(a2,b2),(-a2,b2))],fill=1)
BR[:]=np.asarray(im_); im_=None; say('house picture new')
L=[('ioc','IndianOil',-217,146),('ioc','IndianOil',-337,412),('ioc','IndianOil',-44,618),('ioc','Damodar Suvarna Service Station',-635,987),('ioc','IndianOil',-1563,961),('hp','Hindustan Petroleum',-1841,1042),('ioc','IndianOil Kadri',-980,1890),('ioc','IndianOil Padil',2034,973),('ioc','Vishnu Enterprises',-2369,462),('ioc','IndianOil',-1210,2075),('shell','Shell',-2393,738),('mrpl','MRPL HiQ',-618,2474),('ioc','IndianOil',-2169,-1511),('hp','Hindustan Petroleum',-2271,-1518),('bp','Bharat Petroleum',-2823,625),('mrpl','MRPL Petrol Bunk',-1185,2910),('shell','Shell',-2042,2540),('bp','Bharat Petroleum',-3112,1192),('ioc','IndianOil',-1476,2992),('hp','Hindustan Petroleum',-3656,22),('jio','Jio-bp',-3097,1990),('hp','Hindustan Petroleum',-3866,-576),('ioc','IndianOil',-3846,-946),('ioc','IndianOil',-2982,2927),('ioc','Bejai Service Station',-2929,3193),('hp','Hindustan Petroleum',-2423,3599),('ioc','IndianOil',-3745,2288),('bp','Bharat Petroleum',-1810,489),('shell','Shell',-3560,3690)]
W_,D_=25.,20.; O=[]; mr=np.flatnonzero(np.isin(RD.c,[0,1,2,3,4])&~RD.br); from scipy.spatial import cKDTree; T=cKDTree(np.stack([RD.x[mr],RD.y[mr]],1)); mr2=np.flatnonzero(np.isin(RD.c,[0,1,2,3,4,5,7])&~RD.br); T2=cKDTree(np.stack([RD.x[mr2],RD.y[mr2]],1))
def cost(cx,cy,c,s,w,d):
    u=np.linspace(-w/2,w/2,18); v=np.linspace(.3,d,14); U,V=np.meshgrid(u,v); X=cx+U*c-V*s*-1*-1; X=cx+U*c-V*s; Y=cy+U*s+V*c; ii,ok,t,l,de=RD.near(X.ravel(),Y.ravel(),6,30.); r,q=((E-Y)/ST).round().astype(int).clip(0,N-1),((X+E)/ST).round().astype(int).clip(0,N-1); hd,_=HT.query(np.stack([X.ravel(),Y.ravel()],1)); return (de.min(1)<-.1).mean()*8+BR[((Y+E)*2).astype(int).clip(0,20319),((X+E)*2).astype(int).clip(0,20319)].mean()*2.+CM[r,q].mean()*20+(hd<2.5).mean()*20
for br,nm,px,py in L:
    d,j=T.query((px,py),k=60,distance_upper_bound=75.); mm=mr; best=None
    if not np.isfinite(d[0]): d,j=T2.query((px,py),k=80,distance_upper_bound=110.); mm=mr2
    for dd,jj in zip(d,j):
        if not np.isfinite(dd): break
        i=mm[jj]
        for sg in(1,-1):
            for sc in(1.,.8):
                w,dp=W_*sc,D_*sc; ang=math.atan2(RD.ty[i],RD.tx[i])+(0 if sg>0 else math.pi); c,s=math.cos(ang),math.sin(ang); o=RD.hw[i]+.15; ex,ey=RD.x[i]+sg*RD.nx[i]*o,RD.y[i]+sg*RD.ny[i]*o; mx,my=ex-s*dp/2,ey+c*dp/2; q=cost(ex,ey,c,s,w,dp)+math.hypot(mx-px,my-py)/38.+(1-sc)*1.2+.25*(RD.c[i]>3)
                if best is None or q<best[0]: best=(q,ex,ey,ang,sc,i)
    if best is None: print('no road for',nm,px,py); continue
    if any(math.hypot(best[1]-o[1],best[2]-o[2])<24 for o in O): print('too close to another',nm); continue
    O.append((br,best[1],best[2],best[3],best[4],nm,round(best[0],2),best[5]))
say('stations',len(O),[(o[0],round(o[1]),round(o[2]),o[4],o[6]) for o in O][:40])
# ---------------------------------------------------------------- flat plot at road height, houses away
for br,ex,ey,ang,sc,nm,_,i in O:
    w,d=W_*sc,D_*sc; c,s=math.cos(ang),math.sin(ang); R=math.hypot(w/2,d)+6; r0,r1=int((E-ey-R)/ST),int((E-ey+R)/ST)+1; c0,c1=int((ex-R+E)/ST),int((ex+R+E)/ST)+1; X=-E+np.arange(c0,c1)*ST-ex; Y=(E-np.arange(r0,r1)*ST)-ey; u=X[None]*c+Y[:,None]*s; v=-X[None]*s+Y[:,None]*c; near=np.abs(RD.seg-RD.seg[i])==0; k=np.flatnonzero(near&(np.hypot(RD.x-ex,RD.y-ey)<w*.75)); uu=(RD.x[k]-ex)*c+(RD.y[k]-ey)*s; o=np.argsort(uu); zl=np.interp(u,uu[o],RD.z[k][o]) if len(k)>1 else np.full(u.shape,RD.z[i]); zt=zl+.02+.008*np.clip(v,0,d); ds=np.maximum(np.maximum(np.abs(u)-w/2,v-d),-v); a=np.clip(1-ds/4.,0,1)*(v>.6); a=np.where((ds<=0),1.,a); a*=np.clip((v-.2)/1.2,0,1); Z[r0:r1,c0:c1]=Z[r0:r1,c0:c1]*(1-a)+(zt-.05)*a; px=P['x']-ex; py=P['y']-ey; hu,hv=px*c+py*s,-px*s+py*c; rad=np.minimum(P['a'],P['b'])*.45; hit=(np.abs(hu)<w/2+rad)&(hv>-1)&(hv<d+rad)&(P['arch']>=0); P['arch'][hit]=-1
    Yb=(np.arange(int((ey-R+E)*2),int((ey+R+E)*2))+.5)/2-E-ey; Xb=(np.arange(int((ex-R+E)*2),int((ex+R+E)*2))+.5)/2-E-ex; ub=Xb[None]*c+Yb[:,None]*s; vb=-Xb[None]*s+Yb[:,None]*c; m=(np.abs(ub)<w/2+.3)&(vb>.1)&(vb<d+.4); BR[int((ey-R+E)*2):int((ey+R+E)*2),int((ex-R+E)*2):int((ex+R+E)*2)]|=m.astype(np.uint8)
print('houses moved away',int((P['arch']<0).sum()-(_p['arch']<0).sum())); np.save(OUT+'ground.npy',Z); np.savez_compressed(OUT+'plan.npz',**P); np.save(OUT+'bld_final.npy',np.packbits(BR,axis=1)); json.dump([dict(brand=o[0],x=o[1],y=o[2],ang=o[3],sc=o[4],name=o[5],w=W_*o[4],d=D_*o[4]) for o in O],open(OUT+'pumps.json','w'))
# ---------------------------------------------------------------- one station per company
from street_shapes import BRD,pumps_glb
print('pump triangles',pumps_glb(OUT+'glb/pumps.glb')); I=[]
for b in BRD:
    q=[o for o in O if o[0]==b]
    if q: ex,ey,an,sc=[np.array([o[k] for o in q]) for k in(1,2,3,4)]; zc=np.array([Z[int(round((E-(y+math.cos(a)*9*s_))/ST)),int(round((x-math.sin(a)*9*s_+E)/ST))] for x,y,a,s_ in zip(ex,ey,an,sc)]); I.append(save(f'pump_{b}',f'Pumps/SM_Pump_{b}',ex,ey,zc+.06,quat(an),np.stack([sc,sc,np.maximum(sc,.93)],1),coll=1,shadow=1,df=1))
index('Pumps',I)
open(OUT+'signs/fuel.tsv','w',encoding='utf-8').write('\n'.join('\t'.join(v) for v in[('IndianOil','#F05A14','#FFFFFF','#1E2B78','ಇಂಡಿಯನ್ ಆಯಿಲ್'),('HINDUSTAN PETROLEUM','#0A3C94','#FFFFFF','#D81E2C','ಹಿಂದೂಸ್ತಾನ್ ಪೆಟ್ರೋಲಿಯಂ'),('Bharat Petroleum','#FFD200','#0060AE','#0060AE','ಭಾರತ್ ಪೆಟ್ರೋಲಿಯಂ'),('Shell','#FBCE07','#DD1D21','#DD1D21','ಶೆಲ್'),('MRPL  HiQ','#F2F2EE','#0B7A3B','#1E2B78','ಎಂಆರ್‌ಪಿಎಲ್'),('Jio-bp','#0A7F3C','#FFFFFF','#F2C718','ಜಿಯೋ-ಬಿಪಿ')])); say('ALLDONE')
