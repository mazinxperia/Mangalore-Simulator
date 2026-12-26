"""The railway over the highway near Padil lay only 1.3 m above the road: the line is lifted there in a long gentle hill (concrete decks and piers under it), so everybody can pass. args: <pylib> [write]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from a9_instances import quat; from roadfield import Roads; from scipy.spatial import cKDTree
J=json.load(open(OUT+'inst/index.json')); f=lambda g,n:next(q for q in J[g] if q['file']==n); rd=lambda n:np.fromfile(OUT+f'inst/{n}.bin','<f4').reshape(-1,10); T=rd('track'); x,y,z=T[:,0]/100,-T[:,1]/100,T[:,2]/100; RD=Roads(); Z=np.load(OUT+'ground.npy',mmap_mode='r'); TR=cKDTree(np.stack([RD.x,RD.y],1)); K=cKDTree(np.stack([x,y],1)); up=np.zeros(len(T)); L=280.
for cx,cy,cl in((2459.,851.,5.9),):
    d,i=TR.query(np.stack([x,y],1)); c=z-RD.z[i]; s=np.flatnonzero((np.hypot(x-cx,y-cy)<40)&(d<RD.hw[i]+2)&(c<cl)&(c>.35)); need=cl-c[s].min(); dist={int(k):0. for k in s}; todo=list(dist)
    while todo:          # walk along the line from piece to piece
        k=todo.pop(0)
        for n in K.query_ball_point((x[k],y[k]),7.2):
            e=dist[k]+math.hypot(x[n]-x[k],y[n]-y[k])
            if e<L and abs(z[n]-z[k])<.9 and e<dist.get(n,1e9)-.01: dist[n]=e; todo.append(n)
    for k,e in dist.items(): up[k]=max(up[k],need*(.5+.5*math.cos(math.pi*e/L)))
    print('crossing',cx,cy,'pieces',len(dist),'lift',round(float(need),2),'steepest',round(float(need*math.pi/2/L*100),1),'%')
w=np.flatnonzero(up>.02); gz=np.asarray(Z)[((E-y[w])/ST).round().astype(int),((x[w]+E)/ST).round().astype(int)]; T2=T.copy(); T2[:,2]+=up*100; D=rd('rail_deck'); Dk=cKDTree(D[:,:2]/100); h=T2[w,2]/100-gz; dd,_=Dk.query(T2[w,:2]/100); a=w[(h>.9)&(dd>2.4)]; nd=T2[a].copy(); M=rd('mast2'); mt=cKDTree(T[w,:2]); dm,im=mt.query(M[:,:2]); m=dm<700; M2=M.copy(); M2[m,2]+=up[w][im[m]]*100; dl,_=Dk.query(D[:,:2]/100); t3,i3=mt.query(D[:,:2]); D2=D.copy(); q=t3<260; D2[q,2]+=up[w][i3[q]]*100
dr,ir=TR.query(np.stack([x[w],y[w]],1)); pk=w[(h>3.)&(dr>RD.hw[ir]+1.6)]; pk=pk[::4]; P=T2[pk].copy(); print('raised pieces',len(w),'new decks',len(nd),'piers',len(P),'masts',int(m.sum()))
if 'write' in sys.argv:
    T2.astype('<f4').tofile(OUT+'inst/track2.bin'); np.concatenate([D2,nd]).astype('<f4').tofile(OUT+'inst/rail_deck2.bin'); M2.astype('<f4').tofile(OUT+'inst/mast3.bin'); np.concatenate([rd('pier2'),P]).astype('<f4').tofile(OUT+'inst/pier3.bin')
    for g,o,n in(('Rails','track','track2'),('Rails','rail_deck','rail_deck2'),('Rails','mast2','mast3'),('Piers','pier2','pier3')): q=f(g,o); q['file']=n; q['n']=os.path.getsize(OUT+f'inst/{n}.bin')//40
    json.dump(J,open(OUT+'inst/index.json','w'),indent=0); print('written')
