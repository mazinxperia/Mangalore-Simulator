import sys; from common import *; sys.path.append(VENV); from PIL import Image,ImageDraw
ids=sys.argv[2:]; w,h=950,560; Z=Image.new('RGB',(w*2,h*((len(ids)+1)//2)))
for k,i in enumerate(ids):
    f=f'{WORK}/{i}/plan.jpg'
    if os.path.exists(f): j=Image.open(f); j.thumbnail((w-6,h-6)); Z.paste(j,(k%2*w,k//2*h)); ImageDraw.Draw(Z).text((k%2*w+6,k//2*h+6),i,fill=(255,255,0))
Z.save(sys.argv[1],quality=88)
