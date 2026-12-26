"""Hard test for the graphics card fault: jumps to another street every 2 seconds and walks there. Stops when the game does not answer any more. args: <secs>"""
import sys,time,json,random; sys.path.insert(0,'.'); from game import G
g=G(); cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c},15); P=json.load(open('../../../SourceFiles/Mangalore/fall_test.json')); t0=time.time(); n=0; T=lambda a,b:g.call('WidgetExecutor.WidgetExecutorSubsystem',a,{'request':{'key':b}},15)
if len(sys.argv)>2: cmd('rhi.DumpResourceMemory 60 all'); cmd('rhi.DumpResourceMemory summary'); time.sleep(2)
try:
    while time.time()-t0<float(sys.argv[1]):
        p=random.choice(P); cmd('BugItGo %.0f %.0f %.0f 0 %d 0'%(p['x']*100,-p['y']*100,p['z']*100+130,random.randrange(360))); time.sleep(.4); cmd('Walk'); T('KeyDown','W'); time.sleep(1.3); T('KeyUp','W'); n+=1
        if n%25==0: print('%d jumps, %.0f s, fine'%(n,time.time()-t0),flush=True)
    print('SURVIVED',n,'jumps in %.0f s'%(time.time()-t0))
except Exception as e: print('NO ANSWER after',n,'jumps, %.0f s'%(time.time()-t0),str(e)[:120])
