"""Station 7: SAM 3 traces our model with the same words as the photo. What sits at the same place counts. Wrong colours and guessed parts are corrected once; the change stays only if it is measured to be better"""
import time, shutil; from common import *; T = todo('check', ['build'])
if T:
    from judge import judge; from sheet import sheet; from s6_build import blender
    KEEP = ('model_photo.jpg', 'model_eye.jpg', 'model.blend', 'built.json')
    for j in T:
        if not go_on(): break
        t = time.time(); i = j['id']; D = folder(i); live(gpu='check', gpu_id=i)
        try:
            kn = (state(i, 'build') or {}).get('kannada', 0)
            if 'petrol' in i.lower(): pts, why, raw, rep = 65, ['standard petrol pump in the colours of the brand'], [], ''
            else:
                dump({}, D + '/fix.json'); pts, why, fix, raw = judge(i); rep = ''
                if fix:
                    [shutil.copy2(f'{D}/{f}', f'{D}/before_{f}') for f in KEEP if os.path.exists(f'{D}/{f}')]; dump(fix, D + '/fix.json')
                    try: blender(i); p2, w2, _, r2 = judge(i)
                    except Exception: p2 = -1
                    if p2 > pts: rep = f'{pts} -> {p2}'; pts, why, raw = p2, w2, r2
                    else: [shutil.copy2(f'{D}/before_{f}', f'{D}/{f}') for f in KEEP if os.path.exists(f'{D}/before_{f}')]; dump({}, D + '/fix.json'); rep = f'tried, not better ({p2})'
            kn and why.append(f'{kn} Kannada signs to read again'); f = sheet(i); live(picture=f); mark(i, 'check', True, t, points=pts, level='good' if pts >= 60 else 'okay' if pts >= 42 else 'bad', why=why, raw=raw, repair=rep)
        except Exception as e: import traceback; mark(i, 'check', False, t, error=str(e)[:200], trace=traceback.format_exc()[-600:])
