import sys,os; sys.path.insert(0,'..'); from common import *; from PIL import Image
I=[Image.open(f'{WORK}/{i}/kit/form.jpg') for i in sys.argv[2:]]; I=[i.resize((960,int(i.height*960/i.width))) for i in I]; W=Image.new('RGB',(1930,3000)); y=[0,0]
for i in I: k=0 if y[0]<=y[1] else 1; W.paste(i,(k*968,y[k])); y[k]+=i.height+6
W.crop((0,0,1930,max(y))).save(sys.argv[1])
