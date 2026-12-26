"""Name boards of the bus shelters: the nearest area in Kannada and English -> bus_names.json (for draw_bus_names.ps1), glb/bus_sign.glb (mesh SM_Bus_Sign: two sheets on the front board), inst/bus_sign.bin in the group Life (custom data 0 = row of the picture). args: <pylib>"""
import sys,os,re; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *
src=open(os.path.dirname(os.path.abspath(__file__))+'/a18_roadsigns.py',encoding='utf-8').read(); L=next(l for l in src.splitlines() if l.startswith('PL=')); exec(L); D=OUT+'inst/'; J=json.load(open(D+'index.json')); f=next(q for q in J['Life'] if 'Bus_Stop' in q['mesh']); a=np.fromfile(D+f['file']+'.bin','<f4').reshape(-1,10+f.get('cd',0))[:,:10]
X=np.array([(p[2],p[3]) for p in PL]); d=np.hypot(a[:,0:1]/100-X[:,0],-a[:,1:2]/100-X[:,1]); near=d.argmin(1); used=[int(i) for i in np.bincount(near,minlength=len(PL)).argsort()[::-1] if (near==i).any()][:16]; row=np.array([used.index(i) if i in used else used.index(min(used,key=lambda q:np.hypot(*(X[q]-X[i])))) for i in near])
json.dump([dict(kn=PL[i][1],en=PL[i][0]) for i in used],open(os.path.dirname(os.path.abspath(__file__))+'/bus_names.json','w',encoding='utf-8'),ensure_ascii=False); print([(PL[i][0],int((row==k).sum())) for k,i in enumerate(used)])
G=GLB(); P=[];U=[]; y=-1.1795
for x0,x1,u0,u1 in((-1.9,-.55,0.,.375),(-.35,1.9,.375,1.)): P+=[(x0,y,2.56),(x1,y,2.56),(x1,y,2.74),(x0,y,2.74)]; U+=[(u0,1),(u1,1),(u1,0),(u0,0)]
G.add('SM_Bus_Sign',[dict(mat='Bus_Sign',P=np.array(P),F=np.array([[0,1,2],[0,2,3],[4,5,6],[4,6,7]]),N=np.tile([0,-1.,0],(8,1)),UV=[np.array(U,float)],C=np.ones((8,4)))]); G.save(OUT+'glb/bus_sign.glb')
np.c_[a,row].astype('<f4').tofile(D+'bus_sign.bin'); J['Life']=[q for q in J['Life'] if q['file']!='bus_sign']+[dict(f,file='bus_sign',mesh='Life/SM_Bus_Sign',n=len(a),cd=1,coll=0,shadow=0,far=220)]; json.dump(J,open(D+'index.json','w'),indent=0); print('signs',len(a))
