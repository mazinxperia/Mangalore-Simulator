"""In the started game: how he lands at given places. args: x,y,z[,wait] ..."""
import sys,time,re; sys.path.insert(0,'.'); from game import G
g=G(); cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c}); L='../../../Saved/Logs/NorthernSkyCity.log'; f=open(L,encoding='utf-8',errors='replace'); f.seek(0,2)
def st():
    f.read(); cmd('getall CharacterMovementComponent MovementMode'); cmd('getall CapsuleComponent RelativeLocation'); cmd('getall CharacterMovementComponent Velocity'); time.sleep(.3); A=f.read().splitlines(); t=[l for l in A if 'BP_Man_C' in l]; m=''.join(re.findall(r'MovementMode = MOVE_(\w+)',' '.join(t))); z=re.findall(r'RelativeLocation = \(X=(\S+?),Y=(\S+?),Z=(\S+?)\)',' '.join(t)); v=re.findall(r'Velocity = \(X=(\S+?),Y=(\S+?),Z=(\S+?)\)',' '.join(t))
    me=[float(q) for q in z[0]] if z else [0,0,0]; near=[]
    for l in A:
        if 'BP_Person' in l and 'RelativeLocation' in l:
            q=re.search(r'\(X=(\S+?),Y=(\S+?),Z=(\S+?)\)',l); q=[float(a) for a in q.groups()]; d=((q[0]-me[0])**2+(q[1]-me[1])**2)**.5
            if d<900: near.append(round(d))
    return m,[round(float(a),1) for a in z[0]] if z else '',[round(float(a),1) for a in v[0]] if v else '',near
for a in sys.argv[1:]:
    x,y,z=[float(q) for q in a.split(',')[:3]]; cmd('BugItGo %.0f %.0f %.0f 0 0 0'%(x*100,-y*100,z*100)); time.sleep(.6); s=[st()]; cmd('Walk'); s+=[st() for _ in range(3)]; print(a); [print('   ',q) for q in s]
