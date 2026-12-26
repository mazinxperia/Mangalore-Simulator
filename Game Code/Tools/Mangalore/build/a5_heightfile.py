"""ground.npy -> 16 bit height file for Unreal (scale Z 50: 1 step = 0.39 cm)"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *
z=np.load(OUT+'ground.npy'); v=np.clip(np.round(32768+z.astype(np.float64)*100*2.56),0,65535).astype('<u2'); v.tofile(OUT+'mangalore_height.r16'); say(v.shape,v.min(),v.max())
