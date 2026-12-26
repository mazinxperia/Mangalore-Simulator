"""100STYLE motion capture (Mason, Starke, Komura 2022, CC BY 4.0) -> MetaHuman animation FBX: long loops of several real strides (nothing repeats every second), foot plants from a44_mocap.py.
blender -b --factory-startup -P a103_style.py -- target=mh_man job=NAME:Style:FW:strides[,NAME:Style:BW:4,...] [out=dir] [sheet=x.png clip=NAME]     kinds FW BW FR BR SL SR(side walk left, right) RL RR(side run) ID
Prints the true speed of each loop."""
import sys,os; D_=os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])).replace('\\','/')
_s=open(D_+'/a44_mocap.py',encoding='utf-8').read(); exec(_s[:_s.index('\nmain()')])
SRC=os.path.expanduser('~').replace('\\','/')+'/Documents/Mangalore simulator/Blender Models/assets/mocap/100STYLE/x/100STYLE/'; OUT=ARGS.get('out',P_+r'\mocap\out_style'); os.makedirs(OUT,exist_ok=True)
CUT={}
L_=open(SRC+'Frame_Cuts.csv').read().splitlines(); H_=L_[0].split(',')
for l in L_[1:]: q=l.split(','); CUT[q[0]]={h:int(v) for h,v in zip(H_[1:],q[1:]) if v.isdigit()}
NM=dict(root='Hips',lowerback='Chest',upperback='Chest2',thorax='Chest4',lowerneck='Neck',upperneck='Neck',head='Head'); [NM.update({x+a:S_+b}) for x,S_ in(('l','Left'),('r','Right')) for a,b in(('clavicle','Collar'),('humerus','Shoulder'),('radius','Elbow'),('wrist','Wrist'),('hand','Wrist'),('femur','Hip'),('tibia','Knee'),('foot','Ankle'))]
def bvh(style,kind):
    f=f'{SRC}{style}/{style}_{kind}.bvh'; t=open(f).read(); h,m=t.split('MOTION'); J=[];par={};off={};ch={};st=[]; cur=None
    for l in h.splitlines():
        q=l.split()
        if not q: continue
        if q[0] in('ROOT','JOINT'): cur=q[1]; J.append(cur); par[cur]=st[-1] if st else None; ends=False
        elif q[0]=='End': cur='END_'+st[-1]; par[cur]=st[-1]
        elif q[0]=='{': st.append(cur)
        elif q[0]=='}': st.pop()
        elif q[0]=='OFFSET': off[st[-1]]=np.array([float(v) for v in q[1:4]])/100.
        elif q[0]=='CHANNELS': ch[st[-1]]=q[2:]
    M=np.array([[float(v) for v in l.split()] for l in m.splitlines()[3:] if l.strip()]); c=CUT[style]; a,b=c.get(kind+'_START',0),c.get(kind+'_STOP',len(M)); M=M[a:min(b,len(M))]; n=len(M); G={};P0={};o=0
    for j in J:
        R=np.tile(np.eye(3),(n,1,1)); T=None
        for k in ch[j]:
            v=M[:,o]; o+=1
            if 'position' in k: T=np.zeros((n,3)) if T is None else T; T[:,'XYZ'.index(k[0])]=v/100.
            else: R=R@rot(k[0].lower(),v)
        p=par[j]; G[j]=R if p is None else G[p]@R; P0[j]=T if p is None else P0[p]+G[p]@off[j]
    up=lambda X:np.repeat(X,2,0) if False else X
    def dbl(X): Y=np.empty((2*n-1,)+X.shape[1:]); Y[::2]=X; Y[1::2]=(X[1:]+X[:-1])/2; return Y      # 60 -> 120 pictures a second, as the CMU files
    nx=dict(LeftCollar='LeftShoulder',LeftShoulder='LeftElbow',LeftElbow='LeftWrist',LeftWrist='END_LeftWrist',LeftHip='LeftKnee',LeftKnee='LeftAnkle',LeftAnkle='LeftToe'); nx.update({k.replace('Left','Right'):v.replace('Left','Right') for k,v in nx.items()}); nx.update(Hips='Chest',Chest='Chest2',Chest2='Chest3',Chest4='Neck',Neck='Head',Head='END_Head')
    d={};GG={};PP={}
    for k,j in NM.items():
        e=off.get(nx[j]); e=e if e is not None and np.linalg.norm(e)>1e-4 else (off[j] if np.linalg.norm(off[j])>1e-4 else np.array([0,1.,0])); d[k]=A@(e/np.linalg.norm(e)); g=ortho(dbl(G[j])); GG[k]=A@g@A.T; PP[k]=(dbl(P0[j]) if k=='root' else dbl(P0[j]+G[j]@e))@A.T
    return dict(n=2*n-1,G=GG,P=PP,d=d,leg=np.linalg.norm(off['LeftKnee'])+np.linalg.norm(off['LeftAnkle'])),off
def unyaw(D,pos,a):
    """turns every picture back by the angle a[i] (degrees) around the way walked so far"""
    n=len(pos); Y=np.array([rz(-q) for q in a]); D={k:np.einsum('nij,njk->nik',Y,v) for k,v in D.items()}; st=np.diff(pos,axis=0); st=np.einsum('nij,nj->ni',Y[:-1],st*[1,1,0]); p=np.zeros_like(pos); p[1:,:2]=np.cumsum(st,0)[:,:2]; p[:,2]=pos[:,2]; return D,p
def loop(man,style,kind,K,N=9):
    side=kind in('SL','SR','RL','RR'); fk_=dict(SL='SW',SR='SW',RL='SR',RR='SR').get(kind,kind); c,_=bvh(style,fk_); c=smoothed(c,1.2); idx=np.arange(0,c['n'],120//FPS); D,pos=retarget(man,c,idx); n=len(pos); f=D['pelvis']@FWD; fy=np.degrees(np.unwrap(np.arctan2(f[:,0],-f[:,1]))); fy=smooth(fy[:,None],FPS*.45)[:,0]
    D,pos=unyaw(D,pos,fy-0.); v=np.gradient(pos[:,:2],axis=0)*FPS; vs=smooth(v,FPS*.35); sp=np.linalg.norm(vs,axis=1); want=dict(FW=(0,-1),FR=(0,-1),BW=(0,1),BR=(0,1),SL=(1,0),RL=(1,0),SR=(-1,0),RR=(-1,0))[kind]; along=vs@np.array(want); ok=(along>.80*sp)&(sp>(.08 if style=='Old' else .25))
    foot={x:np.array([fk(man,{k:D[k][i] for k in ('pelvis',*LEGB)},pos[i],LEGB)['foot_'+x] for i in range(n)]) for x in 'lr'}; rel=(foot['l'][:,:2]-pos[:,:2])@np.array(want); rel=smooth(rel[:,None],1.)[:,0]; hs=[i for i in range(3,n-3) if rel[i]==rel[i-3:i+4].max() and rel[i]>rel.mean()+.4*rel.std()]; hs=[h for k,h in enumerate(hs) if k==0 or h-hs[k-1]>int(.35*FPS)]
    dk=np.gradient(fy)*FPS; V=pose_vec(D,pos); best=None
    for k in range(len(hs)-K):
        a,b=hs[k],hs[k+K]
        if a<N+1 or not ok[a:b].all(): continue
        per=np.diff(hs[k:k+K+1])
        if per.max()>1.35*per.min(): continue
        sc=np.linalg.norm(V[a]-V[b])+.6*np.linalg.norm((V[a+1]-V[a])-(V[b]-V[b-1]))+.035*np.abs(dk[a:b]).mean()+3.*abs(pos[a,2]-pos[b,2])+1.2*sp[a:b].std()/sp[a:b].mean()
        if best is None or sc<best[0]: best=(sc,a,b-a)
    if best is None: raise RuntimeError(f'no straight stretch in {style} {kind}: {len(hs)} steps, ok {ok.mean():.2f}')
    sc,a,per=best; step=pos[a+per]-pos[a]; step[2]=0; vel=step/per; ang=math.degrees(math.atan2(vel[0],-vel[1])); flat=pos-np.outer(np.arange(n)-a,vel); flat[:,:2]-=flat[a:a+per,:2].mean(0); D2,pp=crossfade_loop(D,flat,a,per,N); speed=float(np.linalg.norm(vel)*FPS); dirv=np.array([*want,0.]); base=dict(FW=0,FR=0,BW=180,BR=180,SL=90,RL=90,SR=-90,RR=-90)[kind]; turn=(ang-base+180)%360-180; D2,pp=turn_world(D2,pp,-turn)
    print('LOOP',style,kind,'strides',K,'seconds %.2f'%(per/FPS),'speed %.2f m/s'%speed,'score %.2f'%sc,'turned %.1f'%turn,flush=True); return dict(D=D2,pos=pp,travel=np.outer(np.arange(per+1),dirv*speed/FPS),cyc=True,speed=speed,src=f'100STYLE {style} {kind}')
def still(man,style,sec=11.,N=30):
    c,_=bvh(style,'ID'); c=smoothed(c,1.5); idx=np.arange(0,c['n'],120//FPS); D,pos=retarget(man,c,idx); f=D['pelvis']@FWD; y=np.degrees(np.arctan2(f[:,0],-f[:,1])).mean(); D,pos=turn_world(D,pos,-y); n=len(pos); per=min(int(sec*FPS),n-N-2); V=pose_vec(D,pos); a=min(range(N,n-per),key=lambda a:np.linalg.norm(V[a]-V[a+per])); p2=pos.copy(); p2[:,:2]-=pos[a:a+per,:2].mean(0); D2,pp=crossfade_loop(D,p2,a,per,N); print('STILL',style,'seconds',per/FPS,flush=True); return dict(D=D2,pos=pp,travel=np.zeros((per+1,3)),cyc=True,speed=0.,src=f'100STYLE {style} ID')
def axrot(ax,deg):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); a=math.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def hold(man,c):
    """right hand holds a stick upright before the shoulder (umbrella): elbow at the side, forearm up, fingers closed round the stick. Prints the stick in the axes of the hand bone."""
    u_=lambda v:np.asarray(v,float)/np.linalg.norm(v); D=c['D']; H=man.h; S,E_,W_=H['upperarm_r'],H['lowerarm_r'],H['hand_r']; sx=np.sign(W_[0]); e1,e2=E_-S,W_-E_; L1,L2=np.linalg.norm(e1),np.linalg.norm(e2); T=S+np.array([-sx*.035,-.285,-.055]); d=T-S; dl=np.linalg.norm(d); d/=dl; a=(L1**2-L2**2+dl**2)/(2*dl); hh=math.sqrt(max(L1**2-a*a,1e-6)); p=np.array([sx*.30,.10,-1.]); p=u_(p-p.dot(d)*d); E2=S+d*a+p*hh; h0=u_(np.cross(e1,e2)); h1=u_(np.cross(E2-S,T-E2)); fr=lambda v,h:np.stack([u_(v),h,np.cross(u_(v),h)],1); RU=fr(E2-S,h1)@fr(e1,h0).T; RL=fr(T-E2,h1)@fr(e2,h0).T
    fw=u_(H['middle_01_r']-W_); ac=H['index_01_r']-H['pinky_01_r']; ac=u_(ac-ac.dot(fw)*fw); pn=np.cross(fw,ac); pn*=1 if pn[0]*-sx>0 else -1; g=RL@ac; up=np.array([0,-.10,1.]); up=u_(up); g*=1 if g[2]>0 else -1; ang=math.degrees(math.acos(np.clip(g@up,-1,1))); RH=(axrot(np.cross(g,up),min(ang,48.)) if ang>1 else np.eye(3))@RL; print('HOLD forearm to stick turn %.0f deg'%ang,'elbow',(E2-S).round(3),'hand',(T-S).round(3)); n=len(c['pos']); Q=D['spine_05'][:n]
    json.dump(dict(stick=(RH.T@up).tolist(),grip=((H['middle_01_r']-W_)/2+pn*.022).tolist()),open(P_+'/mocap/umbrella_hold.json','w'))      # in the rest pose, from the hand bone (Blender axes): u114_umbrella_hand.py
    D['clavicle_r']=Q.copy(); D['upperarm_r']=Q@RU; D['lowerarm_r']=Q@RL; D['hand_r']=Q@RH; bx=np.cross(fw,pn)
    for b in list(D):
        if not b.endswith('_r') or b.split('_')[0] not in('index','middle','ring','pinky','thumb'): continue
        k=b.split('_')[1]; i=0 if 'meta' in k else int(k) if k.isdigit() else 0
        if b.startswith('thumb'): t=u_(H['thumb_02_r']-H['thumb_01_r']); D[b]=Q@RH@axrot(np.cross(t,pn),(0,16,38,62)[i])
        else: D[b]=Q@RH@axrot(bx,(0,58,132,172)[i])
    for b in D:      # twist bones go with their arm
        if b.endswith('_r') and 'twist' in b: D[b]=(D['upperarm_r'] if b.startswith('upper') else D['lowerarm_r']).copy()
    return c
man=Man(import_skel()); man.axes=file_axes(SKEL)
if CFG['relax']: man.skin=skin_points(man)
info=[]
for j in ARGS['job'].split(','):
    nm,style,kind,K=j.split(':'); run=kind in('FR','BR','RL','RR'); sp=style in('OnPhoneLeft','OnPhoneRight','HandsInPockets','RaisedRightArm','RaisedLeftArm','ArmsFolded','ArmsBehindBack','WalkingStickRight','ShieldedLeft')
    try:
        c=still(man,style,float(K)) if kind=='ID' else loop(man,style,kind,int(K)); rl=CFG['relax']; CFG['relax']=rl and not sp; c=finish(man,c,.15 if kind=='ID' else 1.6 if run else .50,arms=not sp,head=style not in('Old','BentForward','Depressed','LookUp'),hands=True,running=run); CFG['relax']=rl; c=hold(man,c) if 'Umbrella' in nm else c; fr=write_action(man,c,nm); export(man,nm,fr); info.append(dict(name='AN_'+nm,seconds=round((fr-1)/FPS,3),speed=round(c['speed'],3),kind=kind,style=style)); print('CLIP',nm,info[-1]['seconds'],info[-1]['speed'],measure(man,c),flush=True)
        if ARGS.get('clip')==nm: sheet(man,c,ARGS['sheet'])
    except Exception as e: print('FAILED',j,repr(e)[:300],flush=True)
p=os.path.join(OUT,'clips_'+info[0]['name']+'.json') if info else None; p and json.dump(info,open(p,'w'),indent=1)
