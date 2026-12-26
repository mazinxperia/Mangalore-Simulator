"""One page with all buildings: real photo, our model, from the road -> ../../All buildings.html"""
import sys, os, html; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['x']; sys.path.insert(0, HERE); import factory2 as f
G = {'Malls': ['Mall'], 'Hospitals': ['Hospital'], 'Colleges': ['College'], 'Schools': ['School'], 'Churches, temples, mosques': ['Church', 'Temple', 'Mosque'], 'Hotels': ['Hotel'], 'Halls, offices, cinemas': ['Hall and convention centre', 'Government office', 'Museum and sight', 'Library', 'Cinema', 'Bank'], 'Towers and buildings': ['Building / apartment'], 'Stations, buses, harbour': ['Railway station', 'Bus stand', 'Market'], 'Petrol pumps': ['Petrol pump']}
L = f.todo([]); used = set(); R = []
for g, T in list(G.items()) + [('Shops and restaurants', None)]:
    I = [i for i in L if i not in used and (T is None or f.JB[i]['type'] in T)]; used |= set(I); I and R.append((g, I))
card = lambda i: f'''<figure data-n="{html.escape(f.JB[i]['name'].lower())}"><img loading="lazy" src="Factory/work/{i}/kit/compare.jpg" alt=""><figcaption>{html.escape(f.JB[i]['name'])} <span>{i}</span></figcaption></figure>'''
P = '''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Mangalore: all buildings</title><style>
body{background:#12151a;color:#e9edf2;font:15px/1.5 "Segoe UI",sans-serif;margin:0;padding:24px 28px 60px}h1{font-size:28px;margin:0 0 4px}p{color:#9aa4b2;margin:0 0 16px}nav{position:sticky;top:0;background:#12151af2;padding:10px 0;z-index:2;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
nav a{color:#ffd65a;text-decoration:none;background:#1f2630;padding:5px 11px;border-radius:6px;font-size:13px}input{background:#1f2630;border:1px solid #34404f;color:#e9edf2;padding:7px 12px;border-radius:6px;font:inherit;width:230px}h2{font-size:20px;margin:30px 0 10px;color:#ffd65a}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(620px,1fr));gap:14px}figure{margin:0;background:#1a1f27;border-radius:8px;overflow:hidden;cursor:zoom-in}img{width:100%;display:block}figcaption{padding:7px 12px;font-weight:600}figcaption span{color:#6f7b8a;font-weight:400;font-size:12px;margin-left:6px}
#big{position:fixed;inset:0;background:#000d;display:none;align-items:center;justify-content:center;z-index:9;cursor:zoom-out}#big img{width:auto;max-width:97vw;max-height:94vh}</style></head><body>
<h1>Mangalore: all ''' + str(len(L)) + ''' buildings</h1><p>Left: real photo. Middle: our model from the same side. Right: our model from the road. Click a picture to make it big.</p>
<nav><input id="q" placeholder="Search a name ...">''' + ''.join(f'<a href="#g{k}">{html.escape(g)} ({len(I)})</a>' for k, (g, I) in enumerate(R)) + '</nav>' + ''.join(f'<h2 id="g{k}">{html.escape(g)}</h2><div class="g">' + ''.join(map(card, I)) + '</div>' for k, (g, I) in enumerate(R)) + '''
<div id="big"><img alt=""></div><script>
const b=document.getElementById('big');document.querySelectorAll('figure').forEach(f=>f.onclick=()=>{b.firstElementChild.src=f.querySelector('img').src;b.style.display='flex'});b.onclick=()=>b.style.display='none';
document.getElementById('q').oninput=e=>{const t=e.target.value.toLowerCase();document.querySelectorAll('figure').forEach(f=>f.style.display=f.dataset.n.includes(t)?'':'none')}</script></body></html>'''
open(os.path.dirname(os.path.dirname(HERE)) + '/All buildings.html', 'w', encoding='utf-8').write(P); print(len(L), [(g, len(I)) for g, I in R])
