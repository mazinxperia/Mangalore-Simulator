import sys,json,os; sys.path.insert(0,sys.argv[1]); from PIL import Image,ImageDraw
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=json.load(open(P+'/Saved/Shots/heights.json')); k=int(sys.argv[3]); ims=[]
for top,G in d['maps'].items():
    H,W=len(G),len(G[0]); im=Image.new('RGB',(W*k,H*k)); g=ImageDraw.Draw(im); zs=sorted(c[0] for r in G for c in r if c); lo,hi=zs[len(zs)//50],zs[-len(zs)//50-1]
    for j,r in enumerate(G):
        for i,c in enumerate(r):
            if c is None: continue
            t=max(0,min(1,(c[0]-lo)/max(hi-lo,.01))); h=c[1]*47%60; g.rectangle([i*k,(H-1-j)*k,i*k+k,(H-1-j)*k+k],fill=(int(40+190*t)+h//3,int(60+150*t),int(200-150*t)+h//2))
    for q in range(0,W,int(round(5/d['st']))): g.line([(q*k,0),(q*k,H*k)],fill=(0,0,0)); g.text((q*k+2,2),str(round(d['x0']+q*d['st'])),fill=(255,255,255))
    for q in range(0,H,int(round(5/d['st']))): g.line([(0,(H-1-q)*k),(W*k,(H-1-q)*k)],fill=(0,0,0)); g.text((2,(H-1-q)*k+1),str(round(d['y0']+q*d['st'])),fill=(255,255,255))
    for q in range(int(2.5/d['st']),W,int(round(5/d['st']))):
        for s in range(int(2.5/d['st']),H,int(round(5/d['st']))):
            c=G[s][q]; c and g.text((q*k-10,(H-1-s)*k-5),f'{c[0]:.2f}',fill=(255,255,0))
    g.text((4,H*k-14),f'from {top}: {lo:.2f}..{hi:.2f}',fill=(255,255,255)); ims.append(im)
o=Image.new('RGB',(sum(i.size[0] for i in ims)+8*len(ims),ims[0].size[1])); x=0
for i in ims: o.paste(i,(x,0)); x+=i.size[0]+8
o.save(sys.argv[2],quality=92); print(o.size)
