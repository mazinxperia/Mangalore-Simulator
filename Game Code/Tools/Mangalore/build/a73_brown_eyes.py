"""dark brown eyes: keeps the fine lines of every iris picture and changes only its colour. args: pylib"""
import sys,glob,os; sys.path.insert(0,sys.argv[1]); from PIL import Image; import numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/../../../Saved/eyes/'; TONE=dict(P1=(.052,.021,.010),P2=(.060,.025,.012),P3=(.070,.034,.018),P4=(.050,.020,.010),P5=(.066,.027,.012),P6=(.056,.023,.011),P7=(.062,.031,.017),P8=(.045,.018,.009))
for f in sorted(glob.glob(D+'P?_[LR].png')):
    p=os.path.basename(f)[:2]; I=Image.open(f); a=np.asarray(I.convert('RGB'),float)/255; l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); g=l@np.array([.25,.6,.15]); m=np.percentile(g,60)+1e-5; k=np.clip(g/m,0,2.6)[...,None]**.85; c=np.array(TONE[p])*.52*k; r=np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,1)**(1/2.4)-.055); Image.fromarray((np.clip(r,0,1)*255+.5).astype('uint8')).save(f[:-4]+'_brown.png'); print(p,I.size,I.mode,(l.reshape(-1,3).mean(0)*1000).round().tolist())
