"""compiles the kept Lumen card shaders (q_print.py, q_print2.py) once more with Unreal's own shader worker and reads the fingerprint that the crash report shows ("Shader Hash"). args: <fingerprint of the crash>"""
import sys,os,glob,subprocess,re,zlib
from concurrent.futures import ThreadPoolExecutor
W='C:/Users/YOUR-NAME/Epic Games/UE_5.9/Engine/Binaries/Win64/ShaderCompileWorker.exe'; D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../Saved/ShaderDebugInfo/PCD3D_SM6').replace('\\','/'); want=sys.argv[1].lower()
def one(a):
    d=os.path.dirname(a).replace('\\','/'); n=d.split('PCD3D_SM6/')[1].split('/')[0]; out=d+'/DebugCompile.out'
    if os.path.exists(out): os.remove(out)
    try: subprocess.run([W,d,'0','DebugCompile','DebugCompile.in','DebugCompile.out','-DebugSourceFiles=LumenCardComputeShader.usf','-TimeToLive=0.0f','-KeepInput'],cwd=os.path.dirname(W),capture_output=True,timeout=80)
    except Exception as e: return n,'time '+str(e)[:40]
    if not os.path.exists(out): return n,'no output'
    b=open(out,'rb').read(); h=re.findall(rb'([0-9a-f]{32})\.pdb',b); r=[x.decode() for x in h]
    if not r:
        for i in [m.start() for m in re.finditer(b'HASH',b)]:
            j=b.find(b'DXIL',i,i+60); r.append(b[j-16:j].hex() if j>0 else '?')
    return n,(r[0] if r else 'no fingerprint in %d bytes, starts %s'%(len(b),b[:24].hex()))
if __name__=='__main__':
    F=glob.glob(D+'/*/*/*/*LumenCardCS*/**/DebugCompile.in',recursive=True)
    with ThreadPoolExecutor(8) as X:
        for n,h in X.map(one,F): print(h,n,'   <=== THIS ONE CRASHED' if h.lower()[-18:]==want[-18:] else '',flush=True)
