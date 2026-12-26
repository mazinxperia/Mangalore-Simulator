"""Honda City and Ambassador: their windows were exported as black plastic (part 4, colour 3,4,5). The panes go into own glass meshes, inside come simple seats, dashboard and wheel. -> glb/v2_<name>.glb again, glass rows for every parked one. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import shutil,os
def load(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); base=28+n
    def arr(i,k): q=j['accessors'][i]; v=j['bufferViews'][q['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[q['componentType']]; a=np.frombuffer(b,t,q['count']*k,base+v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,k); return a/255. if t=='u1' else a
    T=lambda A:np.stack([A[:,0],-A[:,2],A[:,1]],1).astype(float)
    return {m['name']:[dict(mat=j['materials'][p['material']]['name'],P=T(arr(p['attributes']['POSITION'],3)),N=T(arr(p['attributes']['NORMAL'],3)),UV=[arr(p['attributes']['TEXCOORD_0'],2),arr(p['attributes']['TEXCOORD_1'],2)],C=arr(p['attributes']['COLOR_0'],4),F=arr(p['indices'],1).ravel().reshape(-1,3).astype(int)) for p in m['primitives']] for m in j['meshes']}
def sub(p,k): u,i=np.unique(p['F'][k],return_inverse=True); return dict(mat=p['mat'],P=p['P'][u],N=p['N'][u],UV=[q[u] for q in p['UV']],C=p['C'][u],F=i.reshape(-1,3))
def box(x0,x1,y0,y1,z0,z1,part,col,tilt=0.):
    V=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float); V[:,0]-=tilt*(V[:,2]-z0); Q=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; P=[];N=[];F=[]
    for q in Q: n=np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]]); n/=np.linalg.norm(n); c=V.mean(0); q=q if n@(V[q[0]]-c)>0 else q[::-1]; n=n if n@(V[q[0]]-c)>0 else -n; F+=[[len(P),len(P)+1,len(P)+2],[len(P),len(P)+2,len(P)+3]]; P+=[V[k] for k in q]; N+=[n]*4
    return dict(mat='V2_Plain',P=np.array(P),N=np.array(N),UV=[np.zeros((24,2)),np.tile([part+.5,.75],(24,1))],C=np.tile([*col,1.],(24,1)),F=np.array(F))
def hits(L,o,d):      # first part hit by a ray
    best=(1e9,None)
    for i,p in enumerate(L):
        a,b,c=(p['P'][p['F'][:,k]] for k in range(3)); e1,e2=b-a,c-a; h=np.cross(d,e2); dt=(e1*h).sum(1); ok=abs(dt)>1e-12; f=1/np.where(ok,dt,1); s=o-a; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@d); t=f*(e2*q).sum(1); k=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>0)
        if k.any(): m=np.where(k,t,1e9).argmin(); best=min(best,(float(t[m]),(p['mat'],int(p['UV'][1][p['F'][m,0],0]),p['C'][p['F'][m,0]].round(3).tolist())),key=lambda z:z[0])
    return best
for nm in('honda_city','ambassador'):
    f=OUT+f'glb/v2_{nm}.glb'; K=OUT+f'glb/before_glass_{nm}.glb'; os.path.exists(K) or shutil.copy(f,K); D=load(K); L=D['SM_V2_'+nm]; body=[]; pane=[]
    for p in L:
        if p['mat']!='V2_Plain': body.append(p); continue
        k=(np.floor(p['UV'][1][:,0])==4)&(np.abs(p['C'][:,:3]*255-[3,4,5]).max(1)<.6); t=k[p['F']].all(1); c=p['P'][p['F']].mean(1); t&=c[:,2]>.70; pane.append(sub(p,t)); body.append(sub(p,~t))
    P=np.concatenate([q['P'] for q in pane]); al=np.concatenate([q['P'] for q in body]); lo,hi=al.min(0),al.max(0); say(nm,'panes',sum(len(q['F']) for q in pane),'from',P.min(0).round(2),P.max(0).round(2),'car',lo.round(2),hi.round(2))
    for z in(.95,1.10,1.2): say('  ray from front z',z,hits(body,np.array([4.,.3,z]),np.array([-1.,0,0])),'side',hits(body,np.array([-.1,3.,z]),np.array([0,-1.,0])))
    w=min(-P[:,1].min(),P[:,1].max())-.10; sc=(.085,.080,.075); x0=.10 if nm=='honda_city' else .05; inn=[box(x0+.62,x0+.95,-w,w,.55,.86,4,(.02,.02,.022))]
    for y in(-w*.52,w*.52): inn+=[box(x0-.28,x0+.22,y-.24,y+.24,.34,.50,8,sc),box(x0-.40,x0-.27,y-.23,y+.23,.42,.98,8,sc,.22),box(x0-.53,x0-.45,y-.12,y+.12,1.00,1.14,8,sc,.1)]
    inn+=[box(x0-1.18,x0-.70,-w+.04,w-.04,.34,.50,8,sc),box(x0-1.30,x0-1.17,-w+.04,w-.04,.42,.94,8,sc,.25),box(x0-1.75,x0-1.42,-w+.04,w-.04,.80,.84,4,(.02,.02,.022))]
    a=np.arange(28)/28*2*np.pi; t=np.arange(8)/8*2*np.pi; tl=.42; cy=-w*.52; R_,r_=.185,.016      # a round steering wheel, a little tilted, with a hub and two spokes
    rr=R_+r_*np.cos(t)[None,:]; Y=rr*np.cos(a)[:,None]; Zz=rr*np.sin(a)[:,None]; Xx=np.tile(r_*np.sin(t)[None,:],(28,1)); Pw=np.stack([x0+.50+Xx*np.cos(tl)+Zz*np.sin(tl),cy+Y,.88+Zz*np.cos(tl)-Xx*np.sin(tl)],-1).reshape(-1,3); Nw=np.stack([(np.sin(t)[None,:]*np.cos(tl)+(np.cos(t)[None,:]*np.sin(a)[:,None])*np.sin(tl)),np.cos(t)[None,:]*np.cos(a)[:,None],(np.cos(t)[None,:]*np.sin(a)[:,None])*np.cos(tl)-np.sin(t)[None,:]*np.sin(tl)],-1).reshape(-1,3); i_,k_=np.meshgrid(np.arange(28),np.arange(8),indexing='ij'); q00=(i_*8+k_).ravel(); q10=((i_+1)%28*8+k_).ravel(); q11=((i_+1)%28*8+(k_+1)%8).ravel(); q01=(i_*8+(k_+1)%8).ravel(); Fw=np.concatenate([np.stack([q00,q10,q11],1),np.stack([q00,q11,q01],1)]); nn_=np.cross(Pw[Fw[:,1]]-Pw[Fw[:,0]],Pw[Fw[:,2]]-Pw[Fw[:,0]]); fl=(nn_*Nw[Fw[:,0]]).sum(1)<0; Fw[fl]=Fw[fl][:,[0,2,1]]
    W_=[dict(mat='V2_Plain',P=Pw,N=Nw,UV=[np.zeros((224,2)),np.tile([4.5,.9],(224,1))],C=np.tile([.02,.02,.022,1.],(224,1)),F=Fw),box(x0+.485,x0+.545,cy-.055,cy+.055,.835,.925,4,(.02,.02,.022)),box(x0+.50,x0+.52,cy-.18,cy+.18,.87,.895,4,(.02,.02,.022)),box(x0+.53,x0+.70,cy-.025,cy+.025,.80,.85,4,(.02,.02,.022))]; inn+=W_
    al=[q for q in body if q['mat']=='V2_Plain'][0]; o=dict(al); 
    for q in inn: o['F']=np.concatenate([o['F'],q['F']+len(o['P'])]); o['UV']=[np.concatenate([x,y]) for x,y in zip(o['UV'],q['UV'])]; [o.__setitem__(k,np.concatenate([o[k],q[k]])) for k in 'PNC']
    body=[o if q is al else q for q in body]; g=pane[0]; g=dict(g,UV=[g['UV'][0],g['UV'][0]*0.],C=np.ones((len(g['P']),4))); G=GLB(); G.add('SM_V2_'+nm,body); G.save(OUT+f'glb/body_{nm}.glb'); G=GLB(); G.add('SM_V2_'+nm,body); G.add(f'SM_V2_{nm}_Glass',[dict(g,mat='V2_Glass')]); G.add(f'SM_V2_{nm}_GlassFar',[dict(g,mat='V2_GlassFar')]); G.save(f); J=json.load(open(OUT+f'v2_{nm}.json')); J['glass']=len(g['F']); json.dump(J,open(OUT+f'v2_{nm}.json','w'),indent=0)
D=OUT+'inst/'; J=json.load(open(D+'index.json'))
for grp,pre,s1,s2 in(('Vehicles','v2_','_glass','_glassfar'),('HomeCars','hc_','_Glass','_GlassFar')):
    for nm in('honda_city','ambassador'):
        q=next((q for q in J[grp] if q['file']==pre+nm),None)
        if not q or any(k['file']==pre+nm+s1 for k in J[grp]): continue
        a=np.fromfile(D+q['file']+'.bin','<f4').reshape(-1,10+q['cd'])[:,:10]
        for s,t,far,mind in((s1,'_Glass',62,0),(s2,'_GlassFar',q['far'],56)): a.tofile(D+pre+nm+s+'.bin'); e=dict(file=pre+nm+s,mesh=q['mesh']+t,n=len(a),cd=0,coll=0,shadow=0,far=far); mind and e.update(mind=mind); J[grp].append(e)
json.dump(J,open(D+'index.json','w')); say('ALLDONE')
