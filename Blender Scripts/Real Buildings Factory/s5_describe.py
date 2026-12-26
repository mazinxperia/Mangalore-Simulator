"""Station 5, Qwen: surface, windows, roof, dirt; reads the signs from straightened close-ups"""
import time; from qwen import *; T = todo('describe', ['measure'])
MAIN = OB(floors={'type': 'integer', 'minimum': 1, 'maximum': 40}, wall_finish=EN('painted plaster', 'bare concrete', 'stone blocks', 'tiles', 'dark granite', 'brick', 'metal panels', 'glass', 'wood'), wall_colour=HX, second_colour=HX, trim_colour=HX, window_type=EN('sliding glass', 'hinged with frame', 'large fixed glass', 'louvred glass'), window_frame_colour=HX, window_glass=EN('clear', 'dark', 'green', 'blue', 'mirror'), metal_grills_on_windows=BO, curtains=EN('mostly closed', 'half open', 'blinds', 'none'), concrete_sunshade_over_windows=BO, roof=EN('flat with parapet', 'red clay tiles', 'metal sheet', 'dome', 'temple tower', 'concrete slab'), condition=EN('new and clean', 'slightly dirty', 'dirty and stained', 'old with moss'), behind_the_big_glass=EN('restaurant', 'shop with shelves', 'clothes shop', 'lobby or office'), style=S(60))
if T:
    with Qwen() as Q:
        for j in T:
            if not go_on(): break
            t = time.time(); D = folder(j['id']); live(gpu='describe', gpu_id=j['id'])
            try:
                P = load(D + '/plan.json'); d = Q.ask([Image.open(f"{D}/{P['photo']}_photo.jpg")], f'Photo of the outside of a building: {j["name"]}, Mangalore, India. Describe only this building for a 3D artist. Colours as they are in neutral daylight.', MAIN, 520); R = []
                for q in sorted((q for q in P['parts'] if 'sign' in q), key=lambda q: -(q['b'][1] - q['b'][0]) * (q['b'][3] - q['b'][2]))[:9 if j['type'] == 'Mall' else 6]:
                    c = Image.open(f'{D}/sign_{q["sign"]}.jpg'); c = c.resize((max(28, c.width), max(28, c.height)))
                    r = Q.ask([c], f'A sign at {j["name"]} in Mangalore, India. List every big line of text exactly as written (Kannada in Kannada letters, English in English). box = [x1, y1, x2, y2] of the line, 0 to 1000 of the picture. colour = colour of the letters. kind: board = printed board, letters = single letters fixed on a wall, picture = advertising picture, not a sign = something else.', OB(lines=A(OB(text=S(40), box={'type': 'array', 'items': {'type': 'integer', 'minimum': 0, 'maximum': 1000}, 'minItems': 4, 'maxItems': 4}, colour=HX), 4), kind=EN('board', 'letters', 'picture', 'not a sign')), 300, 640); R.append(dict(sign=q['sign'], **r))
                dump(dict(main=d, signs=R), f'{D}/text.json'); mark(j['id'], 'describe', True, t, signs=len(R))
            except Exception as e: mark(j['id'], 'describe', False, t, error=str(e)[:200])
