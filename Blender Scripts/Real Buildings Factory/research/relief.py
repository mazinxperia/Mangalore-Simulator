import sys,json,numpy as np,cv2; sys.stdout.reconfigure(encoding='utf-8')
W=r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Blender Models\Mangalore Real Places\Factory\work'; out=[]; rng=np.random.default_rng(1)
for i,k in (('C_KFC',2),('P154',2),('P044',0)):
    D=f'{W}\\{i}\\'; im=cv2.imread(D+f'{k}_photo.jpg'); m=cv2.imread(D+f'{k}_mask.png',0); z=np.load(D+f'{k}_depth.npz'); d,K=z['d'],z['K']; h,w=d.shape; P=json.load(open(D+'plan.json',encoding='utf-8')); ms=cv2.resize(m,(w,h),interpolation=cv2.INTER_NEAREST); b=((ms&1)>0)&((ms&30)==0)
    if i=='C_KFC': b=np.zeros_like(b); b[int(.1*h):int(.8*h),int(.02*w):int(.86*w)]=True
    y,x=np.mgrid[:h,:w]; X=np.stack([(x-K[0,2])/K[0,0]*d,(y-K[1,2])/K[1,1]*d,d],-1); Q=X[b]; best=(0,None)
    for _ in range(500):
        p=Q[rng.choice(len(Q),3,False)]; n=np.cross(p[1]-p[0],p[2]-p[0]); L=np.linalg.norm(n)
        if L<1e-9: continue
        n/=L; r=np.abs((Q[::17]-p[0])@n); s=(r<.012*np.median(d[b])).mean()
        if s>best[0]: best=(s,(n,p[0]))
    n,p0=best[1]; n=n if n[2]<0 else -n; rel=((X-p0)@n); scale=P['camera']['dist']/abs(p0@n); f=rel*scale; f[~b]=np.nan; v=f[b]; print(i,'wall share',round(best[0],2),'| metres in front of the wall: 5/25/50/75/95 % =',[round(float(q),2) for q in np.percentile(v,(5,25,50,75,95))])
    lim=max(.6,float(np.percentile(np.abs(v),93))); g=np.uint8(np.clip((np.nan_to_num(f)/lim+1)/2,0,1)*255); c=cv2.applyColorMap(g,cv2.COLORMAP_TURBO); c[~b]=(30,30,30); a=cv2.resize(im,(int(520*w/h),520)); c=cv2.resize(c,(int(520*w/h),520)); out.append(np.hstack([a,c]))
Wm=max(o.shape[1] for o in out); cv2.imwrite(sys.argv[1]+r'\relief.jpg',np.vstack([cv2.copyMakeBorder(o,0,6,0,Wm-o.shape[1],cv2.BORDER_CONSTANT) for o in out]))
