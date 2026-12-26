"""One picture of the downloaded 5 km map. args: <pylib> <out.jpg>"""
import sys,json,math,struct; sys.path.insert(0,sys.argv[1]); import duckdb,rasterio,numpy as np; from PIL import Image,ImageDraw,ImageFont
D='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/mapdata/mangalore5/'; LO,LA=74.868637,12.863719; KX,KY=108526.,110600.; H=6000; R=5400.; k=H/(2*R); PAN=2300
P=lambda lo,la:(((lo-LO)*KX+R)*k,(R-(la-LA)*KY)*k); F=lambda s,b=1:ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),s)
c=duckdb.connect(); c.execute('INSTALL spatial; LOAD spatial')
q=lambda t,cols='1':c.execute(f"select ST_AsGeoJSON(geometry),{cols} from read_parquet('{D}{t}.parquet')").fetchall()
def rings(g):
    g=json.loads(g); t,z=g['type'],g.get('coordinates')
    return [z] if t=='Polygon' else z if t=='MultiPolygon' else []
def lines(g): g=json.loads(g); t,z=g['type'],g.get('coordinates'); return [z] if t=='LineString' else z if t=='MultiLineString' else []
with rasterio.open(D+'bare_ground_gedtm30.tif') as f: a=f.read(1).astype(float); T=f.transform
a[a>1000]=np.nan; a=np.where(np.isnan(a),0,a); gy,gx=np.gradient(a,30); sh=np.clip(.86+(gx-gy)*1.1,.6,1.12); t=np.clip(a/80,0,1)[...,None]; col=(np.array([232,236,214])*(1-t)+np.array([214,176,128])*t)*sh[...,None]
g_=Image.fromarray(np.clip(col,0,255).astype('uint8')); x0,y0=P(T.c,T.f); x1,y1=P(T.c+T.a*a.shape[1],T.f+T.e*a.shape[0]); im=Image.new('RGB',(H+PAN,H),(232,236,214)); im.paste(g_.resize((round(x1-x0),round(y1-y0)),Image.BICUBIC),(round(x0),round(y0))); g=ImageDraw.Draw(im)
for w,_ in q('water'):
    for r in rings(w): g.polygon([P(*p[:2]) for p in r[0]],fill=(140,190,224)); [g.polygon([P(*p[:2]) for p in h],fill=(232,236,214)) for h in r[1:]]
    for l in lines(w): g.line([P(*p[:2]) for p in l],fill=(140,190,224),width=5)
big=dict(motorway=20,trunk=20,primary=16,secondary=14,tertiary=11); S=q('segment','class,subtype')
for e in(1,0):
    for s,cl,st in sorted(S,key=lambda r:big.get(r[1],0)):
        w=big.get(cl,3 if cl in('footway','path','steps','track') else 5)
        for l in lines(s):
            if st=='rail': 
                if not e: g.line([P(*p[:2]) for p in l],fill=(80,80,88),width=6)
            else: g.line([P(*p[:2]) for p in l],fill=(150,142,130) if e else (250,200,100) if cl in big and cl!='tertiary' else (255,255,255),width=w+(3 if e else 0))
n=0
for b,_ in q('building'):
    for r in rings(b):
        p=[P(*v[:2]) for v in r[0]]; x,y=p[0]; d=math.hypot(x/k-R,R-y/k); n+=d<5000
        g.polygon(p,fill=(116,92,78) if d<5000 else (178,166,156))
C=H/2; [g.line([(C+5000*k*math.cos(math.radians(v)),C+5000*k*math.sin(math.radians(v))) for v in(u,u+1.2)],fill=(30,50,120),width=12) for u in range(0,360,2)]
bad=('gym','puncture','b2b','political'); L=[]
for nm,tx,lo,la in c.execute(f"select names.\"primary\",taxonomy.\"primary\",(bbox.xmin+bbox.xmax)/2,(bbox.ymin+bbox.ymax)/2 from read_parquet('{D}place.parquet') where taxonomy.\"primary\" in ('gas_station','fueling_station') or names.\"primary\" ilike '%petrol%' or names.\"primary\" ilike '%mrpl auto fuel%'").fetchall():
    x,y=(lo-LO)*KX,(la-LA)*KY
    if math.hypot(x,y)<5000 and not any(w in (nm or '').lower() for w in('gym','puncture','lpg','auto gas')) and all(math.hypot(x-u,y-v)>130 for u,v,_ in L): L.append((x,y,nm))
for x,y,nm in L: u,v=(x+R)*k,(R-y)*k; g.ellipse([u-42,v-42,u+42,v+42],fill=(206,24,30),outline='white',width=8)
def text(x,y,t,f,c_): g.text((x,y),t,font=f,fill=c_,anchor='mm',stroke_width=8,stroke_fill='white')
for nm,la,lo in(('Pumpwell',12.8712,74.8640),('Kankanady',12.8655,74.8565),('Hampankatta',12.8700,74.8420),('Kadri',12.8860,74.8560),('Nanthoor',12.8868,74.8650),('Padil',12.8735,74.8900),('Kulshekar',12.8890,74.8860),('Maroli',12.8785,74.8790),('Bajal',12.8560,74.8800),('Jeppu',12.8510,74.8490),('Bunder',12.8620,74.8330),('Urwa',12.8960,74.8380),('Thokkottu',12.8220,74.8590),('Bejai',12.8870,74.8430)): text(*P(lo,la),nm,F(84),(40,40,60))
x,y=C,C; g.polygon([(x,y-80),(x+68,y+50),(x-68,y+50)],fill=(30,80,200),outline='white'); text(x,y+105,'NorthernSky City',F(78),(30,80,200))
g.rectangle([H,0,H+PAN,H],fill='white'); X=H+90; Y=[110]
def ln(t,f,c_=(30,30,34),d=1.4): g.text((X,Y[0]),t,font=f,fill=c_); Y[0]+=int(f.size*d)
ln('The downloaded map',F(150)); ln('5 km around your home',F(100,0),(90,90,96)); Y[0]+=90
for c_,a_,b_ in(((116,92,78),f'{round(n):,} houses','real place, shape and size'),((250,200,100),'Big roads','NH66, NH73 and main roads'),((255,255,255),'Small roads and lanes','every lane that is on the map'),((206,24,30),f'{len(L)} petrol pumps','some may be doubles, I will check'),((214,176,128),'Hills','darker brown = higher ground'),((140,190,224),'River and water','Netravati, Gurupura, streams')):
    g.rectangle([X,Y[0]+8,X+110,Y[0]+100],fill=c_,outline=(150,150,150),width=4); g.text((X+160,Y[0]),a_,font=F(92),fill=(30,30,34)); g.text((X+160,Y[0]+108),b_,font=F(74,0),fill=(90,90,96)); Y[0]+=270
g.text((X,H-150),'Data: OpenStreetMap, Overture, Google Open Buildings, GEDTM30',font=F(54,0),fill=(120,120,126)); im.save(sys.argv[2],quality=86,optimize=True); print(im.size,'houses',n,'pumps',len(L))
