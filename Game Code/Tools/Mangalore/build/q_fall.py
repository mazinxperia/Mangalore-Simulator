"""In the started game: put the man on road points, does he stand (Walking) and at the right height? args: [secs] [first]"""
import sys,time,re,json; sys.path.insert(0,'.'); from game import G
g=G(); cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c}); L='../../../Saved/Logs/NorthernSkyCity.log'; P=json.load(open('../../../SourceFiles/Mangalore/fall_test.json')); t0=time.time(); f=open(L,encoding='utf-8',errors='replace'); f.seek(0,2)
for i,p in enumerate(P[int(sys.argv[2]) if len(sys.argv)>2 else 0:]):
    cmd('BugItGo %.0f %.0f %.0f 0 0 0'%(p['x']*100,-p['y']*100,p['z']*100+130)); time.sleep(.5); cmd('Walk'); time.sleep(1.1); f.read(); cmd('getall CharacterMovementComponent MovementMode'); cmd('getall CapsuleComponent RelativeLocation'); time.sleep(.35); t=[l for l in f.read().splitlines() if 'BP_Man_C' in l]
    m=[re.search(r'MovementMode = MOVE_(\w+)',l) for l in t]; m=[q[1] for q in m if q]; z=[re.search(r'RelativeLocation = \(X=(\S+),Y=(\S+),Z=(\S+)\)',l) for l in t]; z=[float(q[3]) for q in z if q]
    print(i,p['c'],'hw %.1f'%p['hw'],m,'feet over road cm %.1f'%(z[0]-91-p['z']*100) if z else '',flush=True)
    if time.time()-t0>float(sys.argv[1] if len(sys.argv)>1 else 90): break
