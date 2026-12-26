"""Picture: ground heights and road slopes of the 5 km map. Read only. args: <pylib> <out.jpg>"""
import sys,struct,math; sys.path.insert(0,sys.argv[1]); import duckdb,rasterio,numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter; from PIL import Image,ImageDraw,ImageFont
D='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/mapdata/mangalore5/'; LO,LA=74.868637,12.863719; KX,KY=108526.,110600.; H=3600; R=5400.; k=H/(2*R); PAN=1500
P=lambda lo,la:(((lo-LO)*KX+R)*k,(R-(la-LA)*KY)*k); F=lambda s,b=1:ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),s)
q=lambda s:duckdb.sql(s).fetchall()
def wkb(b):
    b=bytes(b); o=[0]
    def rd():
        bo='<' if b[o[0]]==1 else '>'; ty=struct.unpack_from(bo+'I',b,o[0]+1)[0]&0xff; o[0]+=5
        def pts():
            n=struct.unpack_from(bo+'I',b,o[0])[0]; a=np.frombuffer(b,dtype=bo+'f8',count=2*n,offset=o[0]+4).reshape(n,2); o[0]+=4+16*n; return a
        if ty==2: return ('L',[pts()])
        if ty==3: n=struct.unpack_from(bo+'I',b,o[0])[0]; o[0]+=4; return ('P',[[pts() for _ in range(n)]])
        if ty in(4,5,6):
            n=struct.unpack_from(bo+'I',b,o[0])[0]; o[0]+=4; L=[];Pg=[]
            for _ in range(n):
                t,v=rd(); (L if t=='L' else Pg).extend(v) if t in('L','P') else None
            return ('P',Pg) if Pg else ('L',L)
        if ty==1: o[0]+=16; return ('N',[])
        return ('N',[])
    return rd()
with rasterio.open(D+'bare_ground_gedtm30.tif') as f: G=f.read(1).astype(float); T=f.transform  # file is already in metres
G=np.where(G>1000,0,G); Gs=gaussian_filter(G,1.0)
def samp(A,lo,la,order=1): return map_coordinates(A,[(np.asarray(la)-T.f)/T.e-.5,(np.asarray(lo)-T.c)/T.a-.5],order=order,mode='nearest')
yy,xx=np.mgrid[0:H,0:H]; lo=LO+(xx/k-R)/KX; la=LA+(R-yy/k)/KY; Z=samp(Gs,lo,la,3)
st=np.array([0,8,20,45,75,110.]); cs=np.array([[196,222,186],[226,234,190],[244,230,170],[226,190,132],[190,140,98],[138,92,72]],float)
col=np.stack([np.interp(Z,st,cs[:,i]) for i in range(3)],-1); gy,gx=np.gradient(Z,1/k); sh=np.clip(1+(gx-gy)*1.6,.62,1.2); col*=sh[...,None]
lev=np.floor(Z/10); edge=(lev!=np.roll(lev,1,0))|(lev!=np.roll(lev,1,1)); col[edge]*=.80
im=Image.new('RGB',(H+PAN,H),'white'); im.paste(Image.fromarray(np.clip(col,0,255).astype('uint8')),(0,0)); g=ImageDraw.Draw(im)
for ge,sub in q(f"select geometry,subtype from '{D}water.parquet'"):
    t,v=wkb(ge)
    if t=='P':
        for rings in v: g.polygon([P(*p) for p in rings[0]],fill=(120,176,220))
    elif t=='L':
        for l in v: g.line([P(*p) for p in l],fill=(90,150,210),width=3)
bins=[0,2,5,8,12,1e9]; cols=[(255,255,255),(255,226,110),(255,150,50),(226,52,44),(120,10,110)]; km=np.zeros(5)
wid=dict(trunk=9,primary=8,secondary=7,tertiary=6); rows=q(f"select class,geometry,subtype from '{D}segment.parquet' where subtype in('road','rail')")
draw=[]
for cl,ge,sb in rows:
    for a in wkb(ge)[1]:
        x=(a[:,0]-LO)*KX; y=(a[:,1]-LA)*KY
        if sb=='rail': draw.append((0,[P(*p) for p in a],(60,60,70),3)); continue
        seg=np.hypot(np.diff(x),np.diff(y)); L=seg.sum()
        if L<2: continue
        s=np.concatenate([[0],np.cumsum(seg)]); n=max(2,int(L/12)+1); u=np.linspace(0,L,n); lo_=np.interp(u,s,a[:,0]); la_=np.interp(u,s,a[:,1]); z=samp(Gs,lo_,la_)
        gr=np.abs(np.diff(z))/np.diff(u)*100; w=wid.get(cl,3 if cl in('footway','path','steps','track') else 4); inside=np.hypot((lo_-LO)*KX,(la_-LA)*KY)<=5000
        for i in range(n-1):
            b=int(np.searchsorted(bins,gr[i],side='right')-1); 
            if inside[i]: km[b]+=(u[i+1]-u[i])/1000
            draw.append((b+1,[P(lo_[i],la_[i]),P(lo_[i+1],la_[i+1])],cols[b],w))
for pr,p,c,w in draw:
    if pr: g.line(p,fill=(96,90,84),width=w+2)
for pr,p,c,w in sorted(draw,key=lambda t:t[0]): g.line(p,fill=c,width=w)
C=H/2; [g.line([(C+5000*k*math.cos(math.radians(v)),C+5000*k*math.sin(math.radians(v))) for v in(u,u+1.2)],fill=(30,50,120),width=7) for u in range(0,360,2)]
def text(x,y,t,f,c_): g.text((x,y),t,font=f,fill=c_,anchor='mm',stroke_width=6,stroke_fill='white')
def hname(pat,lo_,la_):
    r_=q(f"select (bbox.xmin+bbox.xmax)/2,(bbox.ymin+bbox.ymax)/2 from '{D}place.parquet' where names.primary ilike '%{pat}%' limit 40")
    return float(np.median(samp(G,[a[0] for a in r_],[a[1] for a in r_]))) if len(r_)>1 else float(samp(G,[lo_],[la_])[0])
for nm,la_,lo_ in(('Pumpwell',12.8712,74.8640),('Kankanady',12.8655,74.8565),('Hampankatta',12.8700,74.8420),('Kadri Park',12.8880,74.8570),('Nanthoor',12.8868,74.8660),('Padil',12.8735,74.8900),('Kulshekar',12.8890,74.8860),('Bajal',12.8530,74.8800),('Jeppu',12.8510,74.8490),('Urwa',12.8960,74.8380),('Bendoorwell',12.8760,74.8580)):
    x,y=P(lo_,la_); text(x,y,nm,F(50),(30,30,50)); text(x,y+52,'%d m'%round(hname(nm,lo_,la_)),F(46),(150,30,30))
i=np.argmax(np.where(np.hypot(xx/k-R,R-yy/k)<=5000,Z,-9)); hy,hx=np.unravel_index(i,Z.shape); g.ellipse([hx-16,hy-16,hx+16,hy+16],outline=(150,30,30),width=6); text(hx-10,hy-50,'highest: %d m'%round(G[np.hypot(((np.indices(G.shape)[1]+.5)*T.a+T.c-LO)*KX,((np.indices(G.shape)[0]+.5)*T.e+T.f-LA)*KY)<=5000].max()),F(46),(150,30,30))
g.polygon([(C,C-50),(C+42,C+30),(C-42,C+30)],fill=(30,80,200),outline='white'); text(C,C+66,'Your home  %d m'%round(float(samp(G,[LO],[LA])[0])),F(48),(30,80,200))
g.rectangle([H,0,H+PAN,H],fill='white'); X=H+60; Y=[70]
def ln(t,f,c_=(30,30,34),d=1.4): g.text((X,Y[0]),t,font=f,fill=c_); Y[0]+=int(f.size*d)
ln('Hills and road slopes',F(104)); ln('5 km around your home, measured from the map',F(56,0),(90,90,96)); Y[0]+=50
ln('Ground height',F(70)); 
for j in range(1300): g.line([(X+j,Y[0]),(X+j,Y[0]+70)],fill=tuple(int(np.interp(j/1300*110,st,cs[:,i])) for i in range(3)))
Y[0]+=80
for v in(0,20,40,60,80,110): g.text((X+v/110*1300,Y[0]),'%d m'%v,font=F(44,0),fill=(60,60,66),anchor='ma' if 0<v<110 else ('la' if v==0 else 'ra'))
Y[0]+=80; ln('Thin dark lines: every 10 m higher',F(48,0),(90,90,96)); Y[0]+=50
ln('Roads: %d km'%round(km.sum()),F(70)); Y[0]+=10
for c_,a_,b_ in zip(cols,('Flat','Gentle','Medium','Steep','Very steep'),('under 2 %','2 to 5 %','5 to 8 %','8 to 12 %','over 12 %')):
    j=cols.index(c_); g.rectangle([X,Y[0]+6,X+150,Y[0]+66],fill=c_,outline=(96,90,84),width=5); g.text((X+190,Y[0]),'%s  (%s)'%(a_,b_),font=F(56),fill=(30,30,34)); g.text((X+1300,Y[0]),'%d km'%round(km[j]),font=F(56),fill=(30,30,34),anchor='ra'); Y[0]+=96
Y[0]+=30; ln('5 % means: 5 m up on 100 m of road',F(48,0),(90,90,96)); Y[0]+=50
ln('What this tells me',F(70))
for t in('River and sea side: 0 m','East hills (Kulshekar side): up to 110 m','Railway must stay almost flat, so it','needs cuts and banks through the hills','About 4 of 10 houses stand on ground','that drops more than 1 m: steps and','laterite walls, like in real Mangalore'): ln(t,F(52,0),(40,40,46),1.35)
g.text((X,H-70),'Data: GEDTM30 ground heights, OpenStreetMap, Overture',font=F(38,0),fill=(120,120,126)); im.save(sys.argv[2],quality=88,optimize=True); print(im.size,'km',km.round(1),km.sum().round(1))
