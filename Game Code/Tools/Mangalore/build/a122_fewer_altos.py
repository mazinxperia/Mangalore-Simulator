"""The small Alto model looks like a toy from near (wipers in the colour of the body, open bumper): four of five become Swift, Carry van or Duster, with new colours. Works on the lists of the city (v2_*) and of the home (hc_*); first lists are kept once as *.bin.alto. args: <pylib> [keep=.2]"""
import sys,os,re,shutil; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *
O=dict(a.split('=') for a in sys.argv[2:]); keep=float(O.get('keep','.2')); D=OUT+'inst/'; J=json.load(open(D+'index.json')); rg=np.random.default_rng(122); src=open(os.path.dirname(os.path.abspath(__file__))+'/a106_fleet.py',encoding='utf-8').read(); exec(src[src.index('W,SI,'):src.index('def rows')])
WAY=[('swift',.62),('carry',.26),('duster',.12)]
def L(p,k): return next((q for q in J[g] if q['file']==f'{p}{k}'),None)
for g,p in(('Vehicles','v2_'),('HomeCars','hc_')):
    a=L(p,'alto')
    if not a: print(g,'no alto'); continue
    G1,G2=('_glass','_glassfar') if p=='v2_' else ('_Glass','_GlassFar'); R=lambda q:np.fromfile(D+q['file']+'.bin','<f4').reshape(-1,10+q['cd'])
    def W_(q,X):
        f=D+q['file']+'.bin'
        if not os.path.exists(f+'.alto'): shutil.copy(f,f+'.alto')
        X.astype('<f4').tofile(f); q['n']=len(X)
    A=R(a); u=rg.random(len(A)); go=u>keep; to=rg.choice(len(WAY),len(A),p=[w for _,w in WAY]); st={}
    for i,(k,_) in enumerate(WAY):
        b=L(p,k)
        if b is None: go&=to!=i; continue
        X=A[go&(to==i)].copy(); c=np.array([v for v,_ in PAL[k]]); w=np.array([v for _,v in PAL[k]],float); X=np.c_[X[:,:10],c[rg.choice(len(c),len(X),p=w/w.sum())]*rg.uniform(.86,1.08,(len(X),1))]; st[k]=len(X); W_(b,np.r_[R(b),X[:,:10+b['cd']]])
        for s in(G1,G2):
            q=L(p,k+s)
            if q: W_(q,np.r_[R(q),X[:,:10]])
    W_(a,A[~go])
    for s in(G1,G2):
        q=L(p,'alto'+s)
        if q: W_(q,A[~go][:,:10])
    print(g,'altos',len(A),'left',int((~go).sum()),st)
json.dump(J,open(D+'index.json','w'),indent=0)
