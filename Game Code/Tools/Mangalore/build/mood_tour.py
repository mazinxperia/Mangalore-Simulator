"""Pictures of the moods in the running game. args: <scratch> <name> place=x,y,z,yaw,pitch moods=0,1,2 [cols=3] [w=640] [clean=1 no map and keys]   -> <scratch>/<name>.jpg"""
import sys,os,time,subprocess; D=os.path.dirname(os.path.abspath(__file__)); S=sys.argv[1]; N=sys.argv[2]; O=dict(a.split('=',1) for a in sys.argv[3:]); M=[int(v) for v in O['moods'].split(',')]; sys.path.insert(0,S+'/pylib'); from PIL import Image,ImageDraw
nm=['Sunrise','Winter morning','Sunny winter day','Hot afternoon','Golden evening','Sunset','Blue hour','Drizzle','Heavy rain','After the rain','Moon night','Dark night','Rainy night']; A=['python',D+'/g5_see.py',S]; P=O.get('place','').split('|'); I=[]
for k,p in enumerate(P):
    a=A+(['go='+p] if p else [])
    for m in M: a+=[f'cmd=ke * Mood {m}','wait='+O.get('wait','2.6'),('clean=' if O.get('clean')=='1' else 'pic=')+f'mt_{k}_{m}']
    subprocess.run(a,capture_output=True); I+=[(f'{S}/mt_{k}_{m}.jpg',nm[m]) for m in M]
c=int(O.get('cols','3')); w=int(O.get('w','640')); R=[]
for f,n in I:
    try: i=Image.open(f).convert('RGB'); i=i.resize((w,int(w*i.height/i.width)),Image.LANCZOS); ImageDraw.Draw(i).text((8,6),n,fill=(255,255,90)); R.append(i)
    except Exception as e: print('missing',f)
h=R[0].height; Z=Image.new('RGB',(c*w,((len(R)+c-1)//c)*h)); [Z.paste(i,((k%c)*w,(k//c)*h)) for k,i in enumerate(R)]; Z.save(f'{S}/{N}.jpg',quality=87); print(Z.size)
