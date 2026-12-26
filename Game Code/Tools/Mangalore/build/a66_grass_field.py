"""Where real grass may stand: distance in metres to the next road, footpath, house, wall, rail, pump or water, kept as a distance picture (8192, 10160 m), so the edge stays sharp although one point is 1.24 m. -> tex/T_MG_GrassField.png (0 = 2 m inside something, 85 = the edge, 255 = 4 m away from everything)
args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt as edt,map_coordinates; from PIL import Image,ImageDraw
F=np.load(OUT+'droad.npy').astype(np.float32); z=np.load(OUT+'road_samples.npz',allow_pickle=True); T=cKDTree(np.stack([z['x'],z['y']],1))
# along footpaths the edge is further out: exact distance from the road samples
r_,c_=np.nonzero((F>-.6)&(F<6.5)); say('cells near roads',len(r_)); fL,fR,hw,nx,ny=z['fL'],z['fR'],z['hw'],z['nx'],z['ny']
for a in range(0,len(r_),1500000):
    r,c=r_[a:a+1500000],c_[a:a+1500000]; x=-E+c*ST; y=E-r*ST; d,i=T.query(np.stack([x,y],1),k=4,workers=3,distance_upper_bound=16.); ok=np.isfinite(d); i=np.where(ok,i,0); dx=x[:,None]-z['x'][i]; dy=y[:,None]-z['y'][i]; t=dx*nx[i]+dy*ny[i]; l=np.abs(-dx*ny[i]+dy*nx[i]); f=np.where(t>0,fL[i],fR[i]); e=np.hypot(np.maximum(np.abs(t)-hw[i]-np.where(f>.3,f+.12,.18),0),np.maximum(l-1.2,0))+np.minimum(np.abs(t)-hw[i]-np.where(f>.3,f+.12,.18),0); F[r,c]=np.where(ok,e,9.).min(1)
say('footpaths in'); D=np.load(OUT+'dbuild.npy').astype(np.float32); F=np.minimum(F,np.where(D>0,D-.55,-1.5)); del D
w=np.unpackbits(np.load(OUT+'water.npz')['mask'],count=N*N).reshape(N,N).astype(bool); F[w]=np.minimum(F[w],-1.); del w
F[np.load(OUT+'compound.npy')]=-2.      # home has its own garden
# rails, pumps, walls: drawn, then measured
im=Image.new('L',(N,N),0); g=ImageDraw.Draw(im); J=json.load(open(OUT+'inst/index.json')); n=0
for q in J['Rails']+J.get('Pumps',[])+J.get('Stations',[]):
    a=np.fromfile(OUT+'inst/'+q['file']+'.bin',np.float32).reshape(q['n'],10+q['cd']); rr=dict(track2=2.1,rail_deck2=2.6).get(q['file'],9. if 'pump' in q['file'].lower() else 1.2)
    for p in a: x,y=p[0]/100,-p[1]/100; X,Y,k=(x+E)/ST,(E-y)/ST,rr/ST; g.ellipse([X-k,Y-k,X+k,Y+k],fill=1); n+=1
try:
    W_=np.load(OUT+'wall_pieces.npz',allow_pickle=True); k=[k for k in W_.files]; say('walls',k,[W_[q].shape for q in k][:6])
except Exception as e: say('no walls',str(e)[:80])
B=np.asarray(im)>0; say('things drawn',n,round(float(B.mean()),4)); F=np.minimum(F,(edt(~B)*ST).astype(np.float32)-np.where(B,.8,.0).astype(np.float32)); del B
u=(np.arange(8192)+.5)/8192*2*E/ST; o=np.empty((8192,8192),np.uint8)
for a in range(0,8192,512): g_=np.meshgrid(u[a:a+512],u,indexing='ij'); o[a:a+512]=(np.clip(map_coordinates(F,g_,order=1,mode='nearest'),-2,4)+2)/6*255
Image.fromarray(o).save(OUT+'tex/T_MG_GrassField.png',compress_level=2); say('free ground',round(float((o>95).mean()),3),'ALLDONE')
