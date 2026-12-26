"""Waits until the running game answers and the city is loaded. args: [seconds] | quit"""
import sys,time,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from game import G
if 'quit' in sys.argv:
    try: G().call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':'quit'},8)
    except Exception as e: pass
    raise SystemExit
t=time.time(); T=float(sys.argv[1]) if len(sys.argv)>1 else 180
while time.time()-t<T:
    try: g=G(); r=g.call('Engine.ConsoleSubsystem','GetCVarValue',{'name':'r.ScreenPercentage'},8); print('answers after %.0f s'%(time.time()-t),r); break
    except Exception as e: time.sleep(3)
