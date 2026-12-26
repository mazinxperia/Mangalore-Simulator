"""Honest speed test of the packed game (test version, no window) at the real screen size: every quality level without a frame limit while moving through streets, then a long run at High that crosses many squares. Average, 1 % low, 95 %, worst picture, memory, loading time.
args: [folder=D:\\NorthernSkyCity_Beta] [width height]. Uses its own save folder of the test version, not the save of the player."""
import csv,glob,os,re,subprocess,sys,time,json,math; csv.field_size_limit(10**9); R=(sys.argv[1] if len(sys.argv)>1 else r'D:\NorthernSkyCity_Beta')+r'\Windows'; WX,WY=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (2560,1600); X=R+r'\NorthernSkyCity\Binaries\Win64\NorthernSkyCity.exe'; SV=R+r'\NorthernSkyCity\Saved'; P=os.path.abspath(os.path.dirname(__file__)+'/../..')
src=open(P+'/Tools/Mangalore/build/u86c_apply.py',encoding='utf-8').read(); g={}; exec(src[src.index('LEVELS=('):src.index('TREES=(')],g); J=json.load(open(P+'/SourceFiles/Mangalore/run_test.json')); C=[]; f=420; parts=[]; N=['Low','Medium','High','Ultra']
def go(q,s,at): a=math.radians(-q['yaw']); x,y=q['x']+math.cos(a)*s,q['y']+math.sin(a)*s; C.append(f"{at}:BugItGo {x*100:.0f} {-y*100:.0f} {q['z']*100+150:.0f} 0 {q['yaw']:.1f} 0")
def level(i,at): C.extend(f'{at}:{c} {v[i]}' for _,c,*v in g['LEVELS']); C.append(f"{at}:r.ScreenPercentage {max(g['LEAST'][i],100*math.sqrt(g['POINTS'][i]/(WX*WY))):.1f}"); C.extend((f'{at}:r.DynamicRes.OperationMode 0',f'{at}:t.MaxFPS 0',f'{at}:r.VSync 0'))
for i in range(4):
    level(i,f); go(J[0],20,f+5); [go(J[0],20+j*3.6,f+260+j*20) for j in range(20)]; parts.append((N[i],f+260,f+655)); f+=660
level(2,f); C.append(f'{f}:t.MaxFPS 60'); go(J[1],0,f+5); n=75
for j in range(n): q=J[1] if j<n//2 else J[0]; go(q,(j%(n//2))*8.4,f+240+j*20)
parts.append(('Long run, High, limit 60',f+245,f+240+n*20)); f+=240+n*20+20
cmd=f'"{X}" /Game/Mangalore/Maps/Mangalore -RenderOffscreen -ResX={WX} -ResY={WY} -ForceRes -unattended -log -csvCaptureFrames={f} -ExitAfterCsvProfiling -csvExecCmds="{",".join(C)}"'; t0=time.time(); open(P+'/Saved/bench_cmds.txt','w').write(cmd) if len(cmd)>30000 else None
if len(cmd)>16000: raise SystemExit('too many commands '+str(len(cmd)))
p=subprocess.Popen(cmd,creationflags=subprocess.CREATE_NO_WINDOW); mem=[]
while p.poll() is None and time.time()-t0<260:
    r=subprocess.run(['powershell','-NoProfile','-Command',f'$p=Get-Process -Id {p.pid} -EA Ignore; if($p){{$p.PrivateMemorySize64/1GB;$p.WorkingSet64/1GB}}'],capture_output=True,text=True).stdout.split(); v=subprocess.run(['nvidia-smi','--query-gpu=memory.used,utilization.gpu,temperature.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True).stdout.strip().split(','); len(r)==2 and mem.append((round(time.time()-t0),round(float(r[0]),1),round(float(r[1]),1),int(v[0]),int(v[1]),int(v[2]))); time.sleep(3)
late=p.poll() is None; late and p.kill(); q=max(glob.glob(SV+'/Profiling/CSV/*.csv'),key=os.path.getmtime); A=list(csv.reader(open(q,errors='replace'))); H=A[0]; num=lambda s:float(s) if re.fullmatch(r'-?[\d.]+',s or '') else 0.; ix={k:H.index(k) for k in('FrameTime','GameThreadTime','RenderThreadTime','GPUTime') if k in H}; B=[[num(r[ix[k]]) for k in ix] for r in A[1:] if len(r)>max(ix.values()) and re.fullmatch(r'[\d.]+',r[ix['FrameTime']] or '')]; out={}
for n_,a,b in parts:
    T=B[a:b]; s=sorted(r[0] for r in T)
    if not s: continue
    out[n_]=dict(fps=round(1000*len(s)/sum(s),1),low1=round(1000/(sum(s[-max(1,len(s)//100):])/max(1,len(s)//100)),1),p95=round(s[int(.95*(len(s)-1))],1),worst=round(s[-1],1),gpu=round(sorted(r[3] for r in T)[len(T)//2],1) if 'GPUTime' in ix else None,game=round(sorted(r[1] for r in T)[len(T)//2],1),over50=sum(x>50 for x in s)); print(n_,out[n_],flush=True)
start=[(i,round(r[0])) for i,r in enumerate(B[:415]) if r[0]>150]; L=open(max(glob.glob(SV+'/Logs/NorthernSkyCity*.log'),key=os.path.getmtime),encoding='utf-8',errors='replace').read(); m=re.findall(r'Took ([\d.]+) seconds to LoadMap',L); print('ran',round(time.time()-t0),'s, closed by me',late,'| city loaded in',m,'s | long pictures at the start',start); print('memory GB most',max(x[1] for x in mem),'in RAM',max(x[2] for x in mem),'| card MB most',max(x[3] for x in mem),'| hottest',max(x[5] for x in mem)); E={}
for l in L.splitlines():
    if re.search(r'Error:|Fatal|Failed to load|not find',l): k=re.sub(r'^(\[[^\]]*\])+','',l)[:140]; E[k]=E.get(k,0)+1
print('problems',len(E),list(E.items())[:6]); json.dump(dict(out=out,mem=mem,load=m,start=start),open(P+'/Saved/bench_beta.json','w'))
