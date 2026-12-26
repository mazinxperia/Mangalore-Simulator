"""Short report of the last play (monitor.ps1)"""
import csv, os, subprocess, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'playlog'); R = list(csv.DictReader(open(D + '/play.csv', encoding='utf-8-sig')))
if not R: print('no play was seen'); sys.exit()
F = lambda k, X=None: [float(r[k]) for r in (X or R) if r[k] not in ('', '[N/A]', None)]
q = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))]
print(f"played {R[0]['time']} to {R[-1]['time']}, starts {R[-1]['run']}, {len(R)} samples")
for k, n in dict(cpu='processor % of all', mainthread='busiest thread %', ws='game RAM GB', private='game private GB', freeram='free RAM GB', commit='all commit GB', gpu='graphics card %', vram='graphics memory MB', temp='heat C', watt='watt', mhz='card MHz', readmb='disk MB/s').items():
    v = F(k); print(f'{n}: usual {q(v,.5):g}, low {min(v):g}, 95% {q(v,.95):g}, top {max(v):g}')
C = [r for r in R if float(r['vram']) > 3500]; n = max(1, len(C) // 6)
print('in the city, over time: time | game GB | graphics MB | card % | heat'); [print(' ', C[i]['time'], C[i]['ws'], C[i]['private'], C[i]['vram'], C[i]['gpu'], C[i]['temp']) for i in range(0, len(C), n)]
from collections import Counter
print('card limit reasons:', Counter(r['reasons'] for r in R).most_common(5)); print('moments with card over 92%:', [r['time'] for r in C if float(r['gpu']) > 92][:25])
O = {}
for r in csv.DictReader(open(D + '/others.csv', encoding='utf-8-sig')): O.setdefault(r['name'], []).append((float(r['mb']), float(r['cpu_s'])))
print('other programs, most MB:', sorted(((n, max(a for a, _ in v)) for n, v in O.items()), key=lambda x: -x[1])[:8]); print('saved places:', len([f for f in os.listdir(D) if f.endswith('.sav')]))
e = subprocess.run(['powershell', '-NoProfile', '-Command', "Get-WinEvent -FilterHashtable @{LogName='Application','System';StartTime=(Get-Date).AddHours(-6)} -EA Ignore | ? { ($_.ProviderName -match 'Application Error|Application Hang' -and $_.Message -match 'NorthernSky') -or $_.ProviderName -match 'nvlddmkm|Display' } | select -First 6 | % { '{0:HH:mm:ss} {1}: {2}' -f $_.TimeCreated,$_.ProviderName,$_.Message.Substring(0,[Math]::Min(200,$_.Message.Length)) }"], capture_output=True, text=True).stdout
print('crash notes of Windows:', e.strip() or 'none')
