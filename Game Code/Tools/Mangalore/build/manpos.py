"""where the man is in the running game, metres (from "getall" in the game's log)"""
import os,re,time
from game import G
L=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../Saved/Logs/NorthernSkyCity.log'); g=G(); cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c})
def where():      # the man's place from "getall" in the log, metres
    n=os.path.getsize(L); cmd('getall CapsuleComponent RelativeLocation')
    for _ in range(40):
        time.sleep(.05); f=open(L,'rb'); f.seek(n); b=f.read().decode('utf-8','ignore'); f.close(); m=[l for l in b.splitlines() if 'BP_Man' in l and 'RelativeLocation' in l and 'BP_Person' not in l]
        if m: return [float(v)/100 for v in re.findall(r'[XYZ]=(-?[\d.]+)',m[-1])]
    return None
