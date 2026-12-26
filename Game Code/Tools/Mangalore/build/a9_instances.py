"""Turns tables of copies into small binary files for Unreal: inst/<name>.bin = float32 rows x y z(cm) qx qy qz qw sx sy sz + custom data; index in inst/index.json"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import os
os.makedirs(OUT+'inst',exist_ok=True)
def quat(yaw,pitch=0.,roll=0.):
    """yaw counter-clockwise seen from above (north up), then tilt: slopes gx, gy are given by tilt()"""
    yaw=np.asarray(yaw,float); h=-yaw/2; return np.stack([0*h,0*h,np.sin(h),np.cos(h)],1)          # Unreal: y points south, so the turn is mirrored
def tilt(yaw,gx,gy):
    """turn plus lean with the ground (gx rise per metre east, gy per metre north)"""
    n=np.stack([-np.asarray(gx),np.asarray(gy),np.ones(len(gx))],1); n/=np.linalg.norm(n,axis=1)[:,None]          # normal in Unreal axes (y south)
    ax=np.stack([-n[:,1],n[:,0],0*n[:,0]],1); w=1+n[:,2]; q=np.concatenate([ax,w[:,None]],1); q/=np.linalg.norm(q,axis=1)[:,None]; r=quat(yaw); x1,y1,z1,w1=q.T; x2,y2,z2,w2=r.T; return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],1)
def save(name,mesh,x,y,z,q,s,cd=None,**opt):
    """one file per mesh"""
    s=np.broadcast_to(np.asarray(s,float),(len(x),3)) if np.ndim(s)<2 else s; A=np.concatenate([np.stack([np.asarray(x)*100,-np.asarray(y)*100,np.asarray(z)*100],1),q,s]+([cd] if cd is not None else []),1).astype('<f4'); A.tofile(OUT+f'inst/{name}.bin'); return dict(file=name,mesh=mesh,n=len(x),cd=0 if cd is None else cd.shape[1],**opt)
def index(group,L): p=OUT+'inst/index.json'; J=json.load(open(p)) if os.path.exists(p) else {}; J[group]=L; json.dump(J,open(p,'w'),indent=0); say(group,len(L),'kinds',sum(q['n'] for q in L),'copies')
if __name__=='__main__':
    P=np.load(OUT+'plan.npz'); a=P['arch']; L=[]; H_=np.hypot(P['x'],P['y'])
    for i in range(a.max()+1):
        k=np.flatnonzero(a==i)
        if len(k): L.append(save(f'house_{i:03d}',f'Houses/SM_H_{i:03d}',P['x'][k],P['y'][k],P['z'][k],quat(P['yaw'][k]),np.stack([P['sx'][k],P['sy'][k],P['sz'][k]],1),P['cd'][k],coll=1,shadow=1,df=1))
    index('Houses',L)
