import sys; sys.path.insert(0,'..'); from common import *; sys.path.append(VENV); from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf',12); J={j['id']:j for j in jobs()}; out=sys.argv[1]; I=sys.argv[2:]; cw=490; col=[0]*4; W=Image.new('RGB',(4*cw,2600),'#14171b'); d=ImageDraw.Draw(W)
for i in I:
    p=f"{WORK}/{i}/kit/form.jpg"
    if not os.path.exists(p): continue
    im=Image.open(p).convert('RGB'); h=min(190,int(im.height*(cw-6)/im.width)); im=im.resize((min(cw-6,int(im.width*h/im.height)),h),Image.LANCZOS); k=min(range(4),key=lambda q:col[q]); X,Y=k*cw,col[k]; W.paste(im,(X,Y+15)); N=load(f"{WORK}/{i}/kit/form.json"); d.text((X+2,Y),f"{i} {J[i]['name'][:24]} |ph{N.get('photo')} fl{N['floor']:.1f} sure{N.get('sure',0):.2f} {'L' if (N.get('ends') or [0,0])[0] else ''}{'R' if (N.get('ends') or [0,0])[1] else ''} {'avg' if N.get('hidden') else ''} {N['right']-N['left']:.0f}x{max(b['z1'] for b in N['blocks']):.0f}",font=F,fill='#ffd66e'); col[k]+=h+18
W.crop((0,0,4*cw,max(col))).save(out,quality=88); print(max(col))
