"""Round edges for the two kinds of files that are made at their real place in the map and hold thousands of blocks: compound walls (walls_XX.glb) and shop boards (signs.glb).
It reads the finished file, finds every block in it again and writes it with round edges: tops of walls and copings, all edges of pillars and their caps; boards get a real frame. Nothing moves.
a10_walls.py and a13_signs.py call it at their end. By hand: a91_round_tiles.py <pylib> walls signs [src=folder with the sharp files] [dst=folder]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import tmpl,MB,R2; import os,glob
class Stream(GLB):
    """.glb writer that keeps nothing in memory"""
    def __init__(s,fn): super().__init__(); s.fn=fn; s.f=open(fn+'.part','wb')
    def _v(s,a,typ,ct,mm=False,target=None): r=super()._v(a,typ,ct,mm,target); s.f.write(s.bin.pop()); return r
    def close(s):
        s.f.close(); s.j['buffers']=[dict(byteLength=s.o)]; h=json.dumps(s.j,separators=(',',':')).encode(); h+=b' '*(-len(h)%4)
        with open(s.fn+'.new','wb') as f, open(s.fn+'.part','rb') as b:
            f.write(struct.pack('<III',0x46546C67,2,12+8+len(h)+8+s.o)+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',s.o,0x004E4942))
            while True:
                d=b.read(1<<24)
                if not d: break
                f.write(d)
        os.remove(s.fn+'.part'); os.replace(s.fn+'.new',s.fn)
def read(fn):
    f=open(fn,'rb'); f.read(12); n,_=struct.unpack('<II',f.read(8)); j=json.loads(f.read(n)); f.read(8); base=20+n+8; z=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1).astype(float)
    def acc(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; t=np.dtype(CT[a['componentType']]); f.seek(base+v.get('byteOffset',0)); return np.frombuffer(f.read(a['count']*k*t.itemsize),t).reshape(-1,k)
    for m in j['meshes']: yield m['name'],[dict(mat=j['materials'][p['material']]['name'],P=z(acc(p['attributes']['POSITION'])),N=z(acc(p['attributes']['NORMAL'])),U=acc(p['attributes']['TEXCOORD_0']).astype(float),C=acc(p['attributes']['COLOR_0'])/255.,F=len(j['accessors'][p['indices']]) and j['accessors'][p['indices']]['count']//3) for p in m['primitives']]
    f.close()
def rounded(C,c,skip,flat,u0,col):
    """blocks (n,2,2,2,3) along x, side y (0 = the right side of the line p-q), z: places and shading like MB.hexa, texture places like a10 makes them"""
    m=len(C); S,K,N,A,X,F=tmpl(skip,flat); n=len(S); I=S.astype(int); ix=np.arange(n); p=C[:,I[:,0],I[:,1],I[:,2]].copy(); E=[]
    for a in range(3): J=I.copy(); J[:,a]=1-J[:,a]; e=C[:,J[:,0],J[:,1],J[:,2]]-C[:,I[:,0],I[:,1],I[:,2]]; E.append(e/np.maximum(np.linalg.norm(e,axis=-1,keepdims=True),1e-9))
    for a in range(3):
        k=np.flatnonzero(K[:,a]!=0)
        if len(k): p[:,k]+=E[a][:,k]*c[:,None,None]
    d=C[:,1,0,0,:2]-C[:,0,0,0,:2]; l=np.linalg.norm(d,axis=1); e=d/l[:,None]; e3=np.c_[e,0*l]; lf=np.stack([-e[:,1],e[:,0],0*l],1); sl=(C[:,1,0,1,2]-C[:,0,0,1,2])/l; up=np.stack([-e[:,0]*sl,-e[:,1]*sl,1+0*sl],1); up/=np.linalg.norm(up,axis=1)[:,None]; FN={(1,0):-lf,(1,1):lf,(0,1):e3,(0,0):-e3,(2,1):up}; Nn=np.stack([FN[int(np.abs(v).argmax()),int(v.sum()>0)] for v in N],1)
    q=p-C[:,None,0,0,0]; al=(q[...,:2]*e[:,None]).sum(-1); ac=(q[...,:2]*lf[:,None,:2]).sum(-1); t=al/l[:,None]; zb=C[:,0,0,0,2][:,None]+(C[:,1,0,0,2]-C[:,0,0,0,2])[:,None]*t; zt=C[:,0,0,1,2][:,None]+(C[:,1,0,1,2]-C[:,0,0,1,2])[:,None]*t; z=p[...,2]; L=np.stack([al+u0[:,None],ac,z],-1); L[:,A[:,0]==1,1]=ac[:,A[:,0]==1]; uv=np.stack([L[:,ix,A[:,0]],L[:,ix,A[:,1]]],-1)+X*c[:,None,None]; u1=np.stack([z-zb-.55,np.maximum(zt-z,0)],-1); FF=(np.arange(m)[:,None,None]*n+F).reshape(-1,3); P=p.reshape(-1,3); Nn=Nn.reshape(-1,3); fl=(np.cross(P[FF[:,1]]-P[FF[:,0]],P[FF[:,2]]-P[FF[:,0]])*Nn[FF].sum(1)).sum(1)<0; FF[fl]=FF[fl][:,::-1]; return P,FF,Nn,uv.reshape(-1,2),u1.reshape(-1,2),np.repeat(col,n,0)
def walls(src,dst,only=None):
    T=[0,0,0]
    for fn in sorted(glob.glob(src+'walls_*.glb')):
        b=os.path.basename(fn)
        if only and b not in only: continue
        G=Stream(dst+b); cnt=dict(pillar=0,top=0,plain=0)
        for name,prims in read(fn):
            out=[]
            for q in prims:
                P=q['P'].reshape(-1,4,3); n=len(P); T[0]+=2*n; caps=q['mat']!='W_Metal'; upq=q['N'].reshape(-1,4,3)[:,0,2]>.5; e=np.flatnonzero(np.diff(np.r_[0,upq.astype(int),0])); S=[];used=0
                for s0,s1 in zip(e[::2],e[1::2]):                                      # one block group: m fronts, m backs, m tops, m + m ends
                    m=s1-s0; a=s0-2*m; assert a==used,(name,q['mat'],a,used); used=s1+(2*m if caps else 0); S.append((a,m))
                assert used==n and q['F']==2*n,(name,q['mat'],used,n); O=[]
                for a,m in S:
                    f,k=P[a:a+m],P[a+m:a+2*m]; C=np.stack([np.stack([np.stack([f[:,0],f[:,3]],1),np.stack([k[:,1],k[:,2]],1)],1),np.stack([np.stack([f[:,1],f[:,2]],1),np.stack([k[:,0],k[:,3]],1)],1)],1)      # x: p,q  y: right, left  z: low, high
                    u0=q['U'].reshape(-1,4,2)[a:a+m,0,0]; col=q['C'].reshape(-1,4,4)[a:a+m,0]; l=np.linalg.norm(C[:,1,0,0,:2]-C[:,0,0,0,:2],axis=1); th=np.linalg.norm(C[:,0,1,0,:2]-C[:,0,0,0,:2],axis=1); h=np.minimum(C[:,0,0,1,2]-C[:,0,0,0,2],C[:,1,0,1,2]-C[:,1,0,0,2])
                    if not caps: kind=np.zeros(m,int)
                    else: post=(np.abs(l-th)<.02)&(l<.7); cope=h<.12; kind=np.where(post,2,np.where(cope|(q['mat']!='W_Plaster'),1,0))
                    kind=np.where((l<.03)|(h<.03),0,kind)
                    for kd,sk,fl,c_ in((0,'b' if caps else 'brl','frlktb',0.),(1,'b','rl',.015),(2,'b','',.015)):
                        j=np.flatnonzero(kind==kd)
                        if len(j): c=np.minimum(c_,.20*np.minimum(np.minimum(l,th),h))[j] if kd else np.zeros(len(j)); O.append(rounded(C[j],c,sk,fl,u0[j],col[j])); cnt[('plain','top','pillar')[kd]]+=len(j)
                o=np.cumsum([0]+[len(x[0]) for x in O]); F=np.concatenate([x[1]+o[i] for i,x in enumerate(O)]); T[1]+=len(F); out.append(dict(mat=q['mat'],P=np.concatenate([x[0] for x in O]),F=F,N=np.concatenate([x[2] for x in O]),UV=[np.concatenate([x[3] for x in O]),np.concatenate([x[4] for x in O])],C=np.concatenate([x[5] for x in O])))
            G.add(name,out)
        G.close(); say(b,cnt)
    return T[:2]
def signs(src,dst):
    """boards: the picture stays; round it a frame that stands out 10 mm, behind it a box with round back edges; posts with caps, big ones as steel frames"""
    G=Stream(dst+'signs.glb'); T=[0,0]
    for name,(S,Q) in read(src+'signs.glb'):
        n=len(S['P'])//4; f=S['P'].reshape(-1,4,3); PQ=Q['P'].reshape(-1,4,3); assert Q['mat']=='P_Paint'; bk=PQ[:n]; posts=PQ[5*n:]; T[0]+=S['F']+Q['F']; e=f[:,1]-f[:,0]; w=np.linalg.norm(e,axis=1); e/=w[:,None]; h=f[:,3,2]-f[:,0,2]; inn=bk[:,1]-f[:,0]; th=np.linalg.norm(inn,axis=1); inn/=th[:,None]; up=np.array([0,0,1.]); g=np.random.default_rng(77); out=-inn
        big=w>4.; fw=np.where(th<.05,.014,np.where(big,.05,.024)); fp=np.where(th<.05,.005,np.where(big,.02,.010)); c=np.minimum(.22*fw,.005); t=g.random(n); fc=np.where(t[:,None]<.45,[[.36,.37,.37,1.]],np.where(t[:,None]<.80,[[.06,.06,.065,1.]],[[.52,.52,.50,1.]])); bc=np.tile([.10,.10,.11,1.],(n,1)); P=[];N=[];F=[];C=[];U=[]; o=0
        # rings round the board: (step inwards from the outline, depth from the picture towards the wall, slope of the shading outwards/inwards/front)
        ring=lambda a,b:np.stack([f[:,0]+e*a[:,None]+up*a[:,None],f[:,1]-e*a[:,None]+up*a[:,None],f[:,2]-e*a[:,None]-up*a[:,None],f[:,3]+e*a[:,None]-up*a[:,None]],1)+inn[:,None]*b[:,None,None]
        sd=np.stack([np.tile(-up,(n,1)),e,np.tile(up,(n,1)),-e],1); z0=0*w; cb=np.minimum(.22*th,.008); R=[(z0+cb,th,'back',bc),(z0,th-cb,'side',bc),(z0,-fp+c,'side',bc),(z0,-fp+c,'side',fc),(c,-fp,'front',fc),(fw-c,-fp,'front',fc),(fw,-fp+c,'in',fc),(fw,z0,'in',fc)]
        V=[ring(a,b) for a,b,_,_ in R]; NN=dict(back=np.tile(inn[:,None],(1,4,1)),side=sd,front=np.tile(out[:,None],(1,4,1)))
        NN['in']=-sd
        for i,j in((0,1),(1,2),(3,4),(4,5),(5,6),(6,7)):
            for s in range(4):
                s2=(s+1)%4; q=np.stack([V[i][:,s],V[i][:,s2],V[j][:,s2],V[j][:,s]],1); na=NN[R[i][2]][:,s]; nb=NN[R[j][2]][:,s]; P.append(q.reshape(-1,3)); N.append(np.stack([na,na,nb,nb],1).reshape(-1,3)); C.append(np.repeat(R[j][3],4,0)); L=np.linalg.norm(q[:,1]-q[:,0],axis=1); W=np.linalg.norm(q[:,3]-q[:,0],axis=1); U.append(np.stack([np.stack([z0,z0],1),np.stack([L,z0],1),np.stack([L,W],1),np.stack([z0,W],1)],1).reshape(-1,2))
        q=V[0]; P.append(q.reshape(-1,3)); N.append(np.repeat(inn,4,0)); C.append(np.repeat(bc,4,0)); U.append(np.stack([np.stack([z0,z0],1),np.stack([w,z0],1),np.stack([w,h],1),np.stack([z0,h],1)],1).reshape(-1,2)); P=np.concatenate(P); N=np.concatenate(N); C=np.concatenate(C); U=np.concatenate(U); F=(np.arange(len(P)//4)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3); fl=(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])*N[F].sum(1)).sum(1)<0; F[fl]=F[fl][:,::-1]
        # posts: 2 per board with posts, 4 quads each: first all left posts side by side ...
        k=len(posts)//8
        if k:
            m=MB(1); pq=posts.reshape(8,k,4,3)
            for i in range(k):
                for s in(0,1):
                    q=pq[4*s:4*s+4,i]; a=q[:,0].mean(0); zt=float(q[0,2,2]); zb=float(a[2]); x=(q[0,1]-q[0,0])/np.linalg.norm(q[0,1]-q[0,0]); y=np.array([-x[1],x[0],0]); bd=np.abs(((f[:,0]+f[:,1])/2-a)[:,:2]).sum(1).argmin(); a=a+inn[bd]*(th[bd]/2+(.129 if big[bd] else .031)); M=np.stack([x,y,up,[a[0],a[1],zb]],1); cl=[.25,.25,.25,1]; H=zt-zb-.01                                  # behind the picture (they stood in it)
                    if big[bd]:                                                        # tall hoarding: girders with foot plate, stay behind
                        rr=.075; m.boxes('P_Paint',[(-rr,rr,-rr*.9,-rr*.9+.012,0,H),(-rr,rr,rr*.9-.012,rr*.9,0,H),(-.006,.006,-rr*.9+.012,rr*.9-.012,0,H)],col=cl,M=M,r=.0025); m.boxes('P_Paint',[(-.20,.20,-.20,.20,.30,.32)],col=cl,M=M,r=.004); bdir=1 if ((M[:,:3].T@inn[bd])[1])>0 else -1; q0=np.array([0,bdir*rr*.9,H*.62]); q1=np.array([0,bdir*(rr*.9+min(1.6,H*.28)),.25]); m.cyl('P_Paint',M[:,:3]@q0+M[:,3],M[:,:3]@q1+M[:,3],.045,12,False,col=cl)
                    else: m.boxes('P_Paint',[(-.03,.03,-.03,.03,0,H)],col=cl,M=M,r=.006,flat='b')
                if big[bd]:                                                            # rails behind the picture
                    b0,h0,w0=bd,h[bd],w[bd]; M=np.stack([e[b0],inn[b0],up,f[b0,0]+inn[b0]*th[b0]],1); m.boxes('P_Paint',[(.05,w0-.05,.0,.06,h0*v-.03,h0*v+.03) for v in(.08,.36,.64,.92)],col=cl,M=M,r=.003); m.boxes('P_Paint',[(w0*v-.025,w0*v+.025,.0,.05,.05,h0-.05) for v in np.linspace(.04,.96,max(3,int(w0/1.5)))],col=cl,M=M,r=.003)
            for p_,f_,uv,u1,c_,n_ in m.d['P_Paint']: F=np.concatenate([F,f_+len(P)]); P=np.concatenate([P,p_]); N=np.concatenate([N,n_]); C=np.concatenate([C,c_]); U=np.concatenate([U,uv])
        fF=(np.arange(n)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3); G.add(name,[dict(mat=S['mat'],P=S['P'],F=fF,N=S['N'],UV=[S['U']],C=S['C']),dict(mat='P_Paint',P=P,F=F,N=N,UV=[U],C=C)]); T[1]+=len(F)+len(fF)
    G.close(); say('signs',T); return T
if __name__=='__main__':
    O=dict(a.split('=',1) for a in sys.argv[2:] if '=' in a); s,d=O.get('src',OUT+'glb/'),O.get('dst',OUT+'glb/')
    if 'walls' in sys.argv: print('walls triangles before, after',walls(s,d,O['only'].split(',') if 'only' in O else None))
    if 'signs' in sys.argv: print('signs triangles before, after',signs(s,d))
