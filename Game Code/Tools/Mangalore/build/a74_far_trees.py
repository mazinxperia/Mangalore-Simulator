"""Trees on the horizon (farther than 300 m, 274,000 copies): the real shapes of the scanned mango, rain and gulmohar trees, but only some hundred leaf bunches and a trunk; one point on the screen is 35 cm there. Same names and unit size as the old round crowns (11 m wide, 1 high). -> glb/far_crowns.glb
args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import json,struct,math
FR=OUT+'free/glb/'
def leaves(n):
    b=open(FR+n+'.glb','rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); o=28+k; A=[]; acc=lambda i,t,c:(lambda a:np.frombuffer(b,t,a['count']*c,o+j['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c))(j['accessors'][i])
    for m in j['meshes']:
        for p in m['primitives']:
            if not j['materials'][p['material']]['name'].endswith(('_leaf','_leaves')): continue
            P=acc(p['attributes']['POSITION'],'<f4',3); P=np.stack([P[:,0],-P[:,2],P[:,1]],1).astype(float); a=j['accessors'][p['indices']]; F=acc(p['indices'],{5125:'<u4',5123:'<u2'}[a['componentType']],1).astype(np.int64).reshape(-1,3); A.append(P[F].mean(1))
    return np.concatenate(A)
G=GLB(); K={}
for t,(n,bunch,size) in enumerate((('mango_tree_c',620,.95),('rain_tree_a',560,1.0),('tree_round',620,.95),('gulmohar_tree',520,1.05))):
    rg=np.random.default_rng(740+t); C=leaves(n); H=np.percentile(C[:,2],99.5); W=max(np.ptp(np.percentile(C[:,0],[1,99])),np.ptp(np.percentile(C[:,1],[1,99]))); mid=np.median(C[:,:2],0); C[:,:2]=(C[:,:2]-mid)*11./W; C[:,2]/=H; c0=np.array([0,0,np.percentile(C[:,2],45)])
    # evenly spread bunches: the crown is cut into small cells, every cell with leaves gives some
    cell=np.floor(np.c_[C[:,:2]/1.15,C[:,2]*10./1.15]).astype(int); u,i,cn=np.unique(cell,axis=0,return_index=True,return_counts=True); w=np.sqrt(cn); pick=rg.choice(len(i),min(bunch,len(i)),replace=False,p=w/w.sum()); Q=C[i[pick]]; P=[];F=[];N=[];V=[]
    for q in Q:
        d=(q-c0)*[1,1,10.]; d/=max(np.linalg.norm(d),1e-6); nn=d*.8+rg.normal(0,.55,3); nn/=np.linalg.norm(nn); a=np.cross(nn,[.3,.2,1.]); a/=np.linalg.norm(a); b=np.cross(nn,a); s=size*rg.uniform(.65,1.35)*(.75+.5*(1-q[2])); L=rg.uniform(.75,1.35); r=rg.random(); lo=len(P); up=np.array([d[0],d[1],d[2]+.55]); up/=np.linalg.norm(up); dark=np.clip(.35+.65*q[2]+.15*rg.normal(),0,1)
        for x,y,z in((-1,-.55,0),(0,-1,.18),(1,-.45,0),(.75,.6,-.1),(0,1.05,.15),(-.8,.5,-.1)): e=a*x*s*.5*L+b*y*s*.5+nn*z*s*.5; P.append(q+e*[1,1,.1]); N.append(up); V.append((r,dark,0,1))
        F+=[(lo,lo+1,lo+4),(lo+1,lo+2,lo+3),(lo+1,lo+3,lo+4),(lo,lo+4,lo+5)]
    lo=len(P); top=float(np.percentile(C[:,2],30)); m=7
    for k_,(z,rr) in enumerate(((0.,.42),(top*.5,.27),(top*1.35,.16))):
        for a in range(m): w_=6.283*a/m; P.append((rr*math.cos(w_),rr*math.sin(w_),z)); N.append((math.cos(w_),math.sin(w_),.1)); V.append((.02,.0,1.,1))
    F+=[(lo+k_*m+a,lo+k_*m+(a+1)%m,lo+(k_+1)*m+(a+1)%m) for k_ in(0,1) for a in range(m)]+[(lo+k_*m+a,lo+(k_+1)*m+(a+1)%m,lo+(k_+1)*m+a) for k_ in(0,1) for a in range(m)]
    P=np.array(P,float); F=np.array(F); G.add(f'SM_Crown_{t}',[dict(mat='Far_Leaf',P=P,F=F,N=np.array(N,float),UV=[P[:,:2]],C=np.array(V,float))]); K[n]=[len(F),np.round(np.ptp(P,0),2).tolist()]
b=G.save(OUT+'glb/far_crowns.glb'); say(K,'MB %.1f'%(b/1e6),'ALLDONE')
