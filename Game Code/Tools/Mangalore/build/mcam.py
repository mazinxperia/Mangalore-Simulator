import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *
z=np.load(OUT+'ground.npy',mmap_mode='r')
def g(x,y): return float(z[int(round((E-y)/ST)),int(round((x+E)/ST))])
def f(t):
    x,y,h=t.split(','); x,y=float(x),float(y); return '%s,%s,%.2f'%(x,y,g(x,y)+float(h[2:]) if h.startswith('g+') else float(h))
for a in sys.argv[2:]: n,e,t,v=a.split('|'); print('|'.join((n,f(e),f(t),v)))
