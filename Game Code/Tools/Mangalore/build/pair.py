"""Before and now, side by side, with a small word on each picture. args: <scratch> <out.jpg> <width of one> before=<file>[:x0,y0,x1,y1] now=<file> [word=...] ..."""
import sys; sys.path.insert(0,sys.argv[1]+'/pylib'); from PIL import Image,ImageDraw,ImageFont
W=int(sys.argv[3]); H=int(W*.60); R=[]; cur={}
def fit(a):
    r=W/H; w,h=a.size
    if w/h>r: d=int((w-h*r)/2); a=a.crop((d,0,w-d,h))
    else: d=int((h-w/r)/2); a=a.crop((0,d,w,h-d))
    return a.resize((W,H),Image.LANCZOS)
for q in sys.argv[4:]:
    k,v=q.split('=',1)
    if k=='word': cur['word']=v; continue
    box=None
    if v.rsplit(':',1)[-1].count(',')==3: v,b=v.rsplit(':',1); box=tuple(int(t) for t in b.split(','))
    a=Image.open(v).convert('RGB'); a=a.crop(box) if box else a; cur[k]=fit(a)
    if k=='now': R.append(cur); cur={}
o=Image.new('RGB',(W*2+10,(H+10)*len(R)-10),(18,20,26)); d=ImageDraw.Draw(o); f=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',max(18,W//38))
for i,c in enumerate(R):
    y=i*(H+10); one='before' not in c
    if one: a=c['now'].resize((W*2+10,int((W*2+10)*.6))) if len(R)==1 else c['now']; o.paste(a,(0,y))
    else: o.paste(c['before'],(0,y)); o.paste(c['now'],(W+10,y))
    for x,t in ([(0,c.get('word','now'))] if one else [(0,'before'),(W+10,'now'+(' · '+c['word'] if 'word' in c else ''))]):
        b=d.textbbox((0,0),t,font=f); d.rounded_rectangle((x+14,y+14,x+34+b[2],y+26+b[3]),8,fill=(18,20,26)); d.text((x+24,y+18),t,font=f,fill=(239,159,39) if t!='before' else (235,235,235))
o.save(sys.argv[2],quality=90); print(o.size)
