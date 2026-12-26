"""Small tool for the running game: presses keys, turns the view, takes window pictures. args: <scratch> steps...  steps: go=x,y,zfeet,yaw,pitch | key=W+LeftShift,3 | tap=T | cmd=... | wait=2 | pic=name | clean=name (no map, no keys) | hold=W,4,name (picture in the middle)"""
import sys,os,time,subprocess,threading; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from game import G
S=sys.argv[1]; g=G(); T='WidgetExecutor.WidgetExecutorSubsystem'; cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c}); tool=lambda n,r:G().call(T,n,{'request':r},40)
def press(k,s):
    K=k.split('+'); [tool('KeyDown',{'key':q}) for q in K]; time.sleep(s); [tool('KeyUp',{'key':q}) for q in reversed(K)]
def pic(n,ui='showui '):      # OFFSCREEN: the game runs without a window (rungame.ps1 -extra "-RenderOffscreen ..."), it saves its own picture
    sys.path.insert(0,S+'/pylib'); from PIL import Image
    import glob; B=os.path.abspath(D+'/../../../Saved/Shots')+f'/off_{n}_'; [os.remove(q) for q in glob.glob(glob.escape(B)+'*.png')]; cmd('Shot '+ui+'filename="%s.png"'%B.replace(chr(92),'/'))      # Unreal adds 00000 to the name
    for _ in range(40):
        time.sleep(.25)
        try: Image.open(glob.glob(glob.escape(B)+'*.png')[0]).convert('RGB').save(f'{S}/{n}.jpg',quality=94); return
        except Exception: pass
    print('no picture',n)
for a in sys.argv[2:]:
    k,v=a.split('=',1)
    if k=='go': x,y,z,w,p=[float(q) for q in v.split(',')]; cmd('BugItGo %.0f %.0f %.0f %.1f %.1f 0'%(x*100,-y*100,z*100+110,p,-w)); time.sleep(2.2); cmd('ke BP_Man_C_0 K2_SetActorRotation (Pitch=0,Yaw=%.1f,Roll=0) true'%-w); cmd('Walk'); time.sleep(.8)
    elif k=='key': q,s=v.rsplit(',',1); press(q,float(s))
    elif k=='tap': press(v,.12)
    elif k=='cmd': cmd(v)
    elif k=='wait': time.sleep(float(v))
    elif k=='pic': pic(v)
    elif k=='clean': pic(v,'')      # without map and keys
    elif k=='hold': q,s,n=v.rsplit(',',2); t=threading.Thread(target=press,args=(q,float(s))); t.start(); time.sleep(float(s)*.6); pic(n); t.join()
print('done')
