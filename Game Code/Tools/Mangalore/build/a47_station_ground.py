"""Takes the ground down under the station platforms (and inside the Central station building) so it does not poke through.
args: <pylib> [write]. Without 'write' it only counts; with it, OUT/ground.npy is changed."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); WRITE='write' in sys.argv[2:]; sys.argv=sys.argv[:2]
_s=open(os.path.join(HERE,'a40_stations.py'),encoding='utf-8').read().split('# ---------------------------------------------------------------- bridges over roads')[0]
__file__=os.path.join(HERE,'a40_stations.py'); exec(_s)          # only the platform shapes; writes nothing
P_=[];Zt=[]
for R in RUNS:
    u=R['u']; uu=np.arange(u[0],u[-1]+.01,.5); f=lambda v:np.interp(uu,u,v)
    a,b,ramp=f(R['a']),f(R['b']),f(R['ramp']); r0=f(R['z0']-.76+.84*R['ramp']); r1=f(R['z1']-.76+.84*R['ramp'])
    for t in np.linspace(0,1,25):
        P_.append(R['c']+uu[:,None]*R['d']+(a+(b-a)*t)[:,None]*R['n']); Zt.append(r0+(r1-r0)*t-.25)
P_=np.concatenate(P_); Zt=np.concatenate(Zt); PT=cKDTree(P_)
CM=np.load(OUT+'compound.npy')
road=cKDTree(np.c_[q['x'],q['y']])
new=Z.copy()
def cells(x0,x1,y0,y1):
    i0,j0=cell(x0,y1); i1,j1=cell(x1,y0); I,J=np.mgrid[i0:i1+1,j0:j1+1]; I=I.ravel(); J=J.ravel(); return I,J,np.c_[J*ST-E,E-I*ST]
def keep(I,J,XY):
    """cells that may change: no compound, not within road half width + 1 m"""
    ok=~CM[I,J]; dd,ii=road.query(XY,k=8,distance_upper_bound=20.); f=np.isfinite(dd); ii=np.where(f,ii,0); ok&=~(f&(dd<q['hw'][ii]+1.)).any(1); return ok
for R in RUNS:
    E_=np.concatenate([R['mid']-R['W'][:,None]/2*R['n'],R['mid']+R['W'][:,None]/2*R['n']]); mn=E_.min(0)-9; mx=E_.max(0)+9
    I,J,XY=cells(mn[0],mx[0],mn[1],mx[1]); d,i=PT.query(XY,distance_upper_bound=8.5); k=np.isfinite(d); I,J,XY,d,i=I[k],J[k],XY[k],d[k],i[k]
    ok=keep(I,J,XY); I,J,d,i=I[ok],J[ok],d[ok],i[ok]
    s=np.clip((d-2.5)/6.,0,1); s=s*s*(3-2*s); t=Zt[i]+(Z[I,J]-Zt[i])*s
    low=t<new[I,J]; new[I[low],J[low]]=t[low]
def report(label,a,b):
    d=a-b; n=int((d<-.01).sum()); print(label,'cells',n,'biggest drop %.2f m'%float(-d.min()))
report('platforms',new,Z)
# Central station building (house 6643): nothing above its floor
pl=np.load(OUT+'plan.npz'); h=6643; hx,hy,hz,yw,A_,B_=[float(pl[k][h]) for k in('x','y','z','yaw','a','b')]
before=new.copy(); r=math.hypot(A_,B_)/2+2; I,J,XY=cells(hx-r,hx+r,hy-r,hy+r); d=XY-[hx,hy]; lx=d[:,0]*math.cos(yw)+d[:,1]*math.sin(yw); ly=-d[:,0]*math.sin(yw)+d[:,1]*math.cos(yw)
k=(np.abs(lx)<A_/2+1)&(np.abs(ly)<B_/2+.6); I,J,XY=I[k],J[k],XY[k]; ok=keep(I,J,XY); I,J=I[ok],J[ok]; low=new[I,J]>hz; new[I[low],J[low]]=hz
report('station building',new,before); report('total',new,Z)
if WRITE: np.save(OUT+'ground.npy',new.astype(Z.dtype)); print('ground.npy written')
else: print('not written (give the argument write)')
