"""The standing people get more ways to stand (phone at the ear, hands in the pockets, folded arms, hands behind the back) and know the rain: who stands under a roof stays, in the open more than half take an umbrella (own pose, group PeopleRain), the others are gone until it is dry (group PeopleDry). The people of the street life (sellers, customers) go into the same three groups.
-> inst/pm_*.bin, index groups People, PeopleDry, PeopleRain; first list kept as inst/people_first.json. args: <pylib>"""
import sys,os; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *; from a9_instances import index
D=OUT+'inst/'; rg=np.random.default_rng(113); J=json.load(open(D+'index.json')); K=D+'people_first.json'; K2=D+'people_streetlife.json'
if not os.path.exists(K): json.dump(J['People'],open(K,'w'))
SL=[q for q in J['StreetLife'] if q['mesh'].startswith('People/')]
if SL: json.dump(SL,open(K2,'w'))
SL=json.load(open(K2)); FIRST=json.load(open(K)); rows=lambda f:np.fromfile(D+f['file']+'.bin','<f4').reshape(-1,10+f['cd'])
BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); from scipy.ndimage import binary_dilation; RF=binary_dilation(BR,iterations=3); roof=lambda A:RF[np.clip(((-A[:,1]/100+E)*2).astype(int),0,RF.shape[0]-1),np.clip(((A[:,0]/100+E)*2).astype(int),0,RF.shape[1]-1)]      # up to 1.5 m before a wall: awning, porch, shop roof
STOPS=np.concatenate([rows(f)[:,:10] for f in J['Life'] if 'Bus_Stop' in f['mesh']]); SY=2*np.arctan2(STOPS[:,5],STOPS[:,6])      # the bus shelters have a roof too
def shelter(A):
    r=np.zeros(len(A),bool)
    for q,a in zip(STOPS,SY): d=(A[:,:2]-q[:2])/100; c,s_=np.cos(-a),np.sin(-a); r|=(np.abs(d[:,0]*c-d[:,1]*s_)<2.6)&(np.abs(d[:,0]*s_+d[:,1]*c)<1.25)&(np.abs(A[:,2]-q[2])<120)
    return r
WAIT=dict(P1=['stand','phonel','behind'],P2=['stand','phoner','pockets'],P3=['stand','behind'],P4=['stand','phonel','folded','pockets'],P5=['stand','folded','phoner'],P6=['stand','folded','phoner'],P7=['stand','folded'],P8=['stand','folded','phonel'])      # who waits for a bus stands, looks at the phone, folds the arms; only every fifth one talks
WAY=dict(P1_stand=dict(stand=40,phonel=30,behind=30),P2_stand=dict(stand=38,phoner=30,pockets=32),P3_stand=dict(stand=55,behind=36,old=9),P4_stand=dict(stand=24,phonel=26,pockets=30,folded=20),P5_stand=dict(stand=50,folded=32,phoner=18),P6_stand=dict(stand=40,folded=35,phoner=25),P7_stand=dict(stand=55,folded=45),P8_stand=dict(stand=38,folded=34,phonel=28))
UMB={'P1','P2','P3','P4','P6','P7','P8'}; G=dict(People={},PeopleDry={},PeopleRain={}); base=dict(coll=1,shadow=1,df=0,far=150,wind=45)
def put(g,name,A,far=150):
    if len(A): G[g].setdefault(name,[]).append(A)
st=len(FIRST) and Counter() if False else {}
import collections; st=collections.Counter()
for f in FIRST+SL:
    n=f['mesh'].split('SM_')[1]; A=rows(f).copy(); p=n[:2]; cd=A.shape[1]-10
    if cd<2: A=np.c_[A[:,:10],np.zeros((len(A),2-cd if cd else 2))]
    A=A[:,:12]; way=WAY.get(n); lab=np.array([n]*len(A),dtype='U12')
    if way: k=list(way); w=np.array([way[q] for q in k],float); lab=np.array([p+'_'+k[i] for i in rg.choice(len(k),len(A),p=w/w.sum())],dtype='U12')
    s=1+rg.normal(0,.018,len(A)); A[:,7:10]*=s[:,None]; SH=shelter(A); dry=roof(A)|SH; u=rg.random(len(A)); st['under a bus shelter']+=int(SH.sum())
    if not n.endswith('sit'):
        for q in np.nonzero(SH)[0]:
            if lab[q].endswith(('talk','talk2','hand')) and rg.random()<.8: lab[q]=p+'_'+rg.choice(WAIT[p])
    st['under a roof']+=int(dry.sum()); st['in the open']+=int((~dry).sum())
    for q in np.unique(lab): m=lab==q; put('People',q,A[m&dry]); put('PeopleDry',q,A[m&~dry])
    take=~dry&(u<.56); q=p if p in UMB else 'P1'      # the seller P5 has no umbrella pose
    if p in UMB: put('PeopleRain',p+'_umb',A[take]); st['umbrellas']+=int(take.sum())
from scipy.spatial import cKDTree      # nobody inside somebody else (street life came later than the first crowd)
K_=[(g,n,k) for g in('People','PeopleDry') for n in G[g] for k in range(len(G[g][n]))]; P_=np.concatenate([G[g][n][k][:,:3] for g,n,k in K_])/100; ow=np.repeat(np.arange(len(K_)),[len(G[g][n][k]) for g,n,k in K_]); ix=np.concatenate([np.arange(len(G[g][n][k])) for g,n,k in K_]); bad=sorted({b for a_,b in cKDTree(P_).query_pairs(.56)}); st['doubles out']=len(bad)
for i_,(g,n,k) in enumerate(K_): d_=[ix[b] for b in bad if ow[b]==i_]; G[g][n][k]=np.delete(G[g][n][k],d_,0) if d_ else G[g][n][k]
for g,X in G.items():
    L=[]
    for n,a in sorted(X.items()): B=np.concatenate(a).astype('<f4'); fn={'People':'pm_','PeopleDry':'pd_','PeopleRain':'pu_'}[g]+n; B.tofile(D+fn+'.bin'); L.append(dict(file=fn,mesh='People/SM_'+n,n=len(B),cd=2,**base))
    index(g,L)
J=json.load(open(D+'index.json')); J['StreetLife']=[q for q in J['StreetLife'] if not q['mesh'].startswith('People/')]; json.dump(J,open(D+'index.json','w'),indent=0); print(dict(st))
