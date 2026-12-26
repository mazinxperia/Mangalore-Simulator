"""What lies on the ground, 8192 x 8192 for the 10 km: R trees and leaves, G bare red soil, B paved yards, A low and wet. -> tex/T_MG_GroundMask.png ; also trees grid chm.npy (1.25 m, landscape grid)"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import rasterio; from scipy.ndimage import gaussian_filter,distance_transform_edt as edt,map_coordinates,zoom; from PIL import Image,ImageDraw
with rasterio.open(M5+'tree_height_1m.tif') as f: C=f.read(1); T=f.transform
RAD=6378137.; ax=-E+np.arange(N)*ST; lon=np.radians(LO+ax/KX)*RAD; lat=np.arcsinh(np.tan(np.radians(LA+(-ax)/KY)))*RAD; chm=np.empty((N,N),np.uint8); cc=(lon-T.c)/T.a-.5
for r in range(0,N,1024): rr=(lat[r:r+1024]-T.f)/T.e-.5; g=np.meshgrid(rr,cc,indexing='ij'); chm[r:r+1024]=map_coordinates(C,g,order=0,mode='nearest')
np.save(OUT+'chm.npy',chm); say('trees',(chm>3).mean())
z=np.load(OUT+'ground.npy'); DR=np.load(OUT+'droad.npy').astype(np.float32); w=np.unpackbits(np.load(OUT+'water.npz')['mask'],count=N*N).reshape(N,N).astype(bool)
H=np.load(OUT+'houses.npz',allow_pickle=True)['a']; P=np.load(OUT+'houses_poly.npz'); rg=np.random.default_rng(21); im=Image.new('L',(N,N),0); im2=Image.new('L',(N,N),0); g=ImageDraw.Draw(im); g2=ImageDraw.Draw(im2); pp=np.stack([(P['p'][:,0]+E)/ST,(E-P['p'][:,1])/ST],1); o=P['off']; pav=rg.random(len(H))<np.clip(.35+H[:,5]/500.,0,.9)
for i in range(len(H)):
    q=[tuple(v) for v in pp[o[i]:o[i+1]]]; g.polygon(q,fill=1)
    if pav[i]: g2.polygon(q,fill=1)
B=np.asarray(im)>0; Bp=np.asarray(im2)>0; db=(edt(~B)*ST).astype(np.float32); dp=(edt(~Bp)*ST).astype(np.float32); say('houses drawn')
R=np.load(OUT+'road_samples.npz',allow_pickle=True); m=np.isin(R['c'],[1,2,3])&~R['br']; mk=np.ones((N,N),bool); mk[((E-R['y'][m])/ST).round().astype(int).clip(0,N-1),((R['x'][m]+E)/ST).round().astype(int).clip(0,N-1)]=False; dm=(edt(mk)*ST).astype(np.float32)
def noise(cell,s): r=np.random.default_rng(s); k=int(N/cell)+3; return map_coordinates(r.standard_normal((k,k)).astype(np.float32),np.meshgrid(np.arange(N)/cell,np.arange(N)/cell,indexing='ij'),order=1,prefilter=False)
n1,n2=noise(22,1),noise(6,2); LU=Image.new('L',(N,N),0); g=ImageDraw.Draw(LU)
for ge,st,cl in pq('land_use','select geometry,subtype,class from $T'):
    k,v=wkb(ge); c={'agriculture':1,'park':2,'recreation':2,'managed':2,'horticulture':2,'construction':3}.get(st,0)
    if k=='P' and c:
        for ri in v: g.polygon([((x+E)/ST,(E-y)/ST) for x,y in ll2xy(ri[0])],fill=c)
LU=np.asarray(LU); can=gaussian_filter((chm>3).astype(np.float32),1.6); can*=np.clip(DR/2.,.35,1); say('noise')
gy,gx=np.gradient(gaussian_filter(z,1.5),ST); sl=np.hypot(gx,gy); low=np.clip((gaussian_filter(z,6.)-z)/.22,0,1)*np.clip(1-sl/.05,0,1)
bare=np.clip(1.15-(DR-.7)/1.9,0,1)*(.80+.25*n2); yard=np.clip(1.1-(db-.3)/3.2,0,1)*.80; op_=np.clip((n1*.55+n2*.35-.55)*1.3,0,1)*.62*(1-can*.6); bare=np.maximum.reduce([bare,yard,op_]); bare=np.where(LU==1,bare*.45,np.where(LU==2,bare*.6,np.where(LU==3,.95,bare))); bare=np.maximum(bare,np.clip((sl-.42)*2.6,0,1)*.9)
pave=np.maximum(np.clip(1.25-dp/1.9,0,1),np.clip(1.4-db/7.,0,1)*np.clip(1.5-dm/12.,0,1)*(DR>-1)); pave=np.clip(pave*1.15,0,1); pave[(DR<.9)&(dm>10)]=0
out=np.stack([np.clip(v,0,1)*255 for v in(can,bare,pave,np.clip(low+.0,0,1))],-1); out[w]=(0,200,0,255); out=out.astype('u1')
I=Image.fromarray(out,'RGBA').resize((8192,8192),Image.BILINEAR) if False else Image.merge('RGBA',[Image.fromarray(out[...,k]).resize((8192,8192),Image.BILINEAR) for k in range(4)]); I.save(OUT+'tex/T_MG_GroundMask.png',compress_level=1); np.save(OUT+'dbuild.npy',np.minimum(db,99).astype(np.float16)); say('saved',[float(out[...,k].mean()/255) for k in range(4)])
