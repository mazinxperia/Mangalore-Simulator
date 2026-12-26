"""Boards of invented small shops (English + Kannada), drawn once -> kit/boards/*.png, list.json"""
import json, os, random, subprocess
H = os.path.dirname(os.path.abspath(__file__)); R = random.Random(7)
N = [('DURGA MEDICALS', 'ದುರ್ಗಾ ಮೆಡಿಕಲ್ಸ್'), ('COASTAL MOBILES', 'ಕೋಸ್ಟಲ್ ಮೊಬೈಲ್ಸ್'), ('NEW CITY BAKERY', 'ನ್ಯೂ ಸಿಟಿ ಬೇಕರಿ'), ('FRESH JUICE CORNER', 'ಫ್ರೆಶ್ ಜ್ಯೂಸ್ ಕಾರ್ನರ್'), ('GANESH STORES', 'ಗಣೇಶ್ ಸ್ಟೋರ್ಸ್'), ('SAGAR TEXTILES', 'ಸಾಗರ್ ಟೆಕ್ಸ್‌ಟೈಲ್ಸ್'), ('VISION OPTICALS', 'ವಿಷನ್ ಆಪ್ಟಿಕಲ್ಸ್'), ('NETRAVATI TRAVELS', 'ನೇತ್ರಾವತಿ ಟ್ರಾವೆಲ್ಸ್'), ('SHREE TAILORS', 'ಶ್ರೀ ಟೈಲರ್ಸ್'), ('KAVERI HARDWARE', 'ಕಾವೇರಿ ಹಾರ್ಡ್‌ವೇರ್'), ('LAKSHMI ELECTRICALS', 'ಲಕ್ಷ್ಮೀ ಎಲೆಕ್ಟ್ರಿಕಲ್ಸ್'), ('STEP IN FOOTWEAR', 'ಸ್ಟೆಪ್ ಇನ್ ಫುಟ್‌ವೇರ್'),
     ('XEROX & STATIONERY', 'ಝೆರಾಕ್ಸ್ ಮತ್ತು ಸ್ಟೇಷನರಿ'), ('UDAYA VEG HOTEL', 'ಉದಯ ವೆಜ್ ಹೋಟೆಲ್'), ('GOLD LOAN', 'ಚಿನ್ನದ ಸಾಲ'), ('DENTAL CLINIC', 'ದಂತ ಚಿಕಿತ್ಸಾಲಯ'), ('MODERN SALOON', 'ಮಾಡರ್ನ್ ಸಲೂನ್'), ('BOOK HOUSE', 'ಪುಸ್ತಕ ಮಳಿಗೆ'), ('FANCY STORE', 'ಫ್ಯಾನ್ಸಿ ಸ್ಟೋರ್'), ('COMPUTER CENTRE', 'ಕಂಪ್ಯೂಟರ್ ಸೆಂಟರ್'), ('ICE CREAM PARLOUR', 'ಐಸ್ ಕ್ರೀಮ್ ಪಾರ್ಲರ್'), ('ATM 24 HOURS', 'ಎಟಿಎಂ'), ('PAINTS & SANITARY', 'ಪೇಂಟ್ಸ್ ಮತ್ತು ಸ್ಯಾನಿಟರಿ'), ('COACHING CLASSES', 'ಕೋಚಿಂಗ್ ಕ್ಲಾಸಸ್')]
C = [('#0f5a3c', '#ffffff', '#ffd23a'), ('#123a7a', '#ffffff', '#ffcf33'), ('#b3261e', '#ffffff', '#ffe27a'), ('#f2efe6', '#b3261e', '#1d3f77'), ('#f4c81f', '#a01d17', '#1b1b1b'), ('#ffffff', '#0a5c36', '#c3271b'), ('#5a1f6e', '#ffffff', '#ffd76a'), ('#15181c', '#ffd35a', '#ffffff'), ('#e9eef2', '#143d73', '#c3271b'), ('#c9581a', '#ffffff', '#fff0b0'), ('#0b6b78', '#ffffff', '#ffe27a'), ('#7a1230', '#ffe9a8', '#ffffff')]
B, L = [], []; T = lambda t, c, x, y, w, h, f='Arial', s=1: dict(k='text', t=t, font=f, style=s, c=c, x=x, y=y, w=w, h=h); K = lambda t, c, x, y, w, h: T(t, c, x, y, w, h, 'Nirmala UI')
for kind, W, H_ in (('wide', 1280, 260), ('small', 768, 320)):
    for i, (e, k) in enumerate(N):
        g, a, b = C[(i * 5 + (3 if kind == 'small' else 0)) % len(C)]; n = f'{kind[0]}{i}'; l = (i + (kind == 'small')) % 4; I = []
        if l == 0: I = [K(k, b, .05, .08, .90, .36), T(e, a, .05, .52, .90, .38)]
        elif l == 1: I = [dict(k='rect', x=0, y=0, w=.19, h=1, c=a), T(e.split()[0][0] + (e.split()[1][0] if e.split()[1][0].isalpha() else ''), g, .03, .22, .13, .56, 'Arial Black', 0), K(k, b, .23, .10, .72, .36), T(e, a, .23, .55, .72, .34)]
        elif l == 2: I = [dict(k='grad', x=0, y=0, w=1, h=1, c=g, c2=a + '66', a=90), dict(k='rect', x=0, y=.88, w=1, h=.12, c=b), T(e, a, .05, .10, .55, .66, 'Arial Black', 0), K(k, b, .64, .18, .32, .50)]
        else: I = [dict(k='rect', x=.012, y=.06, w=.976, h=.88, c=a), dict(k='rect', x=.022, y=.11, w=.956, h=.78, c=g), T(e, a, .06, .17, .88, .36), K(k, b, .14, .57, .72, .27)]
        B.append(dict(name=n, w=W, h=H_, bg=g, items=I)); L.append(dict(name=n, kind=kind, w=W, h=H_, t=e))
json.dump(dict(boards=B, letters=[]), open(H + '/boards/signs.json', 'w', encoding='utf-8'), ensure_ascii=False); json.dump(L, open(H + '/boards/list.json', 'w', encoding='utf-8'))
print(subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.dirname(os.path.dirname(H)) + '/Build/draw_signs.ps1', '-Dir', H + '/boards'], capture_output=True, text=True).stdout)
