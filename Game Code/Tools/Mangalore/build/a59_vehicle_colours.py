"""the vehicle copies get the new models (a57_new_cars.py) and a paint colour each, like the parking places of an Indian town: much white and silver. Safe to run again (the first lists are kept in inst/veh_first/). args: pylib [name=other_model:share ...]"""
import sys,json,os,shutil; sys.path[:0]=[sys.argv[1],'.']
import numpy as np
from mlib import *
D=OUT+'inst/'; B=D+'veh_first/'; os.makedirs(B,exist_ok=True); J=json.load(open(D+'index.json')); rg=np.random.default_rng(77)
if not os.path.exists(B+'index.json'): json.dump(J['Vehicles'],open(B+'index.json','w')); [shutil.copy(D+q['file']+'.bin',B) for q in J['Vehicles']]
FIRST=json.load(open(B+'index.json')); VZ=dict(auto_black=.10,alto=.04,audi=.08,duster=.14,honda_city=.02,landcruiser=.05,nano=.07,swift=.09,vespa=.01,bike_rx=.02)
W,SI,GY,BK,RD,BL,BR,GO,GN,YE,CR,LB=(.74,.74,.72),(.42,.43,.44),(.12,.125,.13),(.010,.010,.011),(.30,.010,.012),(.012,.045,.19),(.13,.070,.040),(.36,.29,.19),(.012,.10,.045),(.62,.36,.02),(.62,.56,.42),(.10,.26,.42)
MODEL=dict(auto_black='auto'); MIX=dict(auto=[((.014,.115,.062),80),((.020,.135,.090),20)],auto_black=[((.010,.010,.011),85),((.016,.015,.014),15)],swift=[(W,30),(SI,14),(GY,12),(RD,20),(BL,14),(BK,4),(BR,3),(GO,3)],alto=[(W,40),(SI,22),(GY,10),(RD,12),(BL,8),(GO,4),(GN,4)],honda_city=[(W,38),(SI,20),(GY,12),(BK,10),(RD,8),(BR,8),(BL,4)],duster=[(W,34),(SI,18),(GY,14),(BR,16),(BK,8),(RD,6),(BL,4)],nano=[(YE,18),(SI,22),(W,22),(RD,16),(LB,12),(GO,10)],landcruiser=[(W,52),(BK,20),(SI,14),(GO,8),(GY,6)],audi=[(W,40),(BK,24),(GY,16),(BL,12),(RD,8)],mini_truck=[(W,58),(BL,12),(RD,10),(SI,10),(CR,10)],bus=[(W,34),(LB,16),(BL,16),(RD,14),(GN,8),(CR,12)],vespa=[(W,24),(GY,16),(RD,16),(BL,14),(BK,14),(SI,10),(LB,6)],bike_red=[(BK,40),(RD,28),(BL,20),(GY,12)],bike_rx=[(BK,46),(RD,30),(BL,12),(GN,12)])
DROP=np.array(json.load(open(OUT+'veh_drop.json'))) if os.path.exists(OUT+'veh_drop.json') else np.zeros((0,2))      # vehicles in which a person would stand
_g=np.fromfile(B+'veh_bike_gd.bin','<f4').reshape(-1,10); _r=np.random.default_rng(5).random(len(_g)); SWAP=dict(bike_rx=_g[_r<.32],bike_red=_g[(_r>=.32)&(_r<.60)]); KEEP=_g[_r>=.60]      # the scanned motorbike looks soft from near: six of ten become the two better models
G=[]; tot={}
for q in FIRST:
    k=q['file'][4:]; q=dict(q)
    if k in MIX and os.path.exists(OUT+f'glb/car_{MODEL.get(k,k)}.glb'):
        A=np.fromfile(B+q['file']+'.bin','<f4').reshape(-1,10+q['cd'])[:,:10]; A=np.concatenate([A,SWAP[k]+np.array([0,0,VZ.get(k,0.)*100]+[0]*7,'f4')]) if k in SWAP else A; A=A[(np.hypot(A[:,None,0]/100-DROP[None,:,0],-A[:,None,1]/100-DROP[None,:,1])>2.7).all(1)] if len(DROP) else A; A=A.copy(); A[:,2]-=VZ.get(k,0.)*100; C=np.array([c for c,_ in MIX[k]]); p=np.array([w for _,w in MIX[k]],float); c=C[rg.choice(len(C),len(A),p=p/p.sum())]*rg.uniform(.88,1.08,(len(A),1))
        np.c_[A,c].astype('<f4').tofile(D+q['file']+'.bin'); bike='bike' in k or k=='vespa'; q.update(mesh='Cars/SM_Car_'+MODEL.get(k,k),cd=3,n=len(A),far=max(q['far'],200 if bike else 420))
    if k=='bike_gd': KEEP.astype('<f4').tofile(D+q['file']+'.bin'); q['n']=len(KEEP)
    G.append(q); tot[k]=q['n']
J=json.load(open(D+'index.json')); J['Vehicles']=G; json.dump(J,open(D+'index.json','w')); print('vehicles',sum(tot.values()),tot)
