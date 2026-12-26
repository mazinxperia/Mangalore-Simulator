"""One picture of what the map of Mangalore knows today: houses, roads, lanes without houses, petrol pumps. args: <pylib> <out.jpg>"""
import sys,json,math,collections; sys.path.insert(0,sys.argv[1]); from PIL import Image,ImageDraw,ImageFont; import numpy as np
D='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/mapdata/'; B=json.load(open(D+'buildings.json',encoding='utf-8')); L=json.load(open(D+'lines.json',encoding='utf-8'))
F=lambda s,b=1:ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),s); H=6000; R=3300.; k=H/(2*R); P=lambda x,y:((x+R)*k,(R-y)*k); PAN=2350
ll=lambda la,lo:((lo-74.868637)*108526,(la-12.863719)*110600)
im=Image.new('RGB',(H+PAN,H),(243,240,232)); g=ImageDraw.Draw(im)
for a in L['areas']:
    c={'water':(150,196,226),'forest':(206,224,190),'wood':(206,224,190),'park':(206,224,190),'grass':(214,228,200),'farmland':(224,230,200)}.get(a['v'])
    if c and len(a['p'])>2: g.polygon([P(*p) for p in a['p']],fill=c)
for r in L['stream']: g.line([P(*p) for p in r['p']],fill=(150,196,226),width=6)
big={'trunk':22,'primary':18,'secondary':15,'tertiary':12,'trunk_link':12,'primary_link':10}
for edge in(1,0):
    for r in sorted(L['roads'],key=lambda r:big.get(r['c'],0)):
        w=max(big.get(r['c'],0),4 if r['c'] in('footway','path','steps','track') else 7); g.line([P(*p) for p in r['p']],fill=(170,164,152) if edge else ((250,204,110) if r['c'] in big and r['c']!='tertiary' else (255,255,255)),width=w+(4 if edge else 0),joint='curve')
for r in L['rail']: g.line([P(*p) for p in r['p']],fill=(90,90,96),width=7)
C=np.array([np.mean(b['p'],0) for b in B]); n3=int((np.hypot(*C.T)<3000).sum())
for b in B: g.polygon([P(*p) for p in b['p']],fill=(140,122,106))
G=collections.defaultdict(list)
for i,(x,y) in enumerate(C): G[(int(x//40),int(y//40))].append(i)
def near(x,y): a,b=int(x//40),int(y//40); return min((math.hypot(C[q][0]-x,C[q][1]-y) for i in(-1,0,1) for j in(-1,0,1) for q in G.get((a+i,b+j),())),default=1e9)
gap=0.
for r in L['roads']:
    if r['c'] not in('residential','living_street','unclassified','service','tertiary'): continue
    p=np.array(r['p'])
    for q,e in zip(p,p[1:]):
        l=math.dist(q,e); n=max(1,int(l/10))
        for i in range(n):
            u,v=q+(e-q)*i/n,q+(e-q)*(i+1)/n; m=(u+v)/2
            if math.hypot(*m)<3000 and near(*m)>35: gap+=l/n; g.line([P(*u),P(*v)],fill=(240,120,20),width=20)
cx,cy=P(0,0)
for a in range(0,360,3): q=[(cx+3000*k*math.cos(math.radians(a+d)),cy+3000*k*math.sin(math.radians(a+d))) for d in(0,1.7)]; g.line(q,fill=(40,60,120),width=12)
def text(x,y,t,f,c,anchor='mm',w=8): g.text((x,y),t,font=f,fill=c,anchor=anchor,stroke_width=w,stroke_fill=(255,255,255))
# petrol pumps: open map + Indian Oil's own list
PU=[('Indian Oil, Pumpwell Circle',12.865040,74.866637),('Petrol pump, highway near Pumpwell',12.8691878,74.868114),('Bharat Petroleum',12.8681377,74.8519649),('Indian Oil, Falnir Road',12.8680542,74.8469493),('Petrol pump',12.8703452,74.8465283),('HP, Balmatta Road',12.8730968,74.8516135),('Bharat Petroleum, Balmatta Road',12.8736112,74.8513446),('Indian Oil, Kadri',12.880880,74.859605),('Petrol pump',12.8828564,74.8725621),('Indian Oil, highway to Padil',12.8724093,74.8874769),('Jeppu Petrol Pump',12.85009,74.8485641)]
OUT=[(12.8693792,74.8411175),(12.896786,74.8763294),(12.8744602,74.8398876),(12.8907801,74.8549),(12.8867416,74.8495316),(12.8900171,74.8576872)]
def road(x,y):
    b=(1e9,'')
    for r in L['roads']:
        if not r['n']: continue
        p=np.array(r['p']); d=float(np.hypot(p[:,0]-x,p[:,1]-y).min())
        if d<b[0]: b=(d,r['n'])
    return b[1] if b[0]<90 else ''
off=0
for la,lo in OUT:
    x,y=ll(la,lo); a,b=P(x,y)
    if 0<a<H and 0<b<H: g.ellipse([a-34,b-34,a+34,b+34],fill=(235,150,150),outline='white',width=7); off+=1
rows=[]; pos=[]
for i,(n,la,lo) in enumerate(PU,1):
    x,y=ll(la,lo); a,b=P(x,y); d=math.hypot(x,y); pos.append([a,b]); rows.append((i,n,road(x,y),round(d/1000,1)))
for i,(a,b) in enumerate(pos): 
    for (c,d) in pos[:i]:
        if math.hypot(a-c,b-d)<120: a+=100; b-=60
    g.ellipse([a-62,b-62,a+62,b+62],fill=(206,24,30),outline='white',width=9); g.text((a,b),str(i+1),font=F(80),fill='white',anchor='mm')
seen=[]
for l in L['landmarks']:
    if l['k'] in('place=suburb','place=neighbourhood','place=locality') and math.hypot(*l['p'])<3250:
        x,y=P(*l['p']); hit=next((q for q in pos if abs(q[0]-x)<62+len(l['n'])*24 and abs(q[1]-y)<112),None)
        if hit: y=hit[1]+(125 if y>=hit[1] else -125)
        if all(abs(x-a)>420 or abs(y-b)>120 for a,b in seen) and 250<x<H-250: seen.append((x,y)); text(x,y,l['n'],F(84),(60,60,70))
a,b=P(0,0); g.polygon([(a,b-95),(a+80,b+60),(a-80,b+60)],fill=(30,80,200),outline='white'); text(a,b+120,'NorthernSky City',F(80),(30,80,200))
x=H; g.rectangle([x,0,H+PAN,H],fill=(255,255,255)); x+=90; y=100
def line(t,f,c=(30,30,34),dy=1.35):
    global y; g.text((x,y),t,font=f,fill=c); y+=int(f.size*dy)
line('My map of Mangalore today',F(150)); line('3 km around your home',F(100,0),(90,90,96)); y+=70
def key(c,t,s,shape='box'):
    global y
    if shape=='box': g.rectangle([x,y+10,x+110,y+100],fill=c)
    elif shape=='line': g.line([x,y+55,x+110,y+55],fill=c,width=26)
    else: g.ellipse([x,y,x+110,y+110],fill=c)
    g.text((x+160,y),t,font=F(92),fill=(30,30,34)); g.text((x+160,y+108),s,font=F(74,0),fill=(90,90,96)); y+=250
key((140,122,106),f'Houses I have: {n3:,}','right place and size, looks are made up'); key((240,120,20),f'Lanes with no house: {round(gap/1000)} km','empty land, or houses are missing','line'); key((206,24,30),'Petrol pumps: 11 found','I have built none of them yet','dot'); key((235,150,150),'Petrol pumps just outside 3 km: 6','not all fit in this picture','dot')
y+=20; line('Petrol pumps I found',F(100))
for i,n,r,d in rows: line(f'{i}  {n}',F(80,0),dy=1.22); line(f'     {d} km from home',F(62,0),(110,110,116),1.5)
y+=30; line('Still to place on the map:',F(80)); [line(t,F(74,0),(60,60,66),1.3) for t in('Prabhu Service Station, Balmatta','Kapila Oils, near Pumpwell Circle','K.G. Bhat Service Station')]
g.text((x,H-150),'Map data: OpenStreetMap, Overture Maps, Google Open Buildings',font=F(56,0),fill=(120,120,126)); im.save(sys.argv[2],quality=88,optimize=True); print(im.size,'houses',n3,'gap km',round(gap/1000,1),'outside shown',off,[r for r in rows],'y end',y)
