"""Green direction boards before the big junctions (place, distance, arrow) and yellow street name boards. -> signs/roads.tsv, glb/roadsigns.glb"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from scipy.spatial import cKDTree; import re
rg=np.random.default_rng(91); q0=np.load(OUT+'road_samples.npz',allow_pickle=True); q={k:q0[k] for k in q0.files}; R0=np.load(OUT+'roads.npz',allow_pickle=True); R={k:R0[k] for k in R0.files}; Z=np.load(OUT+'ground.npy'); BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); CM=np.load(OUT+'compound.npy'); DR=np.load(OUT+'droad.npy').astype(np.float32)
PL=[(n,k,*ll2xy(np.array([lo,la]))) for n,k,la,lo in(('Pumpwell','ಪಂಪ್‌ವೆಲ್',12.8712,74.8640),('Kankanady','ಕಂಕನಾಡಿ',12.8655,74.8565),('Hampankatta','ಹಂಪನಕಟ್ಟೆ',12.8700,74.8420),('Kadri','ಕದ್ರಿ',12.8880,74.8570),('Nanthoor','ನಂತೂರು',12.8868,74.8660),('Padil','ಪಡೀಲ್',12.8735,74.8900),('Kulshekar','ಕುಲಶೇಖರ',12.8890,74.8860),('Maroli','ಮರೋಳಿ',12.8785,74.8790),('Bajal','ಬಜಾಲ್',12.8530,74.8800),('Jeppu','ಜೆಪ್ಪು',12.8510,74.8490),('Bunder','ಬಂದರು',12.8620,74.8330),('Urwa','ಉರ್ವ',12.8960,74.8380),('Bejai','ಬಿಜೈ',12.8870,74.8430),('Thokkottu','ತೊಕ್ಕೊಟ್ಟು',12.8220,74.8590),('Lalbagh','ಲಾಲ್‌ಬಾಗ್',12.8810,74.8420),('Balmatta','ಬಲ್ಮಠ',12.8725,74.8500),('Mangaladevi','ಮಂಗಳಾದೇವಿ',12.8490,74.8420))]+[('Udupi','ಉಡುಪಿ',-3500.,30000.),('Kasaragod','ಕಾಸರಗೋಡು',6000.,-32000.),('Bengaluru','ಬೆಂಗಳೂರು',42000.,1500.)]; PN=np.array([p[2:] for p in PL])
X,Y,I,off,SG,C=[R[k] for k in('X','Y','I','off','SG','C')]; last=np.zeros(len(I),bool); last[off[1:]-1]=True; e=np.flatnonzero(~last); a,b=I[e],I[e+1]; m=np.isin(C[SG[e]],[0,1,2,3]); nb={}
for i,j,s in zip(np.concatenate([a[m],b[m]]),np.concatenate([b[m],a[m]]),np.concatenate([SG[e][m]]*2)): nb.setdefault(int(i),[]).append((int(j),int(s)))
J=[k for k,v in nb.items() if len(v)>=3 and math.hypot(X[k],Y[k])<4900]; T=cKDTree(np.stack([X[J],Y[J]],1)); used=np.zeros(len(J),bool); CL=[]
for i in range(len(J)):
    if used[i]: continue
    g=T.query_ball_point((X[J[i]],Y[J[i]]),70.); g=[k for k in g if not used[k]]; used[g]=True; CL.append([J[k] for k in g])
say('big junctions',len(CL)); mn=np.isin(q['c'],[0,1,2,3])&~q['br']; mi=np.flatnonzero(mn); QT=cKDTree(np.stack([q['x'][mi],q['y'][mi]],1)); B=[]
def free(x,y): r,c=int((E-y)/ST),int((x+E)/ST); return 0<r<N and 0<c<N and not CM[r,c] and not BR[int((y+E)*2),int((x+E)*2)] and DR[r,c]>.35
for G in CL:
    cx,cy=np.mean([X[k] for k in G]),np.mean([Y[k] for k in G]); ring=mi[np.abs(np.hypot(q['x'][mi]-cx,q['y'][mi]-cy)-55)<1.2]; outs=[]
    for j in ring:                                                                 # ways out of the junction
        d=np.array([q['x'][j]-cx,q['y'][j]-cy]); d/=np.hypot(*d)
        if all(d@o[0]<.75 for o in outs): outs.append((d,j))
    if len(outs)<3: continue
    n=0
    for d,j in sorted(outs,key=lambda o:q['c'][o[1]]):
        if n>=2: break
        tr=-d; left=np.array([-tr[1],tr[0]]); nx=np.array([q['nx'][j],q['ny'][j]]); s=1 if nx@left>0 else -1; f=q['fL'][j] if s>0 else q['fR'][j]; o=q['hw'][j]+max(f,0)+1.; p=np.array([q['x'][j],q['y'][j]])+s*nx*o      # driver keeps left, board on the left
        if not free(*p): continue
        L=[]; seen=set()
        for d2,_ in outs:
            if d2@d>.7: continue
            v=PN-[cx,cy]; D=np.hypot(*v.T); cs=(v/D[:,None])@d2; ok=np.where((cs>.72)&(D>450),D*(1.6-cs*.6),1e9); k=int(ok.argmin())
            if ok[k]>1e8 or k in seen: continue
            seen.add(k); t=math.degrees(math.atan2(tr[0]*d2[1]-tr[1]*d2[0],tr@d2)); L.append((0 if abs(t)<38 else 1 if t>0 else 2,PL[k][0],PL[k][1],D[k]*1.18/1000))
        if len(L)<2: continue
        B.append((*p,math.atan2(-tr[1],-tr[0]),sorted(L)[:3])); n+=1                                       # board looks against the driver
say('direction boards',len(B)); NM=R['nm']; S_=[]; seen={}
for g in np.unique(q['seg'][(np.hypot(q['x'],q['y'])<4950)]):
    nm=str(NM[g]).strip()
    if not nm or re.search(r'[^\x20-\x7e]',nm) or len(nm)>34 or 'Highway' in nm or 'railway' in nm.lower(): continue
    k=np.flatnonzero(q['seg']==g)
    if len(k)<25: continue
    j=k[min(9,len(k)-1)]; 
    if any(math.hypot(q['x'][j]-x,q['y'][j]-y)<260 for x,y in seen.get(nm,[])): continue
    s=1 if rg.random()<.5 else -1; f=q['fL'][j] if s>0 else q['fR'][j]; o=q['hw'][j]+max(f,0)+.55; p=(q['x'][j]+s*q['nx'][j]*o,q['y'][j]+s*q['ny'][j]*o)
    if free(*p): seen.setdefault(nm,[]).append((q['x'][j],q['y'][j])); S_.append((*p,math.atan2(q['ny'][j]*s,q['nx'][j]*s)+math.pi/2+math.pi*0,nm))
names=sorted({s[3] for s in S_})[:256]; S_=[s for s in S_ if s[3] in set(names)]; say('street names',len(names),'boards',len(S_)); B=sorted(B,key=lambda b:math.hypot(b[0],b[1]))[:128]
open(OUT+'signs/roads.tsv','w',encoding='utf-8').write('\n'.join(['D\t'+'\t'.join(f'{a}|{n}|{k}|{d:.1f}' for a,n,k,d in b[3]) for b in B]+['S\t'+n for n in names]))
zat=lambda x,y:float(Z[int(round((E-y)/ST)),int(round((x+E)/ST))])
from street_shapes import road_boards_glb; ni={n:i for i,n in enumerate(names)}
road_boards_glb(OUT+'glb/roadsigns.glb',[(b[0],b[1],zat(b[0],b[1]),b[2],((i%8)/8+.0005,(i//8)/16+.0005,(i%8+1)/8-.0005,(i//8+1)/16-.0005)) for i,b in enumerate(B)],[(s[0],s[1],zat(s[0],s[1]),s[2],((ni[s[3]]%8)/8+.0005,(ni[s[3]]//8)/32+.0005,(ni[s[3]]%8+1)/8-.0005,(ni[s[3]]//8+1)/32-.0005)) for s in S_]); say('ALLDONE')
