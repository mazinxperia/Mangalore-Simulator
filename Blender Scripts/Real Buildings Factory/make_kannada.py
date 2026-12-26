"""Right Kannada names: places from OpenStreetMap (name:kn), brands by hand -> kannada.json. The small model cannot read Kannada well."""
import csv, math, sys; from common import *
W = {'kfc': 'ಕೆಎಫ್‌ಸಿ', "mcdonald": 'ಮೆಕ್‌ಡೊನಾಲ್ಡ್ಸ್', "domino": 'ಡೊಮಿನೊಸ್ ಪಿಜ್ಜಾ', 'pizza hut': 'ಪಿಜ್ಜಾ ಹಟ್', 'burger king': 'ಬರ್ಗರ್ ಕಿಂಗ್', 'starbucks': 'ಸ್ಟಾರ್‌ಬಕ್ಸ್', 'baskin': 'ಬಾಸ್ಕಿನ್ ರಾಬಿನ್ಸ್', 'lifestyle': 'ಲೈಫ್‌ಸ್ಟೈಲ್', 'spar': 'ಸ್ಪಾರ್', 'pvr': 'ಪಿವಿಆರ್', 'centro': 'ಸೆಂಟ್ರೊ', 'westside': 'ವೆಸ್ಟ್‌ಸೈಡ್', 'pantaloons': 'ಪ್ಯಾಂಟಲೂನ್ಸ್', 'reliance trends': 'ರಿಲಯನ್ಸ್ ಟ್ರೆಂಡ್ಸ್', 'reliance smart': 'ರಿಲಯನ್ಸ್ ಸ್ಮಾರ್ಟ್', 'reliance digital': 'ರಿಲಯನ್ಸ್ ಡಿಜಿಟಲ್', 'croma': 'ಕ್ರೋಮಾ', 'dmart': 'ಡಿಮಾರ್ಟ್', 'd-mart': 'ಡಿಮಾರ್ಟ್', 'big bazaar': 'ಬಿಗ್ ಬಜಾರ್', 'smart bazaar': 'ಸ್ಮಾರ್ಟ್ ಬಜಾರ್', 'tanishq': 'ತನಿಷ್ಕ್', 'titan': 'ಟೈಟಾನ್', 'malabar': 'ಮಲಬಾರ್ ಗೋಲ್ಡ್', 'joyalukkas': 'ಜೋಯಾಲುಕ್ಕಾಸ್', 'kalyan': 'ಕಲ್ಯಾಣ್ ಜ್ಯುವೆಲ್ಲರ್ಸ್', 'bhima': 'ಭೀಮಾ', 'sulthan': 'ಸುಲ್ತಾನ್', 'ideal': 'ಐಡಿಯಲ್', 'pabbas': 'ಪಬ್ಬಾಸ್', 'fiza': 'ಫಿಜ಼ಾ ನೆಕ್ಸಸ್', 'nexus': 'ಫಿಜ಼ಾ ನೆಕ್ಸಸ್', 'indian oil': 'ಇಂಡಿಯನ್ ಆಯಿಲ್', 'indianoil': 'ಇಂಡಿಯನ್ ಆಯಿಲ್', 'kmc': 'ಕೆಎಂಸಿ ಆಸ್ಪತ್ರೆ', 'apollo': 'ಅಪೊಲೊ', 'cafe coffee day': 'ಕೆಫೆ ಕಾಫಿ ಡೇ', 'bata': 'ಬಾಟಾ', 'jio': 'ಜಿಯೊ', 'airtel': 'ಏರ್‌ಟೆಲ್', 'samsung': 'ಸ್ಯಾಮ್‌ಸಂಗ್', 'zudio': 'ಜುಡಿಯೊ', 'max': 'ಮ್ಯಾಕ್ಸ್', 'hospital': 'ಆಸ್ಪತ್ರೆ', 'hotel': 'ಹೋಟೆಲ್', 'medical': 'ಮೆಡಿಕಲ್', 'pharmacy': 'ಔಷಧಾಲಯ', 'emergency': 'ತುರ್ತು ಚಿಕಿತ್ಸೆ'}
O = sys.argv[1] if len(sys.argv) > 1 else ''; P = {}
if O:
    osm = json.load(open(O, encoding='utf-8')); E = osm.get('elements', osm) if isinstance(osm, dict) else osm; K = []
    for e in E:
        t = e.get('tags') or e; c = e.get('center') or e
        if t.get('name:kn') and c.get('lat'): K.append((float(c['lat']), float(c['lon']), t.get('name', ''), t['name:kn']))
    R = {r['ID']: r for r in csv.DictReader(open(BASE + '/Real places.csv', encoding='utf-8-sig'))}; stop = {'hospital', 'college', 'school', 'church', 'temple', 'mangalore', 'mangaluru', 'hotel', 'mall', 'road', 'pre', 'university', 'high', 'saint', 'public'}; wd = lambda s: set(re.findall(r'[a-z]{4,}', s.lower())) - stop
    for j in jobs():
        if j['chain']: continue
        r = R[j['places'][0]]; a = wd(r['Name']); B = [(len(a & wd(k[2])) / max(1, len(a | wd(k[2]))), k) for k in K if math.hypot((k[0] - float(r['Latitude'])) * 110600, (k[1] - float(r['Longitude'])) * 108526) < 200]; B = [b for b in B if b[0] >= .5]
        if B: P[j['id']] = max(B)[1][3]
dump(dict(words=W, places=P), ROOT + '/kannada.json'); print(len(W), 'words', len(P), 'places')
