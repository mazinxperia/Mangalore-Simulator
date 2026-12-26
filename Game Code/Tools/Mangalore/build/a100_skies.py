"""The 13 moods: loads the sky photos (Poly Haven, CC0) and measures them: where the sun stands, how strong and what colour it is, how bright the sky is, colour of the horizon. Writes SourceFiles/Mangalore/skies.json. args: <pylib> [load]"""
import sys,os,json,math,urllib.request,concurrent.futures as cf
sys.path.insert(0,sys.argv[1]); import numpy as np
H=os.path.expanduser('~')+'/Documents/Mangalore simulator/Blender Models/assets/polyhaven/hdri/'; OUT=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../SourceFiles/Mangalore')+'/'
SKY=dict(Sunrise=('drackenstein_quarry_puresky','16k'),Morning=('table_mountain_1_puresky','16k'),Noon=('kloofendal_43d_clear_puresky','8k'),Afternoon=('kloofendal_48d_partly_cloudy_puresky','16k'),Golden=('kloppenheim_06_puresky','16k'),Sunset=('belfast_sunset_puresky','16k'),BlueHour=('syferfontein_0d_clear_puresky','8k'),Drizzle=('mud_road_puresky','16k'),HeavyRain=('overcast_soil_puresky','16k'),AfterRain=('evening_road_01_puresky','16k'),MoonNight=('qwantani_moonrise_puresky','8k'),DarkNight=('satara_night_no_lamps','8k'),RainyNight=('kloppenheim_07_puresky','8k'))
def load(j):
    n,r=j; p=f'{H}{n}_{r}.hdr'
    if os.path.exists(p) and os.path.getsize(p)>1e6: return n,r,'there'
    u=json.loads(urllib.request.urlopen(urllib.request.Request("https://api.polyhaven.com/files/"+n,headers={"User-Agent":"game-builder/1.0"}),timeout=30).read())["hdri"][r]["hdr"]["url"]; q=urllib.request.Request(u,headers={'User-Agent':'game-builder/1.0'})
    with urllib.request.urlopen(q,timeout=120) as f,open(p+'.part','wb') as g:
        while True:
            b=f.read(1<<20)
            if not b: break
            g.write(b)
    os.replace(p+'.part',p); return n,r,round(os.path.getsize(p)/1e6)
def rgbe(p):
    d=open(p,'rb').read(); i=d.index(b'\n\n')+2; e=d.index(b'\n',i); t=d[i:e].split(); h,w=int(t[1]),int(t[3]); b=np.frombuffer(d,np.uint8,offset=e+1); o=0; im=np.zeros((h,w,4),np.uint8)
    for y in range(h):
        assert b[o]==2 and b[o+1]==2; o+=4
        for c in range(4):
            x=0; row=im[y,:,c]
            while x<w:
                k=int(b[o])
                if k>128: k-=128; row[x:x+k]=b[o+1]; o+=2
                else: row[x:x+k]=b[o+1:o+1+k]; o+=1+k
                x+=k
    return im[...,:3].astype(np.float32)*np.ldexp(1.,im[...,3].astype(int)-136)[...,None].astype(np.float32)
if __name__=='__main__':
    J=[(n,'2k') for n,_ in SKY.values()]+([v for v in SKY.values()] if 'load' in sys.argv else [])
    with cf.ThreadPoolExecutor(5) as p:
        for r in p.map(load,J): r[2]!='there' and print(*r,flush=True)
    R={}; L=np.array([.2126,.7152,.0722])
    for k,(n,r) in SKY.items():
        a=rgbe(f'{H}{n}_2k.hdr'); h,w,_=a.shape; th=(np.arange(h)+.5)/h*math.pi; el=math.pi/2-th; ph=(np.arange(w)+.5)/w*2*math.pi; dw=(math.pi/h)*(2*math.pi/w)*np.sin(th)[:,None]; l=a@L; up=el>0
        from scipy.ndimage import gaussian_filter
        g=gaussian_filter(np.where(up[:,None],l,0),2,mode=('nearest','wrap')); y,x=np.unravel_index(g.argmax(),g.shape); se,sa=el[y],ph[x]; D=np.stack([np.cos(el)[:,None]*np.cos(ph)[None],np.cos(el)[:,None]*np.sin(ph)[None],np.repeat(np.sin(el)[:,None],w,1)],-1); s=np.array([math.cos(se)*math.cos(sa),math.cos(se)*math.sin(sa),math.sin(se)]); c=D@s
        near=c>math.cos(math.radians(3)); ring=(c>math.cos(math.radians(6)))&(c<math.cos(math.radians(4)))&up[:,None]; bg=np.median(a[ring],0); Es=((a-bg)*near[...,None]*dw[...,None]).sum((0,1)).clip(0); lo=a*(~near[...,None])+bg*near[...,None]; H_=((lo*(D[...,2:]*dw[...,None]))[up]).sum((0,1)); hor=[a[(el>math.radians(1))&(el<math.radians(4))][:,(np.cos(ph-sa)>q0)&(np.cos(ph-sa)<=q1)].reshape(-1,3) for q0,q1 in((.8,1.01),(-.3,.3),(-1.01,-.8))]; hor=[np.median(q,0) for q in hor]; zen=np.median(a[el>math.radians(60)].reshape(-1,3),0)
        f=lambda v:[round(float(t),5) for t in v]
        R[k]=dict(file=f'{n}_{r}.hdr',sun_up=round(math.degrees(se),2),sun_u=round(float(x/w),4),sun=f(Es),sky=f(H_),horizon_sun=f(hor[0]),horizon_side=f(hor[1]),horizon_back=f(hor[2]),zenith=f(zen),p99=round(float(np.percentile(l[up],99)),4),mean=round(float(l[up].mean()),5),peak=round(float(l.max()),1)); q=R[k]; ES=float(np.dot(Es,L)); EH=float(np.dot(H_,L))
        print(f"{k:11s} sun {q['sun_up']:5.1f} up, u {q['sun_u']:.3f} | sun/sky {ES/EH:6.2f} | sky E {EH:8.4f} | sun rgb {np.round(Es/max(ES,1e-9),2)} | sky rgb {np.round(H_/EH,2)} | hor {np.round(hor[0]/EH*3.14,2)} {np.round(hor[2]/EH*3.14,2)} | peak {q['peak']}")
    json.dump(R,open(OUT+'skies.json','w'),indent=1)
