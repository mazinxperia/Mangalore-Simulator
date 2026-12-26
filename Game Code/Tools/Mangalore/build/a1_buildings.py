"""All houses of the box: outline, best rectangle, height from the open height map, name, kind. -> SourceFiles/Mangalore/houses.npz + houses_poly.npz"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from PIL import Image,ImageDraw; import rasterio; from rasterio.warp import transform as warp
R=pq('building','select geometry,names.primary,height,num_floors,subtype,class,sources[1].dataset,roof_shape,roof_material from $T'); say('loaded',len(R))
def obb(p):
    from scipy.spatial import ConvexHull
    h=p[ConvexHull(p).vertices]; e=np.roll(h,-1,0)-h; a=np.unique(np.round(np.arctan2(e[:,1],e[:,0])%(math.pi/2),4)); c,s=np.cos(a),np.sin(a); u=h[:,0][None]*c[:,None]+h[:,1][None]*s[:,None]; v=-h[:,0][None]*s[:,None]+h[:,1][None]*c[:,None]
    A=(u.max(1)-u.min(1))*(v.max(1)-v.min(1)); i=A.argmin(); U0,U1,V0,V1=u[i].min(),u[i].max(),v[i].min(),v[i].max(); cu,cv=(U0+U1)/2,(V0+V1)/2; return cu*c[i]-cv*s[i],cu*s[i]+cv*c[i],a[i],U1-U0,V1-V0
rows=[];polys=[];txt=[]; bad=0
for ge,nm,hh,fl,st,cl,ds,rs,rm in R:
    k,v=wkb(ge)
    if k!='P': bad+=1; continue
    for rings in v:
        p=ll2xy(rings[0])[:-1]; c=p.mean(0)
        if max(abs(c))>E-15 or len(p)<3: continue
        x,y=p[:,0]-c[0],p[:,1]-c[1]; ar=.5*abs((x*np.roll(y,-1)-y*np.roll(x,-1)).sum())
        if ar<8: continue
        try: ox,oy,an,L,W=obb(p-c)
        except Exception: bad+=1; continue
        if W>L: L,W,an=W,L,an+math.pi/2
        rows.append((ox+c[0],oy+c[1],an,L,W,ar,ar/max(L*W,1e-6),hh or 0,fl or 0,len(p))); polys.append(p.astype(np.float32)); txt.append((nm or '',st or '',cl or '',ds or '',rs or '',rm or ''))
A=np.array(rows); n=len(A); say('kept',n,'bad',bad)
# heights: label image on the grid of the height map
with rasterio.open(M5+'google25d_building_height.tif') as f: H=f.read(1); T=f.transform; crs=f.crs
al=np.concatenate(polys); ll=np.stack([al[:,0]/KX+LO,al[:,1]/KY+LA],1)
if crs and crs.to_epsg()!=4326: X,Y=warp('EPSG:4326',crs,ll[:,0],ll[:,1]); X,Y=np.array(X),np.array(Y)
else: X,Y=ll[:,0],ll[:,1]
px=np.stack([(X-T.c)/T.a,(Y-T.f)/T.e],1); im=Image.new('I',(H.shape[1],H.shape[0]),0); g=ImageDraw.Draw(im); o=0; order=np.argsort(-A[:,5]); off=np.concatenate([[0],np.cumsum([len(p) for p in polys])])
for i in order: g.polygon([tuple(q) for q in px[off[i]:off[i+1]]],fill=int(i)+1)
L=np.asarray(im).ravel(); m=np.flatnonzero(L); lab=L[m]-1; hv=H.ravel()[m].astype(float); hv=np.where(np.isfinite(hv)&(hv>=0)&(hv<200),hv,0); o=np.lexsort((hv,lab)); lab,hv=lab[o],hv[o]; cnt=np.bincount(lab,minlength=n); st_=np.concatenate([[0],np.cumsum(cnt)])[:-1]
def pct(q): i=np.clip(st_+np.floor(np.maximum(cnt-1,0)*q).astype(int),0,len(hv)-1); return np.where(cnt>0,hv[i],0)
h50,h80,h95=pct(.5),pct(.8),pct(.95); say('heights done')
np.savez_compressed(OUT+'houses.npz',a=A.astype(np.float32),h50=h50.astype(np.float32),h80=h80.astype(np.float32),h95=h95.astype(np.float32),txt=np.array(txt,dtype=object)); np.savez_compressed(OUT+'houses_poly.npz',p=np.concatenate(polys),off=off)
# calibration with houses whose floors are known
f=A[:,8]; k=(f>0)&(h80>1); print('known floors',k.sum()); 
for q in(1,2,3,4,5,6,8,10,15,20): 
    s=k&(f==q)
    if s.sum(): print('  floors',q,'n',s.sum(),'h50 %.1f h80 %.1f h95 %.1f'%(np.median(h50[s]),np.median(h80[s]),np.median(h95[s])))
s=k&(f>=1)&(f<40); print('fit h95/floors median',np.median(h95[s]/f[s]),'h80',np.median(h80[s]/f[s])); s=A[:,7]>0; print('known heights',s.sum(),'ratio h95/height',np.median(h95[s]/A[s,7]))
inb=np.hypot(A[:,0],A[:,1])<5000; print('in 5 km',inb.sum(),'no height',(h80[inb]<1).sum()); print('area pct',np.percentile(A[inb,5],[5,25,50,75,95,99]).round()); print('fill ratio pct',np.percentile(A[inb,6],[5,25,50,75]).round(2)); print('h80 pct',np.percentile(h80[inb],[5,25,50,75,90,95,99]).round(1)); print('h95 pct',np.percentile(h95[inb],[5,25,50,75,90,95,99]).round(1))
