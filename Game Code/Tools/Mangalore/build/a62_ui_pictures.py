"""Pictures for the screen: logo, outline map, small map parts, pins, keys, menu icons, backgrounds. All drawn here from lines; the backgrounds come from Docs/Pictures.
python a62_ui_pictures.py <pylib> [logo] [parts] [keys] [icons] [back] [map] [tiles] [field] [sheet] [out=<folder>] [px=64]     (no word = everything)
-> SourceFiles/Mangalore/ui. White parts are pure white, so Unreal can tint them (orange when the mouse is over them). Accent: #EF9F27."""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter
A_=[a for a in sys.argv[2:] if '=' not in a]; O_=dict(a.split('=',1) for a in sys.argv[2:] if '=' in a); UI=O_.get('out',OUT+'ui/').rstrip('/')+'/'; os.makedirs(UI,exist_ok=True); PX=int(O_.get('px',64)); want=lambda w:not A_ or w in A_
W_=(255,255,255); OR=(0xEF,0x9F,0x27); INK=(18,20,24); FONT='C:/Users/YOUR-NAME/Epic Games/UE_5.9/Engine/Content/Slate/Fonts/Roboto-%s.ttf'       # Roboto (Apache licence) is also the writing font of the game screen
rad=math.radians; hexc=lambda c:'#%02X%02X%02X'%tuple(c)
# ---------------------------------------------------------------- drawing kit: one drawing gives a PNG of any size and an SVG. x right, y down, angles clockwise
class Pa:
    """a pen path: M start, L line, A arc round (cx,cy) from angle a to b, Z closed"""
    def __init__(s,*p): s.c=[('M',float(p[0]),float(p[1]))]; s.z=False; s.L(*p[2:])
    def L(s,*p): s.c+=[('L',float(p[i]),float(p[i+1])) for i in range(0,len(p),2)]; return s
    def A(s,cx,cy,r,a,b,ry=None): s.c.append(('A',float(cx),float(cy),float(r),float(a),float(b),float(ry or r))); return s
    def Z(s): s.z=True; return s
    def at(s,k=1.,dx=0.,dy=0.):
        q=Pa(0,0); q.z=s.z; q.c=[(c[0],c[1]*k+dx,c[2]*k+dy) if c[0]!='A' else ('A',c[1]*k+dx,c[2]*k+dy,c[3]*k,c[4],c[5],c[6]*k) for c in s.c]; return q
    def pts(s,step=2.):
        o=[]
        for c in s.c:
            if c[0]!='A': o.append(c[1:3])
            else:
                _,x,y,r,a,b,ry=c; n=max(4,int(abs(rad(b-a))*max(r,ry)/step)+1); t=np.radians(np.linspace(a,b,n)); q=np.stack([x+r*np.cos(t),y+ry*np.sin(t)],1).tolist(); o+=q[1:] if o and math.hypot(o[-1][0]-q[0][0],o[-1][1]-q[0][1])<1e-6 else q
        if s.z: o.append(o[0])
        return np.array(o,float)
    def d(s):
        o=[]; e=None; f=lambda v:('%.2f'%v).rstrip('0').rstrip('.')
        for c in s.c:
            if c[0]!='A': o.append('%s%s %s'%(c[0],f(c[1]),f(c[2]))); e=c[1:3]; continue
            _,x,y,r,a,b,ry=c; p=lambda t:(x+r*math.cos(rad(t)),y+ry*math.sin(rad(t))); q=p(a)
            if e is None or math.hypot(e[0]-q[0],e[1]-q[1])>1e-3: o.append('L%s %s'%(f(q[0]),f(q[1])))
            for u,v in(((a,(a+b)/2),((a+b)/2,b)) if abs(b-a)>180 else ((a,b),)): e=p(v); o.append('A%s %s 0 %d %d %s %s'%(f(r),f(ry),abs(v-u)>180,v>u,f(e[0]),f(e[1])))
        return ''.join(o)+('Z' if s.z else '')
def circ(x,y,r,ry=None): return Pa(x+r,y).A(x,y,r,0,360,ry).Z()
def rrect(x,y,w,h,r): return Pa(x+r,y).L(x+w-r,y).A(x+w-r,y+r,r,-90,0).L(x+w,y+h-r).A(x+w-r,y+h-r,r,0,90).L(x+r,y+h).A(x+r,y+h-r,r,90,180).L(x,y+r).A(x+r,y+r,r,180,270).Z()
def cover(P,lw,W,H):
    """exact soft-edged coverage of a line with round ends"""
    a=np.zeros((H,W),np.float32); p=lw/2+1.
    for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]):
        i0,i1=max(0,int(min(x0,x1)-p)),min(W,int(max(x0,x1)+p)+2); j0,j1=max(0,int(min(y0,y1)-p)),min(H,int(max(y0,y1)+p)+2)
        if i0>=i1 or j0>=j1: continue
        xx=np.arange(i0,i1)[None]+.5-x0; yy=np.arange(j0,j1)[:,None]+.5-y0; dx,dy=x1-x0,y1-y0; t=np.clip((xx*dx+yy*dy)/max(dx*dx+dy*dy,1e-9),0,1); q=a[j0:j1,i0:i1]; np.maximum(q,np.clip(lw/2+.5-np.hypot(xx-t*dx,yy-t*dy),0,1),out=q)
    return a
def area(P,W,H,ss=8):
    im=Image.new('L',(W*ss,H*ss),0); ImageDraw.Draw(im).polygon([(x*ss,y*ss) for x,y in P],fill=255); return np.asarray(im.reduce(ss),np.float32)/255
class Art:
    def __init__(s,w,h): s.w,s.h,s.it=w,h,[]
    def line(s,p,lw,col=W_,a=1.,clip=None): s.it+=[('line',q,lw,col,a,clip) for q in(p if isinstance(p,list) else [p])]; return s
    def fill(s,p,col=W_,a=1.): s.it+=[('fill',q,0,col,a,None) for q in(p if isinstance(p,list) else [p])]; return s
    def cut(s,p): s.it.append(('cut',p,0,W_,1.,None)); return s
    def text(s,x,y,t,size,font='Light',col=W_,a=1.): s.it.append(('text',(x,y,t,font),size,col,a,None)); return s
    def png(s,k=1.,ss=8):
        W,H=round(s.w*k),round(s.h*k); C=np.zeros((H,W,3),np.float32); T=np.zeros((H,W),np.float32)
        for kind,p,lw,col,al,clip in s.it:
            if kind=='text':
                x,y,t,f=p; q=6; im=Image.new('L',(W*q,H*q),0); ImageDraw.Draw(im).text((x*k*q,y*k*q),t,font=ImageFont.truetype(FONT%f,round(lw*k*q)),fill=255,anchor='mm'); m=np.asarray(im.reduce(q),np.float32)/255
            else: P=p.at(k).pts(); m=cover(P,lw*k,W,H) if kind=='line' else area(P,W,H,ss)
            if clip is not None: m=m*area(clip.at(k).pts(),W,H,ss)
            if kind=='cut': T*=1-m; continue
            m=m*al; n=m+T*(1-m); C=np.where(n[...,None]>0,(np.array(col,np.float32)*m[...,None]+C*(T*(1-m))[...,None])/np.maximum(n,1e-6)[...,None],C); T=n
        empty=T<=0; C[empty]=np.array(W_ if not any(i[3]==INK for i in s.it) else INK,np.float32); return Image.fromarray(np.dstack([C,T*255]).round().clip(0,255).astype(np.uint8),'RGBA')
    def svg(s,title=''):
        o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %g %g" width="%g" height="%g">'%(s.w,s.h,s.w,s.h),'<title>%s</title>'%title]; n=0
        for kind,p,lw,col,al,clip in s.it:
            c=''
            if clip is not None: n+=1; o.append('<clipPath id="c%d"><path d="%s"/></clipPath>'%(n,clip.d())); c=' clip-path="url(#c%d)"'%n
            op='' if al>=1 else ' opacity="%g"'%al
            o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"%s%s/>'%(p.d(),hexc(col),lw,op,c) if kind=='line' else '<path d="%s" fill="%s"%s/>'%(p.d(),hexc(col),op))
        return '\n'.join(o+['</svg>\n'])
def save(im,name): im.save(UI+name,optimize=im.size[0]*im.size[1]<9e6); say(name,im.size[0],'x',im.size[1],'%.0f KB'%(os.path.getsize(UI+name)/1024)); return im
# ---------------------------------------------------------------- own letters of one line (height of a small letter = 100, foot line y = 0): path list, width, left side, right side (s straight, o round, d slanted)
def glyph(c):
    O=circ(50,-50,50); arch=Pa(0,-56).A(44,-56,44,180,360).L(88,0)
    return dict(M=([Pa(0,0,0,-146,63,-46,126,-146,126,0)],126,'s','s'),a=([O,Pa(100,-100,100,0)],100,'o','s'),n=([Pa(0,-100,0,0),arch],88,'s','s'),g=([O,Pa(100,-100,100,0).A(50,0,50,0,148)],100,'o','s'),l=([Pa(0,-150,0,0)],0,'s','s'),o=([O],100,'o','o'),
        r=([Pa(0,-100,0,0),Pa(0,-56).A(44,-56,44,180,302)],64,'s','r'),e=([Pa(0,-50,100,-50).A(50,-50,50,0,-316)],100,'o','o'),N=([Pa(0,0,0,-146,98,0,98,-146)],98,'s','s'),S=([Pa(40+35*math.cos(rad(-30)),-111+35*math.sin(rad(-30))).A(40,-111,35,-30,-270).A(40,-38,38,-90,150)],78,'o','o'),
        t=([Pa(0,-136,0,-24).A(24,-24,24,180,96),Pa(-20,-100,26,-100)],24,'d','d'),h=([Pa(0,-150,0,0),arch],88,'s','s'),k=([Pa(0,-150,0,0),Pa(64,-100,0,-36),Pa(23,-59,68,0)],66,'s','d'),y=([Pa(0,-100,43,0),Pa(86,-100,22,49)],86,'d','d'),
        C=([Pa(73+73*math.cos(rad(-42)),-73+73*math.sin(rad(-42))).A(73,-73,73,-42,-318)],126,'o','o'),i=([Pa(0,-100,0,0),Pa(0,-137,0,-136.9)],0,'s','s')).get(c)
GAP=dict(ss=40,so=30,os=30,oo=22,rs=24,ro=16,sd=26,ds=26,od=18,do=14,dd=12,rd=10,sr=40)
def word(t,x,y,k,extra=0.):
    """-> list of paths, end x"""
    P=[]; last=None
    for c in t:
        if c==' ': x+=(62+extra)*k; last=None; continue
        g,w,l,r=glyph(c); x+=(GAP.get(last+l,24)+extra)*k if last else 0; P+=[q.at(k,x,y) for q in g]; x+=w*k; last=r
    return P,x
def emblem(a,x,y,s,lw):
    """thin circle; one line with a tile-roof house and the three towers; a palm; two waves. x,y = corner, s = size, lw = line in points of 512"""
    k=s/512.; w=lw*k; R=252-lw/2; ex=lambda yy,m=0:math.sqrt((R-m)**2-(yy-256)**2); g=340; D=lambda p,c=W_:a.line([v.at(k,x,y) for v in(p if isinstance(p,list) else [p])],w,c)
    D(circ(256,256,R)); D([Pa(256-ex(g),g,70,g,70,292,102,264,134,292,134,g,170,g,170,196).A(180,196,10,180,270).L(216,186),Pa(216,g,216,126).A(226,126,10,180,270).L(260,116).A(260,126,10,270,360).L(270,g),Pa(270,154,306,154).A(306,164,10,270,360).L(316,g,256+ex(g),g)])
    tx,ty=530+150*math.cos(rad(213)),g+4+150*math.sin(rad(213)); D(Pa(530+150*math.cos(rad(181.5)),g).A(530,g+4,150,181.5,213))
    for d in(-1,1): D([Pa(tx,ty).A(tx+d*24,ty+4,24.3,*((-10,-172) if d<0 else (190,352))),Pa(tx,ty).A(tx+d*62,ty-2,62,*((0,-52) if d<0 else (180,232)))])
    for yy,am,m,sg in((388,10,30,1),(430,8,54,-1)): n=np.linspace(256-ex(yy,m),256+ex(yy,m),90); D(Pa(*np.stack([n,yy-sg*am*np.cos((n-256)/112*2*math.pi)],1).ravel().tolist()),OR)
if want('logo'):
    a=Art(2048,600); emblem(a,20,44,512,8.5); x0=612; P,x1=word('Mangalore',x0,300,1.375); a.line(P,10.5); P2,x2=word('NorthernSky City',x0+1,484,.415,40.); a.line(P2,5.4,OR); say('logo: word to',round(x1),'small line to',round(x2))
    save(a.png(),'logo_mangalore.png'); save(a.png(640/2048),'logo_mangalore_640.png');                        # 640 = real size in the menu on the 2560 x 1600 screen, sharper than a shrunk big one
    open(UI+'logo_mangalore.svg','w',encoding='utf-8').write(a.svg('Mangalore - NorthernSky City'))
    a=Art(512,512); emblem(a,0,0,512,8.5); save(a.png(),'logo_emblem.png'); open(UI+'logo_emblem.svg','w',encoding='utf-8').write(a.svg('Mangalore emblem'))
# ---------------------------------------------------------------- small map parts
if want('parts'):
    n=1024; r=np.hypot(*np.meshgrid(*[(np.arange(n)+.5)/n*2-1]*2)); t=np.clip((r-.78)/(.985-.78),0,1); m=1-t*t*(3-2*t); save(Image.fromarray(np.dstack([np.full((n,n,3),255.),m*255]).round().astype(np.uint8),'RGBA'),'map_mask_round.png')
    a=Art(128,128); q=Pa(64,14,106,110,64,88,22,110).Z(); a.fill(q,OR).line(q,7,W_); save(a.png(),'map_arrow.png')                       # looks up = north; turning point = middle of the picture
    a=Art(64,64); a.fill(Pa(32,3,39,17,25,17).Z(),OR).line(Pa(32,4.5,37.5,16,26.5,16).Z(),2,OR).line(Pa(23,56,23,27,41,56,41,27),3.2); save(a.png(),'map_north.png')
    def pin(name,sym,full=False):
        a=Art(128,128); h=math.degrees(math.acos(42/70.)); q=Pa(64+42*math.cos(rad(90-h)),50+42*math.sin(rad(90-h))).A(64,50,42,90-h,-270+h).L(64,120).Z(); a.fill(q,OR if full else INK,1. if full else .72).line(q,5.5); sym(a); save(a.png(),name)       # the point of the pin is at (64,120) of 128
    pin('pin_home.png',lambda a:a.line([Pa(41,52,64,31,87,52),Pa(48,48,48,69,80,69,80,48)],6),True)
    pin('pin_petrol.png',lambda a:a.line([rrect(43,30,25,40,4),Pa(38,70,73,70),Pa(49,43,62,43),Pa(68,51,72,51).A(72,55,4,-90,0).L(76,61).A(80.5,61,4.5,180,0).L(85,43,77,35)],5))
    pin('pin_station.png',lambda a:a.line([rrect(46,27,36,37,9),Pa(46,47,82,47),Pa(53,65,46,74),Pa(75,65,82,74)],5).line([Pa(55,55.5,55.1,55.5),Pa(73,55.5,73.1,55.5)],6.5))
    pin('pin_place.png',lambda a:a.fill(circ(64,50,13),OR))
# ---------------------------------------------------------------- keys (64 high) and menu icons (64 x 64), white lines only
def key(t,w,size=28): a=Art(w,64); return a.line(rrect(2.5,2.5,w-5,59,14),2.2).text(w/2,32.5,t,size)
KEYS=dict(w=lambda:key('W',64,30),a=lambda:key('A',64,30),s=lambda:key('S',64,30),d=lambda:key('D',64,30),m=lambda:key('M',64,30),t=lambda:key('T',64,30),e=lambda:key('E',64,30),shift=lambda:key('Shift',112,26),space=lambda:key('Space',188,26),esc=lambda:key('Esc',84,26),
    mouse=lambda:Art(46,64).line(rrect(3,2.5,40,59,20),2.2).line(Pa(23,14,23,24),2.6),wheel=lambda:Art(46,64).line(rrect(3,2.5,40,59,20),2.2).line(Pa(23,17,23,25),2.6).line([Pa(18.5,11.5,23,7.5,27.5,11.5),Pa(18.5,30.5,23,34.5,27.5,30.5)],2.))
if want('keys'):
    for k_,f in KEYS.items(): save(f().png(PX/64),'key_%s.png'%k_)
def gear(n=8,ro=24.,ri=18.):
    p=[]
    for i in range(n):
        c=360/n*i-90
        for r,o in((ri,-13.5),(ro,-8.),(ro,8.),(ri,13.5)): p+=[32+r*math.cos(rad(c+o)),32+r*math.sin(rad(c+o))]
    return Pa(*p).Z()
def drop(x,y,r,tip): h=math.degrees(math.acos(r/(tip-y))); return Pa(x+r*math.cos(rad(90-h)),y+r*math.sin(rad(90-h))).A(x,y,r,90-h,-270+h).L(x,tip).Z()
_pad=Pa(20,19,44,19).A(44,31,12,-90,-8).L(59,42).A(52.6,43.6,6.6,-12,140).L(40.5,40,23.5,40).A(11.4,43.6,6.6,40,192).L(8.1,29.3).A(20,31,12,188,270).Z(); dot=lambda x,y:Pa(x,y,x+.05,y)
ICON=dict(play=lambda a,l:a.line(Pa(22,14,51,32,22,50).Z(),l),map=lambda a,l:a.line([Pa(9,17,24.5,11,39.5,17,55,11,55,47,39.5,53,24.5,47,9,53).Z(),Pa(24.5,11,24.5,47),Pa(39.5,17,39.5,53)],l),pin=lambda a,l:a.line([drop(32,25.5,17.5,57),circ(32,25.5,6.5)],l),
    settings=lambda a,l:a.line([gear(),circ(32,32,8)],l),controls=lambda a,l:a.line([rrect(5,16,54,33,7),Pa(23,41,41,41)],l).line([dot(x,y) for y,X in((25,(14,23,32,41,50)),(33,(14,23,32,41,50))) for x in X],l*1.5),
    sound=lambda a,l:a.line([Pa(8,25,18,25,30,14.5,30,49.5,18,39,8,39).Z(),Pa(32+12*math.cos(rad(-45)),32+12*math.sin(rad(-45))).A(32,32,12,-45,45),Pa(32+22*math.cos(rad(-48)),32+22*math.sin(rad(-48))).A(32,32,22,-48,48)],l),
    graphics=lambda a,l:a.line([rrect(7,12,50,40,7),circ(20.5,25,4.5),Pa(8.5,47,24,34,33,42,44,30,55.5,41)],l),world=lambda a,l:a.line([circ(32,32,24),circ(32,32,10.5,24),Pa(8,32,56,32),Pa(11.6,20,52.4,20),Pa(11.6,44,52.4,44)],l),
    game=lambda a,l:a.line([_pad,Pa(21,24.5,21,34.5),Pa(16,29.5,26,29.5)],l).line([dot(41,32.5),dot(46.5,26.5)],l*1.7),screen=lambda a,l:a.line([rrect(6,10,52,35,6),Pa(32,45,32,54),Pa(21,54,43,54)],l),
    quit=lambda a,l:a.line([Pa(32+20*math.cos(rad(-54)),34+20*math.sin(rad(-54))).A(32,34,20,-54,234),Pa(32,8,32,31)],l),back=lambda a,l:a.line([Pa(53,32,12,32),Pa(28,16,12,32,28,48)],l))
if want('icons'):
    for k_,f in ICON.items(): a=Art(64,64); f(a,2.4); save(a.png(PX/64),'icon_%s.png'%k_)
# ---------------------------------------------------------------- outline map: same data and same place rule as a21_game_map.py: u = (x+E)/(2E), v = (E-y)/(2E), E = 5080 m, home = middle
SIDE=2*E; ROADW=dict(trunk=4.6,primary=4.2,secondary=3.6,tertiary=2.9,unclassified=2.1,residential=2.1,living_street=1.9,service=1.7,unknown=1.7,track=1.2,pedestrian=1.2,footway=1.1,path=1.1,steps=1.1,cycleway=1.1)
def cut_lines(P,w,step=4.):
    """a line of points -> short pieces x0,y0,x1,y1,half width"""
    P=np.asarray(P,float); d=np.hypot(*np.diff(P,axis=0).T); k=d>1e-6; A,B_,d=P[:-1][k],P[1:][k],d[k]; n=np.maximum(1,np.ceil(d/step).astype(int)); r=np.repeat(np.arange(len(d)),n); t=np.concatenate([np.arange(m) for m in n])/n[r] if len(d) else np.zeros(0); D_=(B_-A)[r]; a=A[r]+D_*t[:,None]; return np.c_[a,a+D_/n[r][:,None],np.full(len(r),w/2)]
def thin_out(P,tol):
    """Douglas-Peucker for a closed ring"""
    P=np.asarray(P,float); keep=np.zeros(len(P),bool); keep[[0,len(P)-1]]=True; st=[(0,len(P)-1)]
    while st:
        i,j=st.pop()
        if j-i<2: continue
        a,b=P[i],P[j]; q=P[i+1:j]; ab=b-a; l=math.hypot(*ab); d=np.abs(ab[0]*(q[:,1]-a[1])-ab[1]*(q[:,0]-a[0]))/l if l>1e-9 else np.hypot(*(q-a).T); m=int(d.argmax())
        if d[m]>tol: keep[i+1+m]=True; st+=[(i,i+1+m),(i+1+m,j)]
    return P[keep]
def rings(mask,x0,y1,st):
    """outlines of the areas in a picture (row 0 = north) in metres"""
    from rasterio.features import shapes; from rasterio.transform import Affine
    return [np.asarray(r) for g,v in shapes(mask.astype(np.uint8),mask=mask,transform=Affine(st,0,x0,0,-st,y1)) for r in g['coordinates']]
def home_parts():
    """NorthernSky itself from its own models: towers and clubhouse (as houses), podium, pool, courts, entrance road and ramp"""
    J=json.load(open(PRJ+'SourceFiles/Layout/placements.json')); S,H=.25,260.; n=int(2*H/S); G={}
    def rot(q,v): u=q[:3]; return v+2*np.cross(u,np.cross(u,v)+q[3]*v)
    for lab,grp,names in(('tower','Towers_Floors',('SM_Floor_Typical_','SM_Ground_Floor')),('club','Clubhouse',('SM_Back_Building','SM_Front_Building','SM_Club_Hall_')),('podium','Podium',('SM_Podium_Deck',)),('pool','Pool',('SM_Pool_Water_Surface','SM_Kids_Pool_Water')),('court','Courts',('SM_Basketball_Court','SM_Football_Court')),('way','Gate',('SM_Entrance_Centre_Line',)),('ramp','Ramps',('SM_Ramp_1_Up',))):
        M=glb_load(MOD+grp+'.glb'); im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); pt=[]; seen=set()
        for nm,L in J['place'].get(grp,{}).items():
            for part in J['parts'].get(nm,[]):
                if not part.startswith(names): continue
                for _,P,F in M.get(part,[]):
                    U=np.stack([P[:,0],P[:,2],P[:,1]],1)*100.
                    for v in L:
                        q=(part,round(v[0]),round(v[1]))
                        if q in seen: continue
                        seen.add(q); w=rot(np.array(v[3:7]),U*np.array(v[7:10]))+np.array(v[:3]); X=np.c_[w[:,0]/100,-w[:,1]/100]; pt.append(X); I=((X-[-H,H])*[1/S,-1/S])[F].reshape(-1,6)
                        for t in np.unique(I.round(1),axis=0): d.polygon(t.tolist(),fill=1,outline=1)
        G[lab]=(np.asarray(im)>0,np.concatenate(pt) if pt else np.zeros((0,2)))
    R=lambda q,tol: [thin_out(r,tol) for r in rings(G[q][0],-H,H,S) if len(r)>8]
    from scipy.ndimage import gaussian_filter1d as gf
    def middle(P,st=5.):
        """middle line of a long strip"""
        m=P.mean(0); ax=np.linalg.svd(P-m,full_matrices=False)[2][0]; t=(P-m)@ax; q=(P-m)@np.array([-ax[1],ax[0]]); b=np.floor((t-t.min())/st); u=np.unique(b)[1:-1]; c=np.array([(q[b==i].min()+q[b==i].max())/2 for i in u]); return m+np.outer(t.min()+(u+.5)*st,ax)+np.outer(gf(c,1.,mode='nearest'),[-ax[1],ax[0]])
    way,up=middle(G['way'][1]),middle(G['ramp'][1]); way=way if way[0,0]<way[-1,0] else way[::-1]; up=up if up[0,1]>up[-1,1] else up[::-1]; return dict(house=R('tower',.5)+R('club',.6),thin=R('podium',.8)+R('pool',.4)+R('court',.4),road=[np.concatenate([way,up])])
_geo={}
def geo():
    """everything to draw, in metres"""
    if _geo: return _geo
    r0=np.load(OUT+'roads.npz',allow_pickle=True); X,Y,I,off,C,CL,NX,NY,sh=[r0[q] for q in('X','Y','I','off','C','CL','NX','NY','sh')]; px,py=X[I]+NX*sh,Y[I]+NY*sh; cm=np.load(OUT+'compound.npy'); gone=set(json.load(open(OUT+'drop_segs.json'))); road=[]; path=[]; kind={}
    inside=cm[((E-py)/ST).round().astype(int).clip(0,N-1),((px+E)/ST).round().astype(int).clip(0,N-1)]&(np.hypot(px,py)<330); far=(np.abs(px)>E+40)|(np.abs(py)>E+40)
    for s in range(len(C)):
        c=str(CL[C[s]])
        i=slice(off[s],off[s+1])
        if c=='rail' or s in gone or (ROADW[c]<2.5 and inside[i].mean()>.3): continue                                     # mapped lanes inside NorthernSky: there stands the podium
        ok=~far[i]; q=np.c_[px[i],py[i]]; e=np.flatnonzero(np.diff(np.r_[False,ok,False].astype(int)))
        for a,b in zip(e[::2],e[1::2]):
            if b-a>1: (path if ROADW[c]<1.5 else road).append(cut_lines(q[a:b],ROADW[c])); kind.setdefault(c,[]).append(cut_lines(q[a:b],0.,20.))
    p=np.load(OUT+'plan.npz'); k=(p['arch']>=0)&(p['a']*p['b']>16); H=home_parts(); big=np.concatenate([q for q in road if q[0,4]>1.3])
    for q in H['road']: j=np.hypot(big[:,0]-q[0,0],big[:,1]-q[0,1]).argmin(); road.append(cut_lines(np.r_[big[j:j+1,:2],q],1.9))        # the entrance road starts at the service road
    from scipy.ndimage import gaussian_filter1d as gf
    wm=np.unpackbits(np.load(OUT+'water.npz')['mask'],count=N*N).reshape(N,N)>0; W=[]
    for r in rings(wm,-E-ST/2,E+ST/2,ST):
        if len(r)<20: continue
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))]
        if d[-1]<60: continue
        t=np.arange(0,d[-1],ST); q=np.c_[np.interp(t,d,r[:,0]),np.interp(t,d,r[:,1])]; b=(np.abs(q)>E-3).any(1); q=np.where(b[:,None],q,gf(q,4.,axis=0,mode='wrap')); W.append(q[::2])
    w0=np.load(OUT+'water.npz'); P=[w0['p'][w0['off'][i]:w0['off'][i+1],:2] for i in range(len(w0['kind'])) if w0['kind'][i]=='pond']; W+=[np.r_[q,q[:1]] for q in P]
    _geo.update(road=np.concatenate(road),path=np.concatenate(path),thin=[q for q in H['thin']],box=np.c_[p['x'],p['y'],p['yaw'],p['a'],p['b']][k],poly=H['house'],water=W,kind={a:np.concatenate(b) for a,b in kind.items()}); say('map data: road pieces',len(_geo['road']),'paths',len(_geo['path']),'houses',int(k.sum()),'water lines',len(W),'home outlines',len(H['house']),len(H['thin'])); return _geo
def near_lines(S,k,ox,oy,W,H,R):
    """field (metres): largest of (half width - distance) over all pieces; -R = far away. ox,oy = place of the left upper corner in metres (x, y)"""
    F=np.full(H*W,-R,np.float32); u0,v0,u1,v1=(S[:,0]-ox)*k,(oy-S[:,1])*k,(S[:,2]-ox)*k,(oy-S[:,3])*k; L=np.maximum(np.hypot(u1-u0,v1-v0),1e-6); h=(L/2+(R+S[:,4])*k+1).astype(int)+1; cx,cy=np.floor((u0+u1)/2).astype(int),np.floor((v0+v1)/2).astype(int); see=(cx+h>=0)&(cx-h<W)&(cy+h>=0)&(cy-h<H)
    for hh in np.unique(h[see]):
        J=np.flatnonzero(see&(h==hh)); o=np.arange(-hh,hh+1); m=max(1,int(6e6/len(o)**2))
        for j in(J[i:i+m] for i in range(0,len(J),m)):
            x=cx[j,None]+o; y=cy[j,None]+o; dx,dy=(u1-u0)[j,None,None],(v1-v0)[j,None,None]; a=(x+.5-u0[j,None])[:,None,:].astype(np.float32); b=(y+.5-v0[j,None])[:,:,None].astype(np.float32); t=np.clip((a*dx+b*dy)/(L[j,None,None]**2),0,1).astype(np.float32); f=(S[j,4,None,None]-np.hypot(a-t*dx,b-t*dy)/k).astype(np.float32); ok=((x>=0)&(x<W))[:,None,:]&((y>=0)&(y<H))[:,:,None]&(f>-R); np.maximum.at(F,(y[:,:,None]*W+x[:,None,:])[ok],f[ok])
    return F.reshape(H,W)
def near_boxes(Q,k,ox,oy,W,H,R):
    """signed distance (metres) to the union of all houses: minus = inside, +R = far"""
    F=np.full(H*W,R,np.float32); u,v=(Q[:,0]-ox)*k,(oy-Q[:,1])*k; h=np.ceil((np.hypot(Q[:,3],Q[:,4])/2+R)*k+1).astype(int); h=np.where(h>12,(h+7)//8*8,h); cx,cy=np.floor(u).astype(int),np.floor(v).astype(int); see=(cx+h>=0)&(cx-h<W)&(cy+h>=0)&(cy-h<H)
    for hh in np.unique(h[see]):
        J=np.flatnonzero(see&(h==hh)); o=np.arange(-hh,hh+1); m=max(1,int(6e6/len(o)**2))
        for j in(J[i:i+m] for i in range(0,len(J),m)):
            x=cx[j,None]+o; y=cy[j,None]+o; a=((x+.5-u[j,None])/k)[:,None,:].astype(np.float32); b=(-(y+.5-v[j,None])/k)[:,:,None].astype(np.float32); c,s=np.cos(Q[j,2])[:,None,None].astype(np.float32),np.sin(Q[j,2])[:,None,None].astype(np.float32); p=np.abs(a*c+b*s)-(Q[j,3]/2)[:,None,None].astype(np.float32); q=np.abs(-a*s+b*c)-(Q[j,4]/2)[:,None,None].astype(np.float32); f=np.hypot(np.maximum(p,0),np.maximum(q,0))+np.minimum(np.maximum(p,q),0); ok=((x>=0)&(x<W))[:,None,:]&((y>=0)&(y<H))[:,:,None]&(f<R); np.minimum.at(F,(y[:,:,None]*W+x[:,None,:])[ok],f[ok].astype(np.float32))
    return F.reshape(H,W)
def within(P,k,ox,oy,W,H):
    """picture of the inside of rings (holes stay open)"""
    im=Image.new('1',(W,H),0); a=np.zeros((H,W),bool)
    for q in P:
        t=np.c_[(q[:,0]-ox)*k,(oy-q[:,1])*k]
        if t[:,0].max()<0 or t[:,1].max()<0 or t[:,0].min()>W or t[:,1].min()>H: continue
        im.paste(0,(0,0,W,H)); ImageDraw.Draw(im).polygon([tuple(v) for v in t],fill=1); a^=np.asarray(im)
    return a
def fields(k,ox,oy,W,H,R=4.):
    G=geo(); road=near_lines(G['road'],k,ox,oy,W,H,R); path=near_lines(G['path'],k,ox,oy,W,H,R); house=near_boxes(G['box'],k,ox,oy,W,H,R)
    hp=near_lines(np.concatenate([cut_lines(q,0.) for q in G['poly']]),k,ox,oy,W,H,R); s=within(G['poly'],k,ox,oy,W,H); house=np.minimum(house,np.where(s,hp,-hp))
    wl=np.concatenate([cut_lines(q,0.) for q in G['water']+G['thin']]); edge=(np.abs(wl[:,:4])>E-6).any(1); d=near_lines(wl[~edge],k,ox,oy,W,H,R); s=within(G['water']+G['thin'],k,ox,oy,W,H); return road,path,house,np.where(s,d,-d)      # water, podium, pool, courts: minus = inside
LOOK=dict(house=(.95,.36),water=(1.5,.50),path=.45)              # line width in metres, strength
def outline(k,ox,oy,W,H,wide=1.):
    road,path,house,water=fields(k,ox,oy,W,H); on=lambda f:np.clip(.5+f*k,0,1); a=on(road); a=np.maximum(a,on(path)*LOOK['path']); a=np.maximum(a,on(LOOK['house'][0]/2-np.abs(house-.2))*LOOK['house'][1]); return np.maximum(a,on(LOOK['water'][0]/2-np.abs(water))*LOOK['water'][1])
def white(a): u=(a*255).round().astype(np.uint8); return Image.merge('RGBA',[Image.new('L',u.shape[::-1],255)]*3+[Image.fromarray(u)])
def city(k,W):
    """the whole city for the big map: main roads strong, small roads quiet, no houses. Widths in metres for about 1500 points on the screen"""
    G=geo(); a=np.zeros((W,W),np.float32); on=lambda f:np.clip(.5+f*k,0,1)
    for w,al,cl in((21.,1.,('trunk',)),(17.,1.,('primary',)),(14.,.92,('secondary',)),(10.,.72,('tertiary',)),(6.5,.36,('unclassified','residential','living_street','service','unknown'))): S=np.concatenate([G['kind'][c] for c in cl]); S[:,4]=w/2; a=np.maximum(a,on(near_lines(S,k,-E,E,W,W,4.))*al)
    S=np.concatenate([cut_lines(q,10.,20.) for q in G['water']]); return np.maximum(a,on(near_lines(S[~(np.abs(S[:,:4])>E-6).any(1)],k,-E,E,W,W,4.))*.5)
# ---------------------------------------------------------------- backgrounds: two single game pictures (no man, no screen writing in them), twice the size, warm evening tone, softly dark
def backdrop(src,name,dark,W=2560,H=1440):
    from scipy.ndimage import gaussian_filter as gf
    im=Image.open(PRJ+'../../Documents/Technical/Pictures/'+src).convert('RGB'); a=np.asarray(im,np.float32)/255; y=a@np.array([.299,.587,.114],np.float32); busy=np.clip((gf(np.abs(y-gf(y,2.)),5.)-.004)/.012,0,1)          # 0 = sky and water: there the JPEG blocks go
    c=a-y[...,None]; c=np.stack([gf(c[...,i],1.6) for i in range(3)],2); y=y*busy+gf(y,2.4)*(1-busy); up=lambda f:np.asarray(Image.fromarray(f.astype(np.float32),'F').resize((W,H),Image.LANCZOS)); y,busy=up(y),np.clip(up(busy),0,1); c=np.stack([up(c[...,i]) for i in range(3)],2)
    core=lambda d,q:np.sign(d)*np.maximum(np.abs(d)-q,0); y=y+busy*(.62*core(y-gf(y,1.6),.008)+.34*core(y-gf(y,5.),.006))+.22*busy*(y-gf(y,40.)); y=np.clip(y,0,1); t=y*y*(3-2*y); y=y*.5+t*.5; a=np.clip(y[...,None]+c*1.18,0,1)
    w=y[...,None]; a=a*((1-w)*np.array([.88,.97,1.10])+w*np.array([1.12,.955,.74])); v,u=np.meshgrid(np.linspace(0,1,H),np.linspace(0,1,W),indexing='ij'); a=a*dark(u,v)[...,None]; a=a+np.array([.012,.014,.020])
    g=np.random.default_rng(62).standard_normal((H,W,1)); return save(Image.fromarray((np.clip(a+g*.0045,0,1)*255+.5).astype(np.uint8)),name)
if want('back'):
    sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    backdrop('23 Mangalore - NorthernSky from above.jpg','back_loading.png',lambda u,v:.80*(1-.46*sm(v,.50,1.))*(1-.26*sm(np.hypot((u-.42)*1.05,(v-.42)*.9),.34,.86))*(1-.42*sm((1-u)*.75+v,1.0,1.55)))        # the lower left corner is for the logo
    backdrop('24 Mangalore - Netravati bridges from above.jpg','back_menu.png',lambda u,v:.82*(1-.62*sm(1-u,.38,1.))*(1-.34*sm(v,.60,1.))*(1-.18*sm(1-v,.70,1.)))
# ---------------------------------------------------------------- write the maps
BIG=8192; TN,TM,TPX=4,254.,4096                                    # tiles: 4 x 4 fields of 2540 m, each picture shows 254 m more on every side, so one picture is always enough for a small map up to 500 m wide
def parts4(W,f,ch):
    """draws a big picture in quarters (less memory)"""
    o=np.zeros((W,W,ch),np.uint8); h=W//2; k=W/SIDE
    for j in(0,1):
        for i in(0,1): o[j*h:(j+1)*h,i*h:(i+1)*h]=(f(k,-E+i*h/k,E-j*h/k,h,h)*255).round().clip(0,255).astype(np.uint8).reshape(h,h,ch)
    return o[...,0] if ch==1 else o
def field_rgb(k,ox,oy,W,H):
    """distances instead of a picture, 8 metres = 0..1, 0.5 = on the line. R roads (half width - distance), G houses, B water + podium, pool, courts (minus = inside)"""
    road,path,house,water=fields(k,ox,oy,W,H); return np.stack([.5+np.maximum(road,path+.2)/8,.5+house/8,.5+water/8],2)
def shader(tex,cu,cv,view,turn,px):
    """the same sum as the material in HOW_TO_BUILD_UI.md: small map of px points, view = metres across. tex = field picture"""
    from scipy.ndimage import map_coordinates as mc
    n=tex.shape[0]; g=(np.arange(px)+.5)/px-.5; x,y=np.meshgrid(g,g); c,s=math.cos(turn),math.sin(turn); u=cu+(x*c-y*s)*view/SIDE; v=cv+(x*s+y*c)*view/SIDE; i0,j0=int(u.min()*n)-2,int(v.min()*n)-2; i1,j1=int(u.max()*n)+3,int(v.max()*n)+3; cut=tex[j0:j1,i0:i1].astype(np.float32)/255; f=[(mc(cut[...,q],[v*n-.5-j0,u*n-.5-i0],order=1,mode='nearest')-.5)*8 for q in range(3)]; k=px/view; on=lambda d:np.clip(.5+d*k,0,1)
    a=on(f[0]); a=np.maximum(a,on(.5-np.abs(f[1]-.2))*.36); a=np.maximum(a,on(.7-np.abs(f[2]))*.5); r=np.hypot(x,y); t=np.clip((.5-r)/(.5-.39),0,1); return a*t*t*(3-2*t)
if want('map'):
    save(white(parts4(BIG,lambda *q:outline(*q),1)/255.),'map_outline_8192.png'); save(white(city(4096/SIDE,4096)),'map_city_4096.png')
if want('tiles'):
    os.makedirs(UI+'tiles',exist_ok=True); c=SIDE/TN; k=TPX/(c+2*TM)
    for j in range(TN):
        for i in range(TN): save(white(outline(k,-E+i*c-TM,E-j*c+TM,TPX,TPX)),'tiles/map_tile_x%d_y%d.png'%(i,j))
if want('field'): save(Image.fromarray(parts4(BIG,field_rgb,3),'RGB'),'map_field_8192.png')
# ---------------------------------------------------------------- one picture to look at everything: menu, loading screen, small map as the material shows it, all parts
if want('sheet'):
    op=lambda n:Image.open(UI+n).convert('RGBA'); fit=lambda im,h:im.resize((max(1,round(im.width*h/im.height)),h),Image.LANCZOS); ft=lambda s,f='Light':ImageFont.truetype(FONT%f,s)
    def put(o,im,x,y,a=1.,tint=None):
        if tint: im=Image.merge('RGBA',[Image.new('L',im.size,t) for t in tint]+[im.getchannel('A')])
        if a<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
        o.paste(im,(int(x),int(y)),im)
    def text(o,x,y,t,s,c=W_,a=1.,f='Light',an='lm'): l=Image.new('RGBA',o.size,(0,0,0,0)); ImageDraw.Draw(l).text((x,y),t,font=ft(s,f),fill=tuple(c)+(int(255*a),),anchor=an); o.paste(l,(0,0),l)
    S=Image.new('RGB',(2560,2400),(30,34,40)); m=op('back_menu.png').convert('RGB').resize((1280,720),Image.LANCZOS); put(m,fit(op('logo_mangalore.png'),118),70,64)
    for i,(k_,t) in enumerate((('play','Play'),('map','Map'),('settings','Settings'),('controls','Controls'),('quit','Quit'))): y=290+i*62; on_=i==0; put(m,fit(op('icon_%s.png'%k_),34),78,y-17,1 if on_ else .85,OR if on_ else None); text(m,136,y,t,29,OR if on_ else W_,1 if on_ else .9)
    ImageDraw.Draw(m).line([(66,276),(66,304)],fill=OR,width=2); S.paste(m,(0,0))
    l=op('back_loading.png').convert('RGB').resize((1280,720),Image.LANCZOS); put(l,fit(op('logo_mangalore.png'),104),70,470); x=74
    for ks,t in((('w','a','s','d'),'walk'),(('shift',),'run'),(('space',),'jump'),(('m',),'map'),(('t',),'time of day'),(('e',),'use')):
        for k_ in ks: im=fit(op('key_%s.png'%k_),30); put(l,im,x,622,.95); x+=im.width+5
        text(l,x+5,637,t,17,W_,.8); x+=5+int(ft(17).getlength(t))+24
    d=ImageDraw.Draw(l); d.line([(74,684),(1206,684)],fill=(120,118,112),width=2); d.line([(74,684),(780,684)],fill=OR,width=2); S.paste(l,(1280,0))
    tex=np.asarray(Image.open(UI+'map_field_8192.png')); pumps=[(q['x'],q['y']) for q in json.load(open(OUT+'pumps.json'))]; back=Image.open(PRJ+'../../Documents/Technical/Pictures/25 Mangalore - start at your gate.jpg').convert('RGB').crop((1200,690,2550,1450)); back=back.resize((1066,600),Image.LANCZOS); S.paste(back,(0,740))
    def small(o,x,y,Q,wx,wy,turn,view,places):
        """the small map of the game: dark soft disc, lines, pins, arrow, north mark"""
        put(o,op('map_mask_round.png').resize((Q,Q),Image.LANCZOS),x,y,.55,(8,10,14)); put(o,white(shader(tex,(wx+E)/SIDE,(E-wy)/SIDE,view,turn,Q)),x,y,.95); c,s=math.cos(turn),math.sin(turn)
        for n_,px_,py_ in places:
            dx,dy=(px_-wx)/view,-(py_-wy)/view; u,v=dx*c+dy*s,-dx*s+dy*c
            if math.hypot(u,v)<.42: im=fit(op('pin_%s.png'%n_),34); put(o,im,x+(.5+u)*Q-17,y+(.5+v)*Q-32)
        im=fit(op('map_arrow.png'),26); put(o,im,x+Q/2-13,y+Q/2-13); im=fit(op('map_north.png'),26); a_=-math.pi/2-turn; put(o,im,x+(.5+.455*math.cos(a_))*Q-13,y+(.5+.455*math.sin(a_))*Q-13)
    P=[('home',10,-60)]+[('petrol',*q) for q in pumps]+[('station',-2703,-145)]
    small(S,24,1000,320,-63,103,-1.36,300,P); small(S,1090,740,600,-63,103,0,560,P); small(S,1700,740,420,-2620,-60,.4,420,P); small(S,2140,740,400,-3276,404,0,300,P)
    city_=op('map_city_4096.png').resize((980,980),Image.LANCZOS); S.paste((22,25,30),(24,1370,1004,2350)); put(S,city_,24,1370); [put(S,fit(op('pin_%s.png'%n_),30),24+(a+E)/SIDE*980-15,1370+(E-b)/SIDE*980-28) for n_,a,b in P[1:]+P[:1]]
    x=1050
    for k_ in KEYS: im=op('key_%s.png'%k_); put(S,im,x,1390); x+=im.width+14
    for i,k_ in enumerate(ICON): put(S,op('icon_%s.png'%k_),1050+(i%12)*120,1500); text(S,1082+(i%12)*120,1585,k_,20,W_,.7,an='mm')
    for i,k_ in enumerate(('pin_home','pin_petrol','pin_station','pin_place','map_arrow','map_north','logo_emblem')): im=op(k_+'.png'); im=fit(im,256) if k_=='logo_emblem' else im; put(S,im,1050+i*160,1640)
    a=np.asarray(Image.open(UI+'map_outline_8192.png').getchannel('A').crop((4096-480-51,4096-220-83,4096+480-51,4096+220-83))); S.paste((22,25,30),(1050,1900,2520,2350)); put(S,white(a/255.).resize((980,450),Image.LANCZOS),1050,1900); put(S,op('logo_mangalore.png').resize((480,141),Image.LANCZOS),2040,2050)
    S.save(UI+'ui_overview.jpg',quality=90); say('ui_overview.jpg')
