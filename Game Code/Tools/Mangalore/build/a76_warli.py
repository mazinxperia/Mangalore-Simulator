"""The round Warli paintings on the Pumpwell flyover: ring dances of small figures made of triangles, dark brown on cream (drawn here, own figures). -> tex/T_MG_Warli.png. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import math; from PIL import Image,ImageDraw,ImageFilter
N=2048; rg=np.random.default_rng(77); a=Image.new('L',(N,N),0); d=ImageDraw.Draw(a); c=N/2
def man(x,y,w,h,kind=0,sw=0.):      # a dancer: head, two triangles, legs, arms reach to the neighbour. w = direction of his head
    ux,uy=math.cos(w),math.sin(w); vx,vy=-uy,ux; P=lambda s,t:(x+(ux*t+vx*s)*h,y+(uy*t+vy*s)*h); L=lambda p,q,k: d.line([P(*p),P(*q)],fill=255,width=max(2,int(h*k)))
    d.polygon([P(-.17,.66),P(.17,.66),P(0,.40)],fill=255); d.polygon([P(-.13,.20),P(.13,.20),P(0,.42)],fill=255); r=h*.075; hx,hy=P(sw*.05,.80); d.ellipse((hx-r,hy-r,hx+r,hy+r),fill=255); L((0,.66),(sw*.04,.76),.035)
    if kind: d.ellipse((hx+vx*h*.09-r*.55,hy+vy*h*.09-r*.55,hx+vx*h*.09+r*.55,hy+vy*h*.09+r*.55),fill=255)      # hair knot of the women
    L((-.10,.20),(-.12+sw*.06,.0),.035); L((.10,.20),(.13+sw*.06,.0),.035); L((-.17,.66),(-.30,.52),.03); L((-.30,.52),(-.42,.60),.03); L((.17,.66),(.30,.52),.03); L((.30,.52),(.42,.60),.03)
def ring(r,k=5): d.ellipse((c-r,c-r,c+r,c+r),outline=255,width=k)
for r,n,h in((880,34,150),(650,25,146),(425,16,140)):
    for i in range(n): w=6.2832*(i+.5*(n%2))/n; man(c+math.cos(w)*(r-h*.5),c+math.sin(w)*(r-h*.5),w,h,i%2,math.sin(i*1.7))
for r in(985,968,735,508): ring(r,7)
for i in range(120): w=6.2832*i/120; d.polygon([(c+math.cos(w+s)*(R_),c+math.sin(w+s)*(R_)) for s,R_ in((-.02,968),(.02,968),(0,930))],fill=255)
man(c-60,c+95,-math.pi/2,230,0,0); man(c+95,c+80,-math.pi/2,190,1,.6); d.line([(c-60+20,c-60),(c+10,c-10),(c+30,c+50)],fill=255,width=11); r=26; d.ellipse((c+18,c+34,c+62,c+92),fill=255)      # the man who plays the tarpa, and a woman
for i in range(60): w=rg.uniform(0,6.28); q=rg.uniform(265,290); x,y=c+math.cos(w)*q,c+math.sin(w)*q; d.ellipse((x-5,y-5,x+5,y+5),fill=255)
A=np.asarray(a.filter(ImageFilter.GaussianBlur(1.6)),float)/255; lo=np.asarray(Image.fromarray((rg.random((64,64))*255).astype(np.uint8)).resize((N,N),3),float)/255; hi=np.asarray(Image.fromarray((rg.random((700,700))*255).astype(np.uint8)).resize((N,N),3),float)/255; wear=np.clip((lo*.6+hi*.4-.56)*7,0,1)*.75; A*=1-wear*.8      # brush colour that has gone in places
base=np.array([205,186,132.])[None,None]*(.88+.16*lo[...,None])*(.96+.07*hi[...,None]); ink=np.array([70,40,34.]); o=base*(1-A[...,None])+ink*A[...,None]; Image.fromarray(o.clip(0,255).astype(np.uint8)).resize((1024,1024),Image.LANCZOS).save(OUT+'tex/T_MG_Warli.png'); say('ALLDONE')
