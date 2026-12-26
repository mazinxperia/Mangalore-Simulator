"""jumps between a few places again and again until the game dies. args: seconds x,y,z,yaw ..."""
import sys,time,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from game import G
g=G(); t0=time.time(); P=[[float(v) for v in a.split(',')] for a in sys.argv[2:]]; n=0
try:
    while time.time()-t0<float(sys.argv[1]):
        x,y,z,w=P[n%len(P)]; g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':'BugItGo %.0f %.0f %.0f -4 %.1f 0'%(x*100,-y*100,z*100+110,-w)},8); n+=1; time.sleep(1.5)
    print('alive after',n,'jumps')
except Exception as e: print('DIED at jump',n,P[n%len(P)],'or the one before',str(e)[:80])
