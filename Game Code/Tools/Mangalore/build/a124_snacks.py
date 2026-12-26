"""Strips of snack packets at the shops with printed packets (surface Packet_Ads, 16 invented brands, every strip one brand, every shop other ones) -> glb/snack_strips.glb (mesh SM_D_Snacks, same place and size as before). args: <pylib>"""
import sys,os; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
s=open(os.path.dirname(os.path.abspath(__file__))+'/a42_street_details.py',encoding='utf-8').read(); __file__=os.path.abspath(__file__); exec(s[:s.index("m=new('RainPipe'")])
def packet(m,R,o,sd,strip):
    g=np.random.default_rng(sd); u=np.linspace(-1,1,9); v=np.array([-1.,-.86,-.80,-.62,-.32,0,.32,.62,.80,.86,1.]); nu,nv=len(u),len(v); cr=g.normal(0,.0016,(nv,nu)); dent=g.uniform(-.35,.35,2)
    for s_ in(-1,1):
        a,b=np.meshgrid(u,v); puff=np.where(np.abs(b)<.84,.021*(np.clip(1-a*a,0,1)**.55)*(np.clip(1-(b/.84)**2,0,1)**.5)*(1-.35*np.exp(-((a-dent[0])**2+(b-dent[1])**2)/.05)),.0007); P=np.stack([a*.058*(1-.045*(1-np.abs(b))),s_*(puff+.0008)+cr*(np.abs(b)<.75)*(np.abs(a)<.95),b*.072],-1).reshape(-1,3); i=(np.arange(nu-1)+np.arange(nv-1)[:,None]*nu).ravel(); F_=np.concatenate([np.stack([i,i+1,i+nu+1],1),np.stack([i,i+nu+1,i+nu],1)]); n=np.cross(P[F_[:,1]]-P[F_[:,0]],P[F_[:,2]]-P[F_[:,0]])
        if n[:,1].mean()*s_<0: F_=F_[:,::-1]; n=-n
        N_=np.zeros_like(P); [np.add.at(N_,F_[:,k],n) for k in range(3)]; N_/=np.linalg.norm(N_,axis=1)[:,None]+1e-12; ua=(a+1)/2 if s_<0 else 1-(a+1)/2; UV=np.stack([ua.ravel(),((1-b)/2).ravel()],1); RR=np.asarray(R)
        m.add('Packet_Ads',P@RR.T+np.asarray(o),F_,UV,np.full((len(P),2),strip+.5),np.ones((len(P),4)),N_@RR.T)
m=new('Snacks',1.1,.12,.9,70); g=np.random.default_rng(22); tube(m,'P_Galv',[(-.55,0,.87),(.55,0,.87)],.006,6,STEEL)
for i in range(7):
    x=-.48+i*.160; z=.86; tube(m,'P_Cable',[(x,0,.87),(x,0,.10)],.002,3,DARK,False); low=.10+g.random()*.28
    while z-.15>low: a=g.uniform(-.13,.13); Rz=np.asarray(rot('z',a*2.4))@np.asarray(rot('y',a)); packet(m,Rz,(x+g.uniform(-.010,.010),g.uniform(-.018,.008),z-.075),int(z*1e4)+i*77,i); z-=.128
G=GLB(); O=m.merged(); G.add('SM_D_Snacks',O); G.save(OUT+'glb/snack_strips.glb'); A=np.concatenate([q['P'] for q in O]); print(A.min(0).round(3),A.max(0).round(3),[(q['mat'],len(q['F'])) for q in O])
