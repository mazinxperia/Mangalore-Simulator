"""Blender's film look (AgX, Medium High Contrast, as in the pool picture) as a colour table for Unreal.
blender -b --factory-startup -P make_film_look.py -- <out.png> [look]
Unreal first runs its own film curve; here that curve is set very soft (see F below, the same numbers go into the picture settings), then every one of the 16x16x16 table colours is traced back to the light it came from and sent through Blender's view transform."""
import bpy,sys,math; import numpy as np
a=sys.argv[sys.argv.index('--')+1:]; OUT=a[0]; LOOK=a[1] if len(a)>1 else 'AgX - Medium High Contrast'
F=dict(slope=.62,toe=.30,shoulder=.20,black=0.,white=0.)          # film settings in Unreal; blue correction and gamut expansion must be 0
M=lambda *r:np.array(r,float).reshape(3,3)
S2X=M(0.4123907993,0.3575843394,0.1804807884,0.2126390059,0.7151686788,0.0721923154,0.0193308187,0.1191947798,0.9505321522); A12X=M(0.6624541811,0.1340042065,0.1561876870,0.2722287168,0.6740817658,0.0536895174,-0.0055746495,0.0040607335,1.0103391003); A02X=M(0.9525523959,0,0.0000936786,0.3439664498,0.7281660966,-0.0721325464,0,0,1.0088251844); D65=np.array([.95047,1,1.08883]); D60=np.array([.95265,1,1.00883]); B=M(.8951,.2664,-.1614,-.7502,1.7135,.0367,.0389,-.0685,1.0296); C65=np.linalg.inv(B)@np.diag((B@D60)/(B@D65))@B
S2A1=np.linalg.inv(A12X)@C65@S2X; A12S=np.linalg.inv(S2A1); A12A0=np.linalg.inv(A02X)@A12X; A02A1=np.linalg.inv(A12A0); Y=np.array([0.2722287168,0.6740817658,0.0536895174]); ap=lambda m,c:c@m.T
def curve(x):
    s,t,h,b,w=F['slope'],F['toe'],F['shoulder'],F['black'],F['white']; ts=1+b-t; ss=1+w-h; bt=(.18+b)/ts-1; tm=math.log10(.18)-.5*math.log((1+bt)/(1-bt))*(ts/s); st=(1-t)/s-tm; sm=h/s-st; l=np.log10(np.maximum(x,1e-12)); mid=s*(l+st); lo=-b+2*ts/(1+np.exp(np.clip(-2*s/ts*(l-tm),-60,60))); hi=1+w-2*ss/(1+np.exp(np.clip(2*s/ss*(l-sm),-60,60))); lo=np.where(l<tm,lo,mid); hi=np.where(l>sm,hi,mid); q=np.clip((l-tm)/(sm-tm),0,1); q=1-q if sm<tm else q; q=(3-2*q)*q*q; return lo+(hi-lo)*q
def rrt(c):                       # the small glow and red change of Unreal's curve
    mx,mn=c.max(-1),c.min(-1); sat=(np.maximum(mx,1e-10)-np.maximum(mn,1e-10))/np.maximum(mx,1e-2); r,g,b=c[...,0],c[...,1],c[...,2]; ch=np.sqrt(np.maximum(b*(b-g)+g*(g-r)+r*(r-b),0)); yc=(b+g+r+1.75*ch)/3; x=(sat-.4)/.2; t=np.maximum(1-np.abs(.5*x),0); s=.5*(1+np.sign(x)*(1-t*t)); gm=.05*s; gl=np.where(yc<=2/3*.08,gm,np.where(yc>=.16,0,gm*(.08/np.maximum(yc,1e-9)-.5))); c=c*(1+gl)[...,None]; r,g,b=c[...,0],c[...,1],c[...,2]; h=np.degrees(np.arctan2(math.sqrt(3)*(g-b),2*r-g-b)); w=np.clip(1-np.abs(2*h/135),0,1); w=(w*w*(3-2*w))**2; c=c.copy(); c[...,0]+=w*sat*(.03-c[...,0])*.18; return c
def ue(x):                        # light (Rec.709) -> screen light in Unreal
    w=np.maximum(ap(A02A1,rrt(ap(A12A0,ap(S2A1,x)))),0); y=(w@Y)[...,None]; t=curve(y+(w-y)*.96); y=(t@Y)[...,None]; return np.maximum(ap(A12S,np.maximum(y+(t-y)*.93,0)),0)
xs=np.logspace(-9,5,200001); ys=curve(xs)
def back(o):                      # screen light -> light
    t=ap(S2A1,o); y=(t@Y)[...,None]; t=np.clip(y+(t-y)/.93,ys[2],ys[-3]); w=np.interp(t,ys,xs); y=(w@Y)[...,None]; w=np.maximum(y+(w-y)/.96,1e-9); x=w.copy()
    for _ in range(24): e=np.maximum(ap(A02A1,rrt(ap(A12A0,x))),1e-9); x=x*np.clip(w/e,.5,2)
    return ap(A12S,x)
g=np.arange(16)/15.; b,gr,r=np.meshgrid(g,g,g,indexing='ij'); G=np.stack([r,gr,b],-1); L=np.where(G<=.04045,G/12.92,((G+.055)/1.055)**2.4); X=back(L); err=np.abs(ue(np.clip(X,-1e6,1e6))-L); print('traced back, middle error',round(float(np.median(err)),5),'brightest light in the table',round(float(X[15,15,15].max()),1),'x white, half grey ->',np.round(ue(np.array([[.18]*3])),3))
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.view_settings.view_transform='AgX'; s.view_settings.look=LOOK; s.view_settings.exposure=0; s.view_settings.gamma=1
def agx(x):
    n=len(x); i=bpy.data.images.new('t',n,1,float_buffer=True,alpha=False); i.colorspace_settings.name='Linear Rec.709'; p=np.ones((n,4),np.float32); p[:,:3]=np.clip(x,-60,6e4); i.pixels.foreach_set(p.ravel()); s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'; f=bpy.app.tempdir+'t.png'; i.save_render(f,scene=s); j=bpy.data.images.load(f); j.colorspace_settings.name='Non-Color'; q=np.empty(n*4,np.float32); j.pixels.foreach_get(q); bpy.data.images.remove(i); bpy.data.images.remove(j); return q.reshape(n,4)[:,:3]
O=agx(X.reshape(-1,3)).reshape(16,16,16,3); img=np.ones((16,256,4),np.float32)
for k in range(16): img[:,k*16:k*16+16,:3]=O[k]
im=bpy.data.images.new('lut',256,16,alpha=False); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(img[::-1].ravel()); im.filepath_raw=OUT; im.file_format='PNG'; im.save()
# proof: colours through both ways
def lut(o):
    e=np.where(o<=.0031308,o*12.92,1.055*np.maximum(o,1e-9)**(1/2.4)-.055); e=np.clip(e,0,1)*15; i=np.minimum(e.astype(int),14); f=e-i; r=0
    for dz in(0,1):
        for dy in(0,1):
            for dx in(0,1): w=np.where(dx,f[:,0],1-f[:,0])*np.where(dy,f[:,1],1-f[:,1])*np.where(dz,f[:,2],1-f[:,2]); r=r+w[:,None]*O[i[:,2]+dz,i[:,1]+dy,i[:,0]+dx]
    return r
T=np.array([[.18]*3,[.02]*3,[1]*3,[6]*3,[.62,.56,.42],[1.5,.7,.25],[4,2,.7],[.05,.12,.35],[.08,.16,.04],[.6,.05,.03]]); u=lut(ue(T)); v=agx(T); print('through Unreal + table / direct in Blender'); [print(np.round(t,2),np.round(p,3),np.round(q,3)) for t,p,q in zip(T,u,v)]; print('largest difference',round(float(np.abs(u-v).max()),3))
