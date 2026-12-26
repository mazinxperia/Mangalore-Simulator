"""Shared helpers for the Mangalore build. Metres: x east, y north, origin = NorthernSky City. Level height z = metres above sea - 16.16"""
import sys,os,struct,json,math,time
import numpy as np
PRJ='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Game Project/NorthernSkyCity/'; OUT=PRJ+'SourceFiles/Mangalore/'; BL='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/'; MD=BL+'mapdata/'; M5=MD+'mangalore5/'; MOD=PRJ+'SourceFiles/Models/'
LA,LO=12.863719,74.868637; KX,KY=108526.,110600.; Z0=16.16
E=5080.; N=8129; ST=1.25                                   # landscape: +-5080 m, 8129 points, 1.25 m
T0=time.time()
def say(*a): print('[%5.0fs]'%(time.time()-T0),*a,flush=True)
def ll2xy(a): a=np.asarray(a,float); return np.stack([(a[...,0]-LO)*KX,(a[...,1]-LA)*KY],-1)
def wkb(b):
    b=bytes(b); o=[0]
    def rd():
        bo='<' if b[o[0]]==1 else '>'; ty=struct.unpack_from(bo+'I',b,o[0]+1)[0]&0xff; o[0]+=5
        def pts():
            n=struct.unpack_from(bo+'I',b,o[0])[0]; a=np.frombuffer(b,dtype=bo+'f8',count=2*n,offset=o[0]+4).reshape(n,2); o[0]+=4+16*n; return a
        if ty==1: a=np.frombuffer(b,dtype=bo+'f8',count=2,offset=o[0]); o[0]+=16; return ('N',[a])
        if ty==2: return ('L',[pts()])
        if ty==3: n=struct.unpack_from(bo+'I',b,o[0])[0]; o[0]+=4; return ('P',[[pts() for _ in range(n)]])
        n=struct.unpack_from(bo+'I',b,o[0])[0]; o[0]+=4; K=None; V=[]
        for _ in range(n): k,v=rd(); K=k; V+=v
        return (K,V)
    return rd()
def pq(name,sql): import duckdb; return duckdb.sql(sql.replace('$T',f"'{M5}{name}.parquet'")).fetchall()
def raster(name):
    import rasterio
    with rasterio.open(M5+name+'.tif') as f: a=f.read(1); return a,f.transform
class Grid:
    """bilinear/cubic sampler of a lon/lat raster at metre coordinates"""
    def __init__(s,a,t): s.a=np.asarray(a,np.float32); s.t=t
    def at(s,x,y,order=1):
        from scipy.ndimage import map_coordinates
        return map_coordinates(s.a,[((LA+np.asarray(y)/KY)-s.t.f)/s.t.e-.5,((LO+np.asarray(x)/KX)-s.t.c)/s.t.a-.5],order=order,mode='nearest')
class Sq:
    """square metre grid centred on home, row 0 = south"""
    def __init__(s,a,half): s.a=np.asarray(a,np.float32); s.h=half; s.n=a.shape[0]
    def at(s,x,y,order=1):
        from scipy.ndimage import map_coordinates
        k=(s.n-1)/(2*s.h); return map_coordinates(s.a,[(np.asarray(y)+s.h)*k,(np.asarray(x)+s.h)*k],order=order,mode='nearest')
def old_ground():
    g=np.load(MD+'ground.npz')['z']; m=np.load(MD+'real/terrain.npz'); return Sq(g,3400.),Sq(m['mid'],7000.),Sq(m['far'],66000.)
# ---------------------------------------------------------------- glb in and out
CT={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}
def glb_load(fn):
    f=open(fn,'rb'); f.read(12); n,_=struct.unpack('<II',f.read(8)); j=json.loads(f.read(n)); n,_=struct.unpack('<II',f.read(8)); b=f.read(n)
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(b,CT[a['componentType']],a['count']*k,o).reshape(-1,k)
    return {m['name']:[(j['materials'][p['material']]['name'] if 'material' in p else '',acc(p['attributes']['POSITION']),acc(p['indices']).reshape(-1,3).astype(np.int64)) for p in m['primitives']] for m in j['meshes']}
class GLB:
    """writes many meshes in one .glb. Give metres, z up; it turns them to glTF axes (x, z, -y)"""
    def __init__(s): s.bin=[]; s.o=0; s.j=dict(asset=dict(version='2.0',generator='mangalore'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[]); s.mi={}
    def _v(s,a,typ,ct,mm=False,target=None):
        d=a.tobytes(); d+=b'\0'*(-len(d)%4); s.j['bufferViews'].append(dict(buffer=0,byteOffset=s.o,byteLength=len(d),**({'target':target} if target else {}))); s.bin.append(d); s.o+=len(d)
        q=dict(bufferView=len(s.j['bufferViews'])-1,componentType=ct,count=len(a),type=typ)
        if mm: q['min']=[float(v) for v in a.min(0)]; q['max']=[float(v) for v in a.max(0)]
        s.j['accessors'].append(q); return len(s.j['accessors'])-1
    def mat(s,n):
        if n not in s.mi: s.mi[n]=len(s.mi); s.j['materials'].append(dict(name=n,doubleSided=False,pbrMetallicRoughness=dict(baseColorFactor=[.8,.8,.8,1.])))
        return s.mi[n]
    def add(s,name,prims):
        """prims: list of dict(mat, P (n,3), F (m,3), N, UV [list], C (n,4) 0..1)"""
        L=[]
        for p in prims:
            P=np.asarray(p['P'],np.float32); F=np.asarray(p['F'],np.uint32)
            if len(F)==0: continue
            at=dict(POSITION=s._v(np.stack([P[:,0],P[:,2],-P[:,1]],-1).astype('<f4'),'VEC3',5126,True,34962)); Nn=p.get('N')
            if Nn is None: Nn=normals(P,F)
            Nn=np.asarray(Nn,np.float32); at['NORMAL']=s._v(np.stack([Nn[:,0],Nn[:,2],-Nn[:,1]],-1).astype('<f4'),'VEC3',5126,False,34962)
            for i,u in enumerate(p.get('UV',[])): at[f'TEXCOORD_{i}']=s._v(np.asarray(u,'<f4'),'VEC2',5126,False,34962)
            if p.get('C') is not None: at['COLOR_0']=s._v(np.clip(np.asarray(p['C'])*255+.5,0,255).astype('u1'),'VEC4',5121,False,34962); s.j['accessors'][-1]['normalized']=True
            L.append(dict(attributes=at,indices=s._v(F.reshape(-1).astype('<u4'),'SCALAR',5125,False,34963),material=s.mat(p['mat'])))
        if not L: return
        s.j['meshes'].append(dict(name=name,primitives=L)); s.j['nodes'].append(dict(mesh=len(s.j['meshes'])-1,name=name)); s.j['scenes'][0]['nodes'].append(len(s.j['nodes'])-1)
    def save(s,fn):
        s.j['buffers']=[dict(byteLength=s.o)]; h=json.dumps(s.j,separators=(',',':')).encode(); h+=b' '*(-len(h)%4)
        with open(fn,'wb') as f:
            f.write(struct.pack('<III',0x46546C67,2,12+8+len(h)+8+s.o)); f.write(struct.pack('<II',len(h),0x4E4F534A)); f.write(h); f.write(struct.pack('<II',s.o,0x004E4942))
            for d in s.bin: f.write(d)
        return s.o
def normals(P,F):
    a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; n=np.cross(b-a,c-a); O=np.zeros(P.shape)
    for k in range(3): 
        for d in range(3): O[:,d]+=np.bincount(F[:,k],n[:,d],len(P))
    l=np.linalg.norm(O,axis=1,keepdims=True); return np.where(l>1e-12,O/np.maximum(l,1e-12),[0,0,1.])
