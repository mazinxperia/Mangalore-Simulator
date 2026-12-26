"""Shop boards: real business names of the open map (Overture) at the nearest shop front, invented names on the other shops, hoardings, flex banners.
 -> signs/jobs.json (drawn by draw_signs.ps1), glb/signs.glb, glb/signs_gen_XX.glb"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates; import os,re
rg=np.random.default_rng(61); _p=np.load(OUT+'plan.npz'); P={k:_p[k] for k in _p.files}; M=json.load(open(OUT+'archetypes_meta.json')); Z=np.load(OUT+'ground.npy'); os.makedirs(OUT+'signs',exist_ok=True); 
def zat(x,y):
    r,c=(E-np.asarray(y,float))/ST,(np.asarray(x,float)+E)/ST; i,j=np.clip(r.astype(int),0,N-2),np.clip(c.astype(int),0,N-2); a,b=r-i,c-j; return (Z[i,j]*(1-b)+Z[i,j+1]*b)*(1-a)+(Z[i+1,j]*(1-b)+Z[i+1,j+1]*b)*a
SL=[]                                                                             # world places for boards: centre, along, out, width, height, z
for i in np.flatnonzero(np.isin(P['kind'],['shop','office'])&(P['arch']>=0)):
    B=M[str(P['arch'][i])]['boards']; c,s=math.cos(P['yaw'][i]),math.sin(P['yaw'][i]); sx,sy,sz=P['sx'][i],P['sy'][i],P['sz'][i]
    for b in B: x0,x1,y,z0,z1=b[:5]; u=(x0+x1)/2*sx; v=y*sy; SL.append((P['x'][i]+u*c-v*s,P['y'][i]+u*s+v*c,P['z'][i]+(z0+z1)/2*sz,P['yaw'][i],(x1-x0)*abs(sx),(z1-z0)*sz,1. if len(b)>5 else 0.,i))
SL=np.array(SL); big=SL[:,6]>0; say('places for boards',len(SL),'hoardings',big.sum())
KN=dict(pharmacy='ಮೆಡಿಕಲ್ಸ್',bakery='ಬೇಕರಿ',restaurant='ಹೋಟೆಲ್',cafe='ಕೆಫೆ',bank='ಬ್ಯಾಂಕ್',hospital='ಆಸ್ಪತ್ರೆ',clinic='ಕ್ಲಿನಿಕ್',school='ಶಾಲೆ',college='ಕಾಲೇಜು',temple='ದೇವಸ್ಥಾನ',church='ಚರ್ಚ್',mosque='ಮಸೀದಿ',market='ಸೂಪರ್ ಮಾರ್ಕೆಟ್',store='ಜನರಲ್ ಸ್ಟೋರ್ಸ್',cloth='ಟೆಕ್ಸ್‌ಟೈಲ್ಸ್',jewel='ಜ್ಯುವೆಲ್ಲರ್ಸ್',mobile='ಮೊಬೈಲ್ಸ್',electronic='ಎಲೆಕ್ಟ್ರಾನಿಕ್ಸ್',hardware='ಹಾರ್ಡ್‌ವೇರ್',beauty='ಬ್ಯೂಟಿ ಪಾರ್ಲರ್',gym='ಜಿಮ್',petrol='ಪೆಟ್ರೋಲ್ ಪಂಪ್',lodge='ಲಾಡ್ಜ್',travel='ಟ್ರಾವೆಲ್ಸ್',garage='ಗ್ಯಾರೇಜ್',estate='ರಿಯಲ್ ಎಸ್ಟೇಟ್',furniture='ಫರ್ನಿಚರ್',book='ಪುಸ್ತಕ ಮಳಿಗೆ',print='ಪ್ರಿಂಟರ್ಸ್',studio='ಸ್ಟುಡಿಯೋ',juice='ಜ್ಯೂಸ್ ಸೆಂಟರ್',atm='ಎಟಿಎಂ',city='ಮಂಗಳೂರು')
def kn(cat,nm):
    t=(nm+' '+cat).lower()
    for k,w in((('pharmac','medical','drug'),'pharmacy'),(('baker','cake','sweets'),'bakery'),(('juice','ice cream','smoothie'),'juice'),(('cafe','coffee','tea '),'cafe'),(('lodg','resort','guest'),'lodge'),(('restaurant','eatery','hotel','food'),'restaurant'),(('atm',),'atm'),(('bank','credit','finan'),'bank'),(('hospital',),'hospital'),(('clinic','dental','dr.','doctor','diagnost','health','eye care'),'clinic'),(('school','kindergarten','preschool'),'school'),(('college','universit','institute'),'college'),(('hindu','temple'),'temple'),(('christian','church'),'church'),(('muslim','masjid','mosque'),'mosque'),(('supermarket','mart','grocery'),'market'),(('jewel','gold'),'jewel'),(('mobile','phone'),'mobile'),(('electronic','computer'),'electronic'),(('hardware','home_and_garden','paint','tiles','sanitary'),'hardware'),(('beauty','salon','spa','hair'),'beauty'),(('gym','fitness'),'gym'),(('petrol','gas_station','fuel'),'petrol'),(('travel','tour'),'travel'),(('auto','garage','vehicle','tyre','motor'),'garage'),(('real_estate','builder','propert'),'estate'),(('furnitur',),'furniture'),(('book','stationer'),'book'),(('print','xerox'),'print'),(('photo','studio'),'studio'),(('fashion','textile','apparel','cloth','saree','garment'),'cloth'),(('shopping','store','retail'),'store')):
        if any(q in t for q in k): return KN[w]
    return KN['city']
SK=[('#B3141C','#FFFFFF','#FFE14A'),('#0E3E92','#FFFFFF','#FFE14A'),('#F2C318','#B3141C','#1A1A1A'),('#0B6E3B','#FFFFFF','#FFE14A'),('#F4F2EC','#B3141C','#0E3E92'),('#F4F2EC','#0E3E92','#B3141C'),('#17171A','#F0C24A','#FFFFFF'),('#6A1B6E','#FFFFFF','#FFD84A'),('#E2611C','#FFFFFF','#FFF3B0'),('#0B7F8E','#FFFFFF','#FFE14A'),('#F4F2EC','#17171A','#B3141C'),('#7A1420','#F5D27A','#FFFFFF')]
bad=re.compile(r'[^\x20-\x7e]'); R=pq('place','select names.primary,basic_category,(bbox.xmin+bbox.xmax)/2,(bbox.ymin+bbox.ymax)/2,confidence,taxonomy."primary" from $T where confidence>.35 order by confidence desc'); Q=[];seen=set()
for nm,cat,lo,la,cf,tx in R:
    if not nm: continue
    nm=re.sub(r'\s+',' ',nm.replace('–','-').replace('’',"'").split('|')[0].split(' - ')[0].strip()); nm=re.sub(r'\+?\d[\d\s-]{7,}','',nm).strip(' ,-')
    if bad.search(nm) or not 3<=len(nm)<=44: continue
    x,y=ll2xy(np.array([lo,la])); key=(nm.lower(),round(x/60),round(y/60))
    if key in seen or max(abs(x),abs(y))>5050 or (cat or '') in('beach','park','historic_site') or 'gas_station' in (cat or ''): continue
    seen.add(key); Q.append((x,y,nm,cat or '',tx or ''))
say('usable names',len(Q)); XY=np.array([q[:2] for q in Q]); sm=np.flatnonzero(~big); T=cKDTree(SL[sm,:2]); used=np.zeros(len(SL),bool); asg={}
for i,(x,y,nm,cat,tx) in enumerate(Q):
    d,j=T.query((x,y),k=12,distance_upper_bound=45.)
    for dd,jj in zip(d,j):
        if np.isfinite(dd) and not used[sm[jj]]: used[sm[jj]]=True; asg[sm[jj]]=i; break
_u=set(asg.values()); left=[i for i in range(len(Q)) if i not in _u]; say('names on shop fronts',len(asg),'others',len(left))
# the others get a board on two posts at the road
RD=Roads(); DRg=np.load(OUT+'droad.npy').astype(np.float32); dre=lambda X,Y:float(DRg[int(round((E-Y)/ST)),int(round((X+E)/ST))]); CMm=np.load(OUT+'compound.npy'); BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); d,ii=RD.T.query(XY[left],distance_upper_bound=45.); st=[]
for i,dd,j in zip(left,d,ii):
    if not np.isfinite(dd): continue
    x,y=Q[i][:2]; s=np.sign((x-RD.x[j])*RD.nx[j]+(y-RD.y[j])*RD.ny[j]) or 1; o=RD.hw[j]+1.15; X,Y=RD.x[j]+s*RD.nx[j]*o,RD.y[j]+s*RD.ny[j]*o; r,c=int((E-Y)/ST),int((X+E)/ST)
    if CMm[r,c] or BR[int((Y+E)*2),int((X+E)*2)] or dre(X,Y)<.5: continue
    if any((X-a)**2+(Y-b)**2<25 for a,b,*_ in st[-60:]): continue
    st.append((X,Y,math.atan2(RD.ty[j],RD.tx[j])+(math.pi/2 if rg.random()<.5 else -math.pi/2),i))
say('boards on posts',len(st))
# ---------------------------------------------------------------- pages of 256 boards, neighbours together
def job(nm,cat,sk=None): k=int(rg.integers(len(SK))) if sk is None else sk; return dict(t=nm,k=kn(cat,nm),bg=SK[k][0],fg=SK[k][1],ac=SK[k][2],st=int(rg.integers(5)))
ALL=[('s',j,i) for j,i in asg.items()]+[('p',k,q[3]) for k,q in enumerate(st)]; pos=np.array([SL[a,:2] if t=='s' else st[a][:2] for t,a,_ in ALL]); cell=(pos+5200)//650; o=np.lexsort((pos[:,0],np.where(cell[:,1]%2==0,cell[:,0],-cell[:,0]),cell[:,1])); ALL=[ALL[i] for i in o]; J=[]; pages=[]
pre=[('Sri Durga','ಶ್ರೀ ದುರ್ಗಾ'),('Sri Ganesh','ಶ್ರೀ ಗಣೇಶ್'),('New City','ನ್ಯೂ ಸಿಟಿ'),('Royal','ರಾಯಲ್'),('Modern','ಮಾಡರ್ನ್'),('Star','ಸ್ಟಾರ್'),('Coastal','ಕೋಸ್ಟಲ್'),('Mahalakshmi','ಮಹಾಲಕ್ಷ್ಮಿ'),('Annapoorna','ಅನ್ನಪೂರ್ಣ'),('Sagar','ಸಾಗರ್'),('Lakshmi','ಲಕ್ಷ್ಮಿ'),('Kaveri','ಕಾವೇರಿ'),('Tulunadu','ತುಳುನಾಡು'),('National','ನ್ಯಾಷನಲ್'),('Rose','ರೋಸ್'),('Classic','ಕ್ಲಾಸಿಕ್')]
suf=[('Stores','ಸ್ಟೋರ್ಸ್'),('Bakery','ಬೇಕರಿ'),('Medicals','ಮೆಡಿಕಲ್ಸ್'),('Mobiles','ಮೊಬೈಲ್ಸ್'),('Textiles','ಟೆಕ್ಸ್‌ಟೈಲ್ಸ್'),('Hotel','ಹೋಟೆಲ್'),('Electricals','ಎಲೆಕ್ಟ್ರಿಕಲ್ಸ್'),('Hardware','ಹಾರ್ಡ್‌ವೇರ್'),('Tailors','ಟೈಲರ್ಸ್'),('Studio','ಸ್ಟುಡಿಯೋ'),('Juice Centre','ಜ್ಯೂಸ್ ಸೆಂಟರ್'),('Furniture','ಫರ್ನಿಚರ್'),('Saloon','ಸಲೂನ್'),('Super Market','ಸೂಪರ್ ಮಾರ್ಕೆಟ್'),('Cycle Works','ಸೈಕಲ್ ವರ್ಕ್ಸ್'),('Fancy','ಫ್ಯಾನ್ಸಿ')]
gen=[dict(t=f'{a[0]} {b[0]}',k=f'{a[1]} {b[1]}',bg=SK[q][0],fg=SK[q][1],ac=SK[q][2],st=int(rg.integers(5))) for a in pre for b in suf for q in [int(rg.integers(len(SK)))]]; G=[]
for p in range(0,len(ALL),256): pages.append([job(Q[i][2],Q[i][3]+' '+Q[i][4]) for _,_,i in ALL[p:p+256]])
GEN=len(pages); pages.append(gen[:256])
AD=['Coastal Silks|Festival Offer 50%','Tulunadu Homes|2 and 3 BHK Flats','Sagar Gold|New Showroom Open','Monsoon Tyres|Drive Safe','Netravati Rice|Taste of Home','Royal Tiles|Floors for Life','Star Cement|Strong Like Laterite','Green Coconut|Pure Coconut Oil','City Eye Clinic|Free Checkup Camp','Canara Coffee|Good Morning Mangaluru','Panambur Paints|Colours That Last','Kaveri Pipes|No Leak No Worry','Rose Matrimony|Trusted Since 1998','Classic Suits|Wedding Season Sale','Lakshmi Loans|Quick Gold Loan','Modern School|Admissions Open']
FL=['ಗಣೇಶ ಚತುರ್ಥಿ|ಹಾರ್ದಿಕ ಶುಭಾಶಯಗಳು','ದೀಪಾವಳಿ|ಹಾರ್ದಿಕ ಶುಭಾಶಯಗಳು','ಸ್ವಾಗತ|ಸುಸ್ವಾಗತ','ಯಕ್ಷಗಾನ|ಇಂದು ರಾತ್ರಿ','ಕಂಬಳ|ಮಂಗಳೂರು','ಕ್ರಿಸ್ಮಸ್|ಹಾರ್ದಿಕ ಶುಭಾಶಯಗಳು','ಈದ್|ಹಾರ್ದಿಕ ಶುಭಾಶಯಗಳು','ದಸರಾ|ಹಾರ್ದಿಕ ಶುಭಾಶಯಗಳು']
json.dump(dict(pages=pages,ads=[dict(a=a.split('|')[0],b=a.split('|')[1],c=SK[i%len(SK)]) for i,a in enumerate(AD)],flex=[dict(a=a.split('|')[0],b=a.split('|')[1],c=SK[(i*5+2)%len(SK)]) for i,a in enumerate(FL)]),open(OUT+'signs/jobs.json','w',encoding='utf-8'),ensure_ascii=False); say('pages',len(pages))
# ---------------------------------------------------------------- boards as meshes
def boards(L):
    """L: x y z yaw w h thick u0 v0 u1 v1 lit posts"""
    A=np.array(L,float); x,y,z,yaw,w,h,th,u0,v0,u1,v1,lit,post=A.T; c,s=np.cos(yaw),np.sin(yaw); Pp=[];U=[];Cc=[];Mt=[]
    def quad(pts,uv,m,col): Pp.append(np.stack([np.stack([x+u*c-v*s,y+u*s+v*c,z+k],1) for u,v,k in pts],1)); U.append(uv); Cc.append(col); Mt.append(np.full(len(x),m))
    a,b=w/2,h/2; o=0*x; lc=np.stack([lit,o,o,o+1],1); quad([(-a,-th/2,-b),(a,-th/2,-b),(a,-th/2,b),(-a,-th/2,b)],np.stack([np.stack([u0,v1],1),np.stack([u1,v1],1),np.stack([u1,v0],1),np.stack([u0,v0],1)],1),0,lc); fr=np.tile([.10,.10,.11,1],(len(x),1)); zu=np.zeros((len(x),4,2))
    quad([(a,th/2,-b),(-a,th/2,-b),(-a,th/2,b),(a,th/2,b)],zu,1,fr); quad([(-a,-th/2,b),(a,-th/2,b),(a,th/2,b),(-a,th/2,b)],zu,1,fr); quad([(-a,th/2,-b),(a,th/2,-b),(a,-th/2,-b),(-a,-th/2,-b)],zu,1,fr); quad([(-a,th/2,-b),(-a,-th/2,-b),(-a,-th/2,b),(-a,th/2,b)],zu,1,fr); quad([(a,-th/2,-b),(a,th/2,-b),(a,th/2,b),(a,-th/2,b)],zu,1,fr)
    out={}
    for m in(0,1):
        P_=np.concatenate([p for p,q in zip(Pp,Mt) if q[0]==m]).reshape(-1,3); out[m]=dict(P=P_,UV=[np.concatenate([p for p,q in zip(U,Mt) if q[0]==m]).reshape(-1,2)],C=np.concatenate([np.repeat(p[:,None],4,1) for p,q in zip(Cc,Mt) if q[0]==m]).reshape(-1,4),F=(np.arange(len(P_)//4)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3))
    k=np.flatnonzero(post>0)
    if len(k):
        PP=[];CC=[]
        for sg in(-1,1):
            for q in range(4): r_=.03; e=[(-r_,-r_),(r_,-r_),(r_,r_),(-r_,r_)]; e0,e1=e[q],e[(q+1)%4]; f=lambda ee,t:np.stack([x[k]+(sg*a[k]*.8+ee[0])*c[k]-ee[1]*s[k],y[k]+(sg*a[k]*.8+ee[0])*s[k]+ee[1]*c[k],t],1); lo,hi=z[k]-b[k]-post[k]-.3,z[k]+b[k]; PP.append(np.stack([f(e0,lo),f(e1,lo),f(e1,hi),f(e0,hi)],1))
        P_=np.concatenate(PP).reshape(-1,3); o=out[1]; n0=len(o['P']); out[1]=dict(P=np.concatenate([o['P'],P_]),UV=[np.concatenate([o['UV'][0],np.zeros((len(P_),2))])],C=np.concatenate([o['C'],np.tile([.25,.25,.25,1],(len(P_),1))]),F=np.concatenate([o['F'],(np.arange(len(P_)//4)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3)+n0]))
    return out
cellUV=lambda k:((k%8)/8+.0004,(k//8)/32+.0008,(k%8+1)/8-.0004,(k//8+1)/32-.0008); GL=GLB()
for p in range(GEN):
    L=[]
    for k,(t,a,i) in enumerate(ALL[p*256:(p+1)*256]):
        if t=='s': x,y,z,yw,w,h=SL[a,:6]; h=min(h,w/3.1); L.append((x,y,z,yw,min(w,h*4.6),h,.12,*cellUV(k),rg.choice([0,.5,1.],p=[.45,.25,.3]),0))
        else: x,y,yw,_=st[a]; z=float(zat(np.array([x]),np.array([y]))[0]); w=2.3+.05*min(len(Q[i][2]),20); L.append((x,y,z+2.15+w/8,yw,w,w/4,.06,*cellUV(k),0.,2.1))
    o=boards(L); GL.add(f'SM_Sign_{p:02d}',[dict(mat=f'Sign_{p:02d}',**o[0]),dict(mat='P_Paint',**o[1])])
free=np.flatnonzero(~used&~big); free=free[rg.random(len(free))<.80]; L=[]
for a in free: x,y,z,yw,w,h=SL[a,:6]; h=min(h,w/3.1); L.append((x,y,z,yw,min(w,h*4.6),h,.12,*cellUV(int(rg.integers(256))),rg.choice([0,.5,1.],p=[.5,.25,.25]),0))
o=boards(L); GL.add('SM_Sign_Gen',[dict(mat=f'Sign_{GEN:02d}',**o[0]),dict(mat='P_Paint',**o[1])]); L=[]
for a in np.flatnonzero(big): x,y,z,yw,w,h=SL[a,:6]; k=int(rg.integers(16)); L.append((x,y,z,yw,w,h,.1,(k%4)/4,(k//4)/8,(k%4+1)/4,(k//4+1)/8,rg.choice([0.,.6]),0))
# big hoardings beside the main roads and flex banners on posts near junctions
_q=np.load(OUT+'road_samples.npz',allow_pickle=True); q={k:_q[k] for k in _q.files}; inb=(np.hypot(q['x'],q['y'])<4950)&~q['br']; pick=np.flatnonzero(np.isin(q['c'],[0,1,2])&inb&(rg.random(len(q['x']))<.0022))
def side(j,o): s=1 if rg.random()<.6 else -1; f=q['fL'][j] if s>0 else q['fR'][j]; o=q['hw'][j]+f+o; return q['x'][j]+s*q['nx'][j]*o,q['y'][j]+s*q['ny'][j]*o
def ok(X,Y,m): r,c=int((E-Y)/ST),int((X+E)/ST); return 0<r<N and 0<c<N and not CMm[r,c] and not BR[int((Y+E)*2),int((X+E)*2)] and dre(X,Y)>m*.75
nb=0
for j in pick:
    if q['opp'][j]: pass
    X,Y=side(j,2.6)
    if not ok(X,Y,1.6): continue
    k=int(rg.integers(16)); w=float(rg.choice([6.,7.5,9.])); yw=math.atan2(-q['nx'][j],q['ny'][j])+math.pi/2*(1 if rg.random()<.5 else -1)+rg.normal(0,.12); z=float(zat(np.array([X]),np.array([Y]))[0]); L.append((X,Y,z+5.4,yw,w,w*.42,.14,(k%4)/4,(k//4)/8,(k%4+1)/4,(k//4+1)/8,.4,5.4-w*.21)); nb+=1
nf=0
for j in np.flatnonzero(np.isin(q['c'],[1,2,3,4,5])&inb&(rg.random(len(q['x']))<.0016)):
    X,Y=side(j,.8)
    if not ok(X,Y,.4): continue
    k=int(rg.integers(8)); yw=math.atan2(-q['nx'][j],q['ny'][j])+math.pi/2*(1 if rg.random()<.5 else -1)+rg.normal(0,.3); z=float(zat(np.array([X]),np.array([Y]))[0]); w=float(rg.uniform(1.,1.5)); L.append((X,Y,z+.6+w*.9,yw,w,w*1.6,.03,k/8,.5,(k+1)/8,1.,0.,.6)); nf+=1
o=boards(L); GL.add('SM_Sign_Big',[dict(mat='Sign_Ads',**o[0]),dict(mat='P_Paint',**o[1])]); GL.save(OUT+'glb/signs.glb'); from a91_round_tiles import signs; print('frames round the boards',signs(OUT+'glb/',OUT+'glb/')); say('generic boards',len(free),'hoardings',nb+int(big.sum()),'banners',nf,'ALLDONE')
