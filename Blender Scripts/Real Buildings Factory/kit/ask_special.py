"""Kit way 1b: floors and what makes the building special -> added to answers.json"""
from ask import *
SP = ('wide roof edge', 'coloured stripes', 'pillars in another colour', 'slats or wooden screen', 'big glass wall', 'pointed roof or tower', 'round or arched windows', 'big name letters on the wall', 'entrance roof on pillars', 'deep boxes around the windows', 'coloured wall fields', 'round corner', 'domes', 'balconies', 'garden or fountain in front')
Q2 = [('rows', 'Count the floors: how many rows of windows are above each other on the front, from the ground to the roof? Name them one by one first.', OB(seen=S(240), answer={'type': 'integer', 'minimum': 1, 'maximum': 25})),
('special', 'Someone from the town recognises this building at once. Which three things of the building itself make it special? Choose the three strongest that you really see.', OB(seen=S(200), answer={'type': 'array', 'items': EN(*SP), 'minItems': 3, 'maxItems': 3}))]
if __name__ == '__main__':
    with Reader() as q:
        for i in IDS:
            D = f'{WORK}/{i}'; p = load(D + '/plan.json')['photo']; t = time.time(); im = Image.open(f'{D}/{p}_photo.jpg'); a = load(D + '/kit/answers.json', {}); n = {k: q.ask([im], BASE + x, sc, 260) for k, x, sc in Q2}; a.update(rows=n['rows']['answer'], special=n['special']['answer'], special_text=n['special']['seen']); dump(a, D + '/kit/answers.json'); print(i, round(time.time() - t), 's', n)
