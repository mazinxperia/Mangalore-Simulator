"""draws Saved/Shots/walk_map.json from above: colour = height, red = could fall deep, magenta = no ground. args: <pylib> <out.jpg>"""
import sys,json,os; sys.path.insert(0,sys.argv[1]); from PIL import Image,ImageDraw
import numpy as np
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=json.load(open(P+'/Saved/Shots/walk_map.json')); st=d['step']; c=np.array(d['cells'],float); x,y,z=c[:,0]*st,c[:,1]*st,c[:,2]; k=6; x0,x1,y0,y1=x.min()-6,x.max()+6,y.min()-6,y.max()+6; W,H=int((x1-x0)*k),int((y1-y0)*k); im=Image.new('RGB',(W,H),(24,24,28)); g=ImageDraw.Draw(im)
def col(v): t=max(0,min(1,(v+9)/12)); return (int(60+180*t),int(110+90*(1-abs(2*t-1))),int(220-170*t)) if v<4 else (230,230,120)
for a,b,h in sorted(zip(x,y,z),key=lambda q:q[2]): px,py=(a-x0)*k,(y1-b)*k; g.rectangle([px,py,px+st*k,py+st*k],fill=col(h))
for a,b,h,l in d['drops']: px,py=(a-x0)*k,(y1-b)*k; g.ellipse([px-6,py-6,px+6,py+6],outline=(255,40,40),width=3)
for a,b,h in d['holes']: px,py=(a-x0)*k,(y1-b)*k; g.rectangle([px-1,py-1,px+2,py+2],fill=(255,0,255))
for v in range(int(x0//20)*20,int(x1)+1,20): g.line([((v-x0)*k,0),((v-x0)*k,H)],fill=(70,70,80)); g.text(((v-x0)*k+2,2),str(v),fill=(255,255,255))
for v in range(int(y0//20)*20,int(y1)+1,20): g.line([(0,(y1-v)*k),(W,(y1-v)*k)],fill=(70,70,80)); g.text((2,(y1-v)*k+2),str(v),fill=(255,255,255))
im.thumbnail((1700,1500)); im.save(sys.argv[2],quality=90); print(im.size,'x',x0,x1,'y',y0,y1,'z',z.min(),z.max())
import collections; print('drops',[(a,b,h,l) for a,b,h,l in d['drops']][:40]); q=collections.Counter((round(a/10)*10,round(b/10)*10,round(h)) for a,b,h in d['holes']); print('holes near',q.most_common(40))
