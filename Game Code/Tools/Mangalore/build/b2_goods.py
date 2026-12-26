"""What you see inside open shops: eight kinds of full shelves, painted by script (no photos). -> tex/T_MG_Goods_D.png"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from PIL import Image,ImageDraw,ImageFilter; import colorsys
S=768; O=Image.new('RGB',(S*4,S*2)); rg=np.random.default_rng(12)
def col(h=None,s=(.45,.95),v=(.35,.95)): return tuple(int(c*255) for c in colorsys.hsv_to_rgb(rg.random() if h is None else (h+rg.normal(0,.03))%1,rg.uniform(*s),rg.uniform(*v)))
def pack(d,x,y,w,h,k):
    c=col()
    if k=='box': d.rectangle([x,y-h,x+w,y],fill=c); c2=col(); d.rectangle([x+w*.12,y-h*.78,x+w*.88,y-h*.45],fill=c2); d.line([x+w,y-h,x+w,y],fill=tuple(int(v*.45) for v in c),width=2); d.rectangle([x+w*.2,y-h*.3,x+w*.8,y-h*.22],fill=(235,235,225))
    elif k=='bottle': d.rounded_rectangle([x,y-h*.72,x+w,y],w*.25,fill=c); d.rectangle([x+w*.33,y-h,x+w*.67,y-h*.7],fill=tuple(int(v*.7) for v in c)); d.rectangle([x,y-h*.5,x+w,y-h*.2],fill=(238,236,225))
    elif k=='jar': d.rounded_rectangle([x,y-h,x+w,y],w*.2,fill=col(.08,(.4,.9),(.4,.9))); d.rectangle([x-1,y-h,x+w+1,y-h*.82],fill=col(0.,(.6,.95),(.5,.8)))
    elif k=='pill': d.rectangle([x,y-h,x+w,y],fill=(236,238,236)); d.rectangle([x,y-h,x+w,y-h*.6],fill=c)
def shelves(d,ox,oy,rows,k,wmin,wmax,hf=(.55,.9),back=(74,66,58)):
    d.rectangle([ox,oy,ox+S,oy+S],fill=back); H=S/rows
    for r in range(rows):
        y=oy+(r+1)*H-8; d.rectangle([ox,oy+r*H,ox+S,oy+r*H+H*.25],fill=tuple(int(v*.55) for v in back)); x=ox+3
        while x<ox+S-wmin:
            w=rg.uniform(wmin,wmax); h=H*rg.uniform(*hf); n=int(rg.integers(1,4)); st=rg.bit_generator.state
            for _ in range(n):
                if x+w>ox+S-2: break
                rg.bit_generator.state=st; pack(d,x,y,w-2,h,k); x+=w
            x+=rg.uniform(0,3); rg.random()
        d.rectangle([ox,y,ox+S,y+8],fill=(150,140,124)); d.rectangle([ox,y+6,ox+S,y+8],fill=(70,62,52))
d=ImageDraw.Draw(O); C=lambda i:((i%4)*S,(i//4)*S)
shelves(d,*C(0),6,'box',26,58); shelves(d,*C(1),6,'bottle',18,32,(.6,.92),(60,62,70)); shelves(d,*C(2),9,'pill',18,44,(.4,.75),(190,196,196)); shelves(d,*C(4),5,'jar',36,62,(.5,.8),(96,70,46))
x,y=C(3); d.rectangle([x,y,x+S,y+S],fill=(110,100,92))                              # clothes on hangers and folded piles
for r,h in((0,.46),(1,.46)):
    y0=y+r*S*.5; d.rectangle([x,y0+10,x+S,y0+16],fill=(190,190,190)); q=x
    while q<x+S-20: w=rg.uniform(16,34); c=col(); hh=S*h*rg.uniform(.7,.95); d.polygon([(q,y0+26),(q+w,y0+26),(q+w*1.1,y0+hh),(q-w*.1,y0+hh)],fill=c); [d.line([(q+w*f,y0+30),(q+w*f,y0+hh-4)],fill=tuple(int(v*.72) for v in c),width=2) for f in(.3,.62)]; q+=w+1
x,y=C(5); d.rectangle([x,y,x+S,y+S],fill=(58,44,34))                                  # fruit and vegetables in steps
for r in range(6):
    y1=y+S*(.12+.155*r); q=x
    while q<x+S-30:
        w=rg.uniform(80,150); h=float(rg.choice([.02,.08,.13,.28,.33,.0,.75])); 
        for _ in range(110): a=q+rg.uniform(4,w-4); b=y1+rg.uniform(2,S*.13); t=rg.uniform(9,14); cc=col(h,(.7,.95),(.5,.95)); d.ellipse([a-t,b-t,a+t,b+t],fill=cc); d.ellipse([a-t*.5,b-t*.7,a-t*.05,b-t*.2],fill=tuple(min(255,v+50) for v in cc))
        d.rectangle([q,y1+S*.135,q+w,y1+S*.152],fill=(126,88,52)); q+=w+4
x,y=C(6); d.rectangle([x,y,x+S,y+S],fill=(226,228,230))                               # phones and posters
for r in range(3):
    for c in range(5): a,b=x+18+c*150,y+20+r*250; k=col(); d.rounded_rectangle([a,b,a+126,b+216],10,fill=k); d.rounded_rectangle([a+34,b+40,a+92,b+168],8,fill=(18,18,22)); d.rectangle([a+38,b+48,a+88,b+158],fill=col()); d.rectangle([a+14,b+182,a+112,b+198],fill=(245,245,240))
x,y=C(7); d.rectangle([x,y,x+S,y+S],fill=(84,60,40))                                  # hanging packets, ropes, steel pots
for c in range(15):
    a=x+8+c*51; k=col()
    for r in range(13): b=y+10+r*44; d.rounded_rectangle([a,b,a+40,b+40],5,fill=k if (c+r)%5 else col()); d.rectangle([a+6,b+12,a+34,b+24],fill=(240,236,220))
for c in range(9): a,b=x+20+c*84,y+S-92; d.ellipse([a,b,a+76,b+84],fill=(168,170,172)); d.ellipse([a+12,b+10,a+44,b+40],fill=(222,224,226)); d.rectangle([a+4,b+4,a+72,b+14],fill=(120,122,124))
A=np.asarray(O.filter(ImageFilter.GaussianBlur(.8))).astype(float); yy=np.linspace(0,1,S); sh=np.tile(1.06-.42*yy**1.4,2)[:,None,None]; A=A*sh+rg.normal(0,5,A.shape); O=Image.fromarray(A.clip(0,255).astype('u1')).resize((4096,2048),Image.LANCZOS); O.save(OUT+'tex/T_MG_Goods_D.png'); O.resize((1400,700)).save(sys.argv[2],quality=86); say('ok')
