# Unreal: surfaces of the temple towers (a114/a115): the shape comes from the free model, the colours are painted by rule: 0 old stone, 1 cream with gold, 2 many colours like the gate towers of the south, 3 whitewash. Lit from below at night like the real ones. ARGS: none
import unreal,sys,json,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import SM,Mat,NOISE
done=[]
for i in(1,2,3):
    m=Mat(f'P_Temple{i}','P'); uv=m.uv(0); t=m.tx(f'Temple{i}_D',uv,'COLOR'); w=m.one('WorldPosition'); q=m.tx(NOISE,m.hl('return float2(P.x+P.y,P.z)*.0021;','FLOAT2',P=w),'MASKS')
    n=m.hl('''float L=dot(T,float3(.3,.55,.15))/.082; float k=clamp(pow(max(L,.02),.62),.18,1.75); float h=V.r,ao=V.g; float pc=V.b; float body=step(pc,.04); float r1=frac(pc*13.37+S.y*3.1); float r2=frac(r1*57.3);
float3 stone=float3(.33,.30,.25)*(.86+.28*r2); float3 cream=float3(.72,.62,.43)*(.92+.14*r2); cream=lerp(cream,r1<.70?cream:r1<.86?float3(.68,.44,.12):r1<.94?float3(.45,.13,.08):float3(.80,.77,.70),1.-body); float3 pal[8]={float3(.70,.27,.27),float3(.25,.47,.64),float3(.80,.57,.15),float3(.20,.45,.28),float3(.78,.70,.54),float3(.76,.33,.11),float3(.80,.78,.72),float3(.62,.42,.50)}; float3 many=lerp(lerp(pal[(int)(r1*7.99)],pal[4],step(.66,r2)*.75),lerp(pal[4],pal[1],step(.5,S.y)*.35),body); float3 wash=float3(.76,.74,.67);
float s=S.x; float3 c=s<.5?stone:s<1.5?cream:s<2.5?many:wash; float gold=step(.925,h)*step(.5,s)*step(s,2.5); c=lerp(c,float3(.72,.47,.13),gold); c*=k*lerp(.42,1.05,smoothstep(.02,.62,ao));
float up=saturate(N.z*2.-.6); float dirt=smoothstep(.50,.80,Q.r*.5+Q.g*.5)*(.55+.45*up)+.35*(1.-smoothstep(.0,.35,ao)); c=lerp(c,dot(c,float3(.3,.55,.15))*float3(.44,.43,.36),saturate(dirt*(s<.5?.75:.50))*(1.-gold)); M=gold; RO=lerp(.80,.36,gold); E=c*float3(1.,.68,.36)*LM*.85*exp(-h*1.7)*(.35+.65*saturate(1.-N.z)); return saturate(c);''','FLOAT3',dict(M='FLOAT1',RO='FLOAT1',E='FLOAT3'),T=t,U=uv,V=(m.vc(),''),S=m.hl('return float2(A,B_);','FLOAT2',A=m.pid(0,2.),B_=m.pid(1,.3)),Q=q,N=m.one('VertexNormalWS'),LM=m.lamps())
    m.out(BASE_COLOR=n,METALLIC=(n,'M'),ROUGHNESS=(n,'RO'),EMISSIVE_COLOR=(n,'E'),SPECULAR=m.num(.4)); m.done(); done.append(i)
json.dumps(done)
