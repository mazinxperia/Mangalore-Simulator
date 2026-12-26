"""Picture: outline of the real shapes (below 2 m) in grey, the simple solid blocks in red, seen from above. args: <pylib> <out.png>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
src=open(__file__.replace('a131_solid_check','a130_solid_tiles'),encoding='utf-8').read().split("F4=np.array")[0]; exec(compile(src,'a130','exec'))
from PIL import Image,ImageDraw
K=[]; seen=set()
for g,L in J.items():
    for e in sorted(L,key=lambda e:-e['n']):
        if e.get('coll') and e['mesh'] in SH and e['mesh'] not in seen: seen.add(e['mesh']); K.append((g,e))
pick=[]; cnt=collections.Counter()
for g,e in K:
    if cnt[g]<(14 if g=='Gates' else 6): cnt[g]+=1; pick.append((g,e))
S=170; W=12; im=Image.new('RGB',(S*W,(S+16)*((len(pick)+W-1)//W)),(250,250,248)); d=ImageDraw.Draw(im)
for i,(g,e) in enumerate(pick):
    q=SH[e['mesh']]; a=np.fromfile(OUT+f"inst/{e['file']}.bin",'<f4').reshape(e['n'],10+e['cd']); sc=float(np.median(a[:,7:10])); B=blocks(q,g,sc); P=samples(q,False); P=P[(P[:,2]*sc>18)&(P[:,2]*sc<200)][:,:2]; ox,oy=i%W*S,i//W*(S+16)+16
    A=np.concatenate([P]+[np.array([[b[0],b[2]],[b[1],b[3]]]) for b in B]) if B else P
    if not len(A): continue
    if g in TREE: c=np.array([(B[0][0]+B[0][1])/2,(B[0][2]+B[0][3])/2]); r=150/sc
    else: c=(A.min(0)+A.max(0))/2; r=max((A.max(0)-A.min(0)).max()/2,20)*1.08
    f=lambda p:(ox+S/2+(p[0]-c[0])/r*S/2,oy+S/2-(p[1]-c[1])/r*S/2)
    for p in P[::max(1,len(P)//2500)]:
        x,y=f(p)
        if ox<=x<ox+S and oy<=y<oy+S: d.point((x,y),(90,95,100))
    for b in B: x0,y0=f((b[0],b[3])); x1,y1=f((b[1],b[2])); d.rectangle([max(ox,x0),max(oy,y0),min(ox+S-1,x1),min(oy+S-1,y1)],outline=(205,40,30),width=2)
    d.text((ox+3,oy-14),f"{g} {e['mesh'].split('/')[-1][:18]}",fill=(20,20,20))
im.save(sys.argv[2]); print(im.size,len(pick))
