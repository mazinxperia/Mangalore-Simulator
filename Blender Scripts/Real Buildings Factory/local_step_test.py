# same AI, but short single questions with fixed answers; the photo is read only once
import sys; src = open('local_first_test.py', encoding='utf-8').read().split('N = lambda')[0]; exec(src)
E1 = lambda *v: OB(seen=S(160), answer=EN(*v)); BASE = 'Look only at the main building in the photo, not at neighbours, trees, cars or signs in front. First say in a few words what you see, then answer. '
QS = [('kind', 'What kind of building is it? Signs with several big shop brands mean a mall.', E1('mall','single shop','hospital','apartment tower','office','college or school','church','temple','mosque','petrol pump','house','hotel')),
('floors', 'Count the floors from the ground to the roof. List what you see on each floor first.', OB(seen=S(300), answer={'type':'integer','minimum':1,'maximum':40})),
('wall', 'What covers most of the outside wall, between the windows? Smooth big squares with thin joints are aluminium panels.', E1('painted plaster','small tiles','natural stone','aluminium panels','bare brick','bare concrete','almost everything is glass')),
('wall_colour', 'What is the main colour of the wall, not of the glass or the signs?', E1('white','cream','yellow','orange','brown','red','pink','grey','blue','green','black')),
('second_colour', 'Which second colour is used on the wall, frames or pillars?', E1('none','white','cream','yellow','orange','brown','red','pink','grey','blue','green','black')),
('windows', 'Which type are most of the windows?', E1('small windows in rows','long window bands','big glass wall over several floors','arched windows','shop glass on the ground floor only')),
('grill', 'Are there steel grills in front of the windows?', E1('yes','no')), ('glass_front', 'Is there one big glass wall over two or more floors?', E1('yes, left','yes, middle','yes, right','no')),
('ground', 'What is at the ground floor?', E1('shops with glass','glass lobby','open parking','covered entrance porch','plain wall with windows')),
('roof', 'What is the roof like?', E1('flat with low wall','clay tiles','metal sheet','dome','spire','not visible')), ('stains', 'How old does the wall look?', E1('new and clean','a few stains','many stains'))]
J = {j['id']: j for j in jobs()}
with Slow() as q:
    for i in sys.argv[1:]:
        im = Image.open(J[i]['photos'][0]); t = time.time(); r = {}
        for k, x, sc in QS: r[k] = q.ask([im], BASE + x, sc, 220)['answer']
        print(i, J[i]['name'], round(time.time() - t), 's', json.dumps(r, ensure_ascii=False))
