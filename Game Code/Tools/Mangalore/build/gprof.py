"""prints the drawing steps of the last ProfileGPU in the game log. args: <smallest ms> [lines]"""
import sys,re,os
sys.stdout.reconfigure(encoding='utf-8'); f=os.path.dirname(os.path.abspath(__file__))+'/../../../Saved/Logs/NorthernSkyCity.log'; mn=float(sys.argv[1]) if len(sys.argv)>1 else .8; L=[l for l in open(f,encoding='utf-8',errors='ignore') if '┃' in l]; out=[]
for l in L[-900:]:
    p=l.split('┃'); ms=re.findall(r'(\d+\.\d+) ms',l)
    if len(ms)>=2 and float(ms[1])>=mn: n=p[-1] if p[-1].strip() else p[-2]; out.append((float(ms[1]),n.rstrip()[:86]))
for a in out[-int(sys.argv[2]) if len(sys.argv)>2 else -40:]: print('%6.2f'%a[0],a[1])
