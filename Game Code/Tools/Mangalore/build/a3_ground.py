"""Ground of the whole box on the landscape grid (8129 x 8129, 1.25 m): hills, river bed, streams, roads pressed in, house plots flat.
 -> ground.npy (row 0 = north, level metres), water.npz, compound.npy (mask of NorthernSky, 1.25 m), house floor heights in houses_z.npy"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from a2_roads import base; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt as edt,gaussian_filter,binary_closing,binary_fill_holes,binary_dilation,map_coordinates,zoom; from PIL import Image,ImageDraw
WL=-15.6
ax=-E+np.arange(N)*ST; YS=-ax                                                     # row r -> y = +E - r*ST
pix=lambda p:[((x+E)/ST,(E-y)/ST) for x,y in p]
# ---------------------------------------------------------------- base
z=np.empty((N,N),np.float32)
for r in range(0,N,512):
    yy,xx=np.meshgrid(YS[r:r+512],ax,indexing='ij'); z[r:r+512]=base(xx.ravel(),yy.ravel(),1).reshape(yy.shape)
z=gaussian_filter(z,5.); say('base',z.min(),z.max())
rg=np.random.default_rng(3); nz=np.zeros((N,N),np.float32)
for cell,amp in((40,.32),(14,.16),(5,.07)): 
    m=int(N/cell)+4; f=rg.standard_normal((m,m)).astype(np.float32); nz+=amp*map_coordinates(f,np.meshgrid(np.arange(N)/cell+1,np.arange(N)/cell+1,indexing='ij'),order=1,prefilter=False)
say('small bumps')
# ---------------------------------------------------------------- compound: keep the old land and stay out
J=json.load(open(PRJ+'SourceFiles/Layout/placements.json')); im=Image.new('L',(N,N),0); g=ImageDraw.Draw(im)
def qrot(q,v): u=q[:3]; w=q[3]; return v+2*np.cross(u,np.cross(u,v)+w*v)
for grp in('Podium','Garden','Gate','Ramps','Courts','Parking','Clubhouse','ClubRooms','Pool','Lobby','Towers_Floors'):
    M=glb_load(MOD+grp+'.glb')
    for nm,L in J['place'].get(grp,{}).items():
        for part in J['parts'].get(nm,[]):
            for _,P,F in M.get(part,[]):
                U=np.stack([P[:,0],P[:,2],P[:,1]],1)*100.
                for v in L:
                    W=qrot(np.array(v[3:7]),U*np.array(v[7:10]))+np.array(v[:3]); X,Y=W[:,0]/100,-W[:,1]/100
                    if len(F)>60000: F=F[::3]
                    for t in F: g.polygon([((X[i]+E)/ST,(E-Y[i])/ST) for i in t],fill=1)
CM=np.asarray(im)>0; c0,c1=N//2-420,N//2+420; sub=binary_fill_holes(binary_closing(CM[c0:c1,c0:c1],iterations=5)); CM=np.zeros((N,N),bool); CM[c0:c1,c0:c1]=sub; np.save(OUT+'compound.npy',CM); say('compound area m2',CM.sum()*ST*ST)
im=Image.new('F',(N,N),-999.); g=ImageDraw.Draw(im)      # the old land surface near home, exactly
for nm,L in glb_load(MOD+'City_Land.glb').items():
    if nm.startswith('SM_Land_S'):
        for _,P,F in L:
            X,Y,H=P[:,0],-P[:,2],P[:,1]; k=(np.hypot(X,Y)<420)[F].all(1)
            for t in F[k]: g.polygon([((X[i]+E)/ST,(E-Y[i])/ST) for i in t],fill=float(H[t].mean()))
OLDZ=np.asarray(im).copy(); _v=(OLDZ>-900).astype(np.float32); _b=gaussian_filter(np.where(_v>0,OLDZ,0),2.2)/np.maximum(gaussian_filter(_v,2.2),1e-6); OLDZ=np.where((_v>0)&~CM,_b,OLDZ); rr=np.hypot(*np.meshgrid(ax,ax)); w=np.where(OLDZ>-900,np.clip((330-rr)/110,0,1),0); w=np.maximum(w,np.where(OLDZ>-900,CM,0)); z=z*(1-w)+np.where(OLDZ>-900,OLDZ,0)*w; nz*=(1-np.clip((420-rr)/150,0,1)).astype(np.float32); say('old land near home kept')
# ---------------------------------------------------------------- river, sea, ponds
im=Image.new('L',(N,N),0); g=ImageDraw.Draw(im); lines=[]; ponds=[]
for ge,st,cl in pq('water','select geometry,subtype,class from $T'):
    k,v=wkb(ge)
    if k=='P':
        for rings in v:
            p=ll2xy(rings[0]); big=st in('ocean','physical','river','lake') or cl in('river','ocean','sea')
            if st in('human_made','wastewater'): continue
            if big:
                g.polygon(pix(p),fill=1)
                for h in rings[1:]: g.polygon(pix(ll2xy(h)),fill=0)
            else: ponds.append(p)
    elif k=='L' and st in('stream','canal','river'): lines+=[(ll2xy(q),st,cl) for q in v]
WM=np.asarray(im)>0
d_in=edt(WM).astype(np.float32)*ST; d_out=edt(~WM).astype(np.float32)*ST; land_min=WL+.55+np.minimum(d_out*.012,.9); z=np.where(WM,WL-np.minimum(.35+d_in*.10,4.5),np.maximum(z,np.minimum(land_min,WL+.25+d_out*.22))); nz=np.where(WM,0,nz); say('river and sea share %.3f'%WM.mean())
def zat(a,x,y): return map_coordinates(a,[(E-np.asarray(y))/ST,(np.asarray(x)+E)/ST],order=1,mode='nearest')
WAT=[]
for p in ponds:
    if np.abs(p).max()>E-20: continue
    q=np.concatenate([p,p[:1]]); lv=float(np.percentile(zat(z,q[:,0],q[:,1]),15))-.45; im=Image.new('L',(N,N),0) if False else None; x0,y0=p.min(0)-6; x1,y1=p.max(0)+6; c0,c1_=int((x0+E)/ST),int((x1+E)/ST)+1; r0,r1=int((E-y1)/ST),int((E-y0)/ST)+1; t=Image.new('L',(c1_-c0,r1-r0),0); ImageDraw.Draw(t).polygon([(a-c0,b-r0) for a,b in pix(p)],fill=1); m=np.asarray(t)>0; di=edt(m)*ST; do=edt(~m)*ST; s=z[r0:r1,c0:c1_]; s[:]=np.where(m,np.minimum(lv-.25-np.minimum(di*.35,1.6),s),np.minimum(s,np.maximum(s-3,lv+.15+do*.5))); s[:]=np.where((~m)&(do<3),np.maximum(s,lv+.12),s); WAT.append(('pond',np.concatenate([p,np.full((len(p),1),lv)],1),0.))
for p,st,cl in lines:                                                             # streams and open drains: water always runs down
    d=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))]); 
    if d[-1]<8: continue
    s=np.arange(0,d[-1],2.); x,y=np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1]); k=(np.abs(x)<E-12)&(np.abs(y)<E-12)
    if k.sum()<5: continue
    x,y=x[k],y[k]; gz=zat(z,x,y); gz=np.convolve(np.pad(gz,8,'edge'),np.ones(17)/17,'valid'); wd=dict(river=9.,stream=2.6,canal=1.5)[st]; dp=dict(river=1.6,stream=1.3,canal=1.0)[st]
    if gz[0]<gz[-1]-.3: x,y,gz=x[::-1],y[::-1],gz[::-1]
    ws=np.maximum(np.minimum.accumulate(gz-dp),WL+.02); WAT.append((st,np.stack([x,y,ws],1),wd))
SP=np.concatenate([a for k,a,w in WAT if k!='pond']+[np.zeros((0,3))]); SW=np.concatenate([np.full(len(a),w) for k,a,w in WAT if k!='pond']+[np.zeros(0)]); T_=cKDTree(SP[:,:2]); mk=np.zeros((N,N),bool); mk[np.clip(((E-SP[:,1])/ST).round().astype(int),0,N-1),np.clip(((SP[:,0]+E)/ST).round().astype(int),0,N-1)]=True; mk=binary_dilation(mk,iterations=9)&~WM; r,c=np.nonzero(mk); dd,ii=T_.query(np.stack([ax[c],YS[r]],1),k=1,workers=-1); bed=SP[ii,2]-.30; hwd=SW[ii]/2; zz=z[r,c]; z[r,c]=np.where(dd<hwd,np.minimum(zz,bed),np.minimum(zz,bed+(dd-hwd)*1.15+.0)); nz[r,c]*=np.clip((dd-hwd-2)/4,0,1); say('streams',len(WAT)); STR=mk
np.savez_compressed(OUT+'water.npz',kind=np.array([k for k,_,_ in WAT]),w=np.array([w for _,_,w in WAT]),p=np.concatenate([a for _,a,_ in WAT]),off=np.concatenate([[0],np.cumsum([len(a) for _,a,_ in WAT])]),WL=WL,mask=np.packbits(WM))
# ---------------------------------------------------------------- roads pressed in
from roadfield import Roads; from a2_roads import HW as HWP
_r=np.load(OUT+'roads.npz',allow_pickle=True); _g=zat(z,_r['X'],_r['Y']); RD=Roads(bridges=False,ground=_g); RL=Roads(rails=True,bridges=False,ground=_g); say('road points',len(RD.x),'rail',len(RL.x))
mk=np.zeros((N,N),bool)
for q in(RD,RL): k=(np.abs(q.x)<E)&(np.abs(q.y)<E); mk[((E-q.y[k])/ST).round().astype(int),((q.x[k]+E)/ST).round().astype(int)]=True
mk=edt(~mk)*ST<24.; inC=CM.copy(); k=(np.abs(HWP[:,0])<E-3)&(np.abs(HWP[:,1])<E-3); hr,hc=((E-HWP[k,1])/ST).round().astype(int),((HWP[k,0]+E)/ST).round().astype(int); HWZ=np.full((N,N),1e4,np.float32); 
for u in(-1,0,1):
    for v in(-1,0,1): np.minimum.at(HWZ,(hr+u,hc+v),HWP[k,2]-.42)
def press(z):
    r,c=np.nonzero(mk&~inC); dmin=np.full((N,N),99.,np.float32)
    for q in range(0,len(r),1500000):
        a,b=r[q:q+1500000],c[q:q+1500000]; x,y=ax[b],YS[a]; lo=np.full(len(a),-1e4); hi=np.full(len(a),1e4); best=np.full(len(a),99.); v=None
        for S_,cr in((RD,.018),(RL,0.)):
            ii,ok,t,l,de=S_.near(x,y,14,34.); zr=S_.z[ii]+S_.slope[ii]*np.clip(l,-1.5,1.5); f=np.maximum(de-1.3,0); lo=np.maximum(lo,np.where(ok,zr-.10-.62*f,-1e4).max(1)); hi=np.minimum(hi,np.where(ok,zr-.06+.72*f,1e4).min(1)); d0=de.min(1); h=S_.height(ii,t,l,de,ok,cr,x,y)-.07-.16*np.clip(-(d0+.35)/.6,0,1); v=np.where(d0<best,h,v if v is not None else 0); best=np.minimum(best,d0)
        s=z[a,b]; m=lo>hi; w=np.clip(s,np.minimum(lo,hi),np.maximum(lo,hi)); w=np.where(m,(lo+hi)/2,w); z[a,b]=np.where(best<1.35,v,w); dmin[a,b]=best
    return np.minimum(z,HWZ),dmin
z,DR=press(z); say('roads pressed in, points',int((mk&~inC).sum()))
nz*=np.clip((DR-1.5)/7,0,1)
# ---------------------------------------------------------------- house plots
H=np.load(OUT+'houses.npz',allow_pickle=True); A=H['a'].astype(float); n=len(A); fl=np.zeros(n,np.float32); drop=np.zeros(n,np.float32); wsum=np.zeros((N,N),np.float32); zsum=np.zeros((N,N),np.float32)
z=(z+nz).astype(np.float32)
for i in range(n):
    x,y,an,L,W=A[i,:5]; ca,sa=math.cos(an),math.sin(an); R_=.5*math.hypot(L,W)+4.; r0=max(int((E-y-R_)/ST),0); r1=min(int((E-y+R_)/ST)+2,N); c0=max(int((x-R_+E)/ST),0); c1=min(int((x+R_+E)/ST)+2,N); u=ax[c0:c1][None]-x; v=YS[r0:r1][:,None]-y; a=np.abs(u*ca+v*sa)-L/2; b=np.abs(-u*sa+v*ca)-W/2; d=np.where((a>0)&(b>0),np.hypot(np.maximum(a,0),np.maximum(b,0)),np.maximum(a,b)); s=z[r0:r1,c0:c1]; ins=d<1.2
    if not ins.any(): fl[i]=float(zat(z,x,y)); continue
    q=s[ins]; g0=float(np.median(q)); dr=DR[r0:r1,c0:c1]; rs=(d<3.5)&(dr<2.2); 
    if rs.any(): g0=.55*g0+.45*float(np.median(s[rs])+.12)                       # near a road the yard follows the road
    fl[i]=g0; drop[i]=q.max()-q.min(); w=np.clip((3.6-d)/2.2,0,1); wsum[r0:r1,c0:c1]=np.maximum(wsum[r0:r1,c0:c1],w); zsum[r0:r1,c0:c1]+=0; m=w>=wsum[r0:r1,c0:c1]-1e-6; t=zsum[r0:r1,c0:c1]; t[m]=g0
z=np.where((wsum>0)&~CM&~WM&~STR,z*(1-wsum)+zsum*wsum,z).astype(np.float32); say('house plots flat; drop over 1 m: %.0f %%'%(100*(drop>1).mean()))
z,DR=press(z); say('roads again')
z=np.where(CM,np.where(OLDZ>-900,OLDZ,z),z)
# floor height: a little over the finished ground around the house
def ring(i_,t): x,y,an,L,W=[A[:,k] for k in range(5)]; return None
ca,sa=np.cos(A[:,2]),np.sin(A[:,2]); Q=[]
for u,v in((1,1),(1,-1),(-1,1),(-1,-1),(1,0),(-1,0),(0,1),(0,-1),(0,0)): a=u*(A[:,3]/2+.4); b=v*(A[:,4]/2+.4); Q.append(zat(z,A[:,0]+a*ca-b*sa,A[:,1]+a*sa+b*ca))
Q=np.array(Q); fz=np.maximum(np.median(Q,0)+.32,np.percentile(Q,85,0)+.10); fz=np.minimum(fz,np.median(Q,0)+1.6); np.savez_compressed(OUT+'houses_z.npz',floor=fz.astype(np.float32),lo=Q.min(0).astype(np.float32),hi=Q.max(0).astype(np.float32),drop=drop); say('floor over lowest ground p50 %.2f p95 %.2f p99 %.2f'%tuple(np.percentile(fz-Q.min(0),[50,95,99])))
np.save(OUT+'ground.npy',z); np.save(OUT+'droad.npy',np.minimum(DR,99).astype(np.float16)); np.save(OUT+'wetmask.npy',np.packbits(WM|STR)); say('saved, heights',float(z.min()),float(z.max()))
