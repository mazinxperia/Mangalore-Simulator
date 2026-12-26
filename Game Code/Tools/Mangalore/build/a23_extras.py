"""Creepers hanging over walls, speed breakers with paint, small plants at wall feet. -> glb/extras.glb, inst Extras"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import MB; from a9_instances import save,index,quat,tilt; from roadfield import Roads
rg=np.random.default_rng(121); f0=np.load(OUT+'front_pieces.npz'); f={k:f0[k] for k in f0.files}; L=np.hypot(f['qx']-f['px'],f['qy']-f['py']); mx,my=(f['px']+f['qx'])/2,(f['py']+f['qy'])/2; ex,ey=(f['qx']-f['px'])/L,(f['qy']-f['py'])/L; ok=(~f['low'])&(L>1.5); I=[]
# creepers in groups: one wall in twelve is overgrown
g=((mx//9).astype(int)*7919+(my//9).astype(int)*104729)%1000; w=ok&(g<95)&(rg.random(len(mx))<.8); k=np.flatnonzero(w); t=(f['ta'][k]+f['tb'][k])/2; nx,ny=ey[k],-ex[k]; yaw=np.arctan2(ey[k],ex[k]); v=rg.random(len(k))<.5
for nm,q in(('SM_Vine_A',v),('SM_Vine_B',~v)):
    j=k[q]; s=rg.uniform(.85,1.35,(len(j),1))*np.ones((1,3)); I.append(save('vine_'+nm[-1],'/Game/NorthernSky/Plants/'+nm,mx[j]+nx[q]*(f['th'][j]/2+.05),my[j]+ny[q]*(f['th'][j]/2+.05),t[q]+.08,quat(yaw[q]),s,coll=0,shadow=1,far=110,wind=25))
k2=np.flatnonzero(ok&(g<95)&(rg.random(len(mx))<.35)); t=(f['ta'][k2]+f['tb'][k2])/2; I.append(save('vine_top','/Game/NorthernSky/Plants/SM_Part_bush3',mx[k2],my[k2],t-.25,quat(rg.uniform(0,6.28,len(k2))),rg.uniform(.45,.8,(len(k2),1))*np.ones((1,3)),coll=0,shadow=1,far=110,wind=25)); print('creepers',len(k),'bushes on walls',len(k2))
# speed breakers
q0=np.load(OUT+'road_samples.npz',allow_pickle=True); q={a:q0[a] for a in q0.files}; m=np.isin(q['c'],[3,4,5])&(np.abs(q['slope'])<.06)&(np.hypot(q['x'],q['y'])<4950)&~q['br']&(q['hw']>1.6)&(q['surf']<2)&(rg.random(len(q['x']))<.0016); j=np.flatnonzero(m); RD=Roads(); ii,okk,tt,l,de=RD.near(q['x'][j],q['y'][j],24); cs=np.abs(RD.tx[ii]*q['ny'][j][:,None]-RD.ty[ii]*q['nx'][j][:,None]); alone=~((cs<.94)&okk&(de<4.)).any(1); j=j[alone]; ii,okk,tt,l,de=[a[alone] for a in(ii,okk,tt,l,de)]; z=RD.height(ii,tt,l,de,okk,.018,q['x'][j],q['y'][j]); keep=np.ones(len(j),bool)
from scipy.spatial import cKDTree
for a,b in cKDTree(np.stack([q['x'][j],q['y'][j]],1)).query_pairs(90.): keep[b]&=not keep[a]
j,z=j[keep],z[keep]; mb=MB(1); n=10; xs=np.linspace(-1.05,1.05,n+1); h=.095*np.clip(1-(xs/1.05)**2,0,1); W=14
for a in range(W):
    y0,y1=-1+2*a/W,-1+2*(a+1)/W; c=[.60,.36,.03,1] if a%2==0 else [.035,.035,.037,1]
    for i in range(n): mb.quad('P_Paint',(xs[i],y0,h[i]-.02),(xs[i+1],y0,h[i+1]-.02),(xs[i+1],y1,h[i+1]-.02),(xs[i],y1,h[i]-.02),col=c)
G=GLB(); G.add('SM_Hump',mb.merged()); G.save(OUT+'glb/extras.glb'); yw=np.arctan2(-q['nx'][j],q['ny'][j]); I.append(save('hump','Life/SM_Hump',q['x'][j],q['y'][j],z-.012,tilt(yw,q['slope'][j]*np.cos(yw),q['slope'][j]*np.sin(yw)),np.stack([np.ones(len(j)),q['hw'][j]*.97,np.ones(len(j))],1),coll=1,shadow=0,far=160)); index('Extras',I); print('speed breakers',len(j)); say('ALLDONE')
