"""What Claude saw in the photos (24 Dec 2026), one line per building: best photo, number of floors, special shapes -> hints.json
p = photo number, n = floors, roof = tiles / tent, glass = the whole front is glass, arch = arched windows, brick = brick walls, port = portico with n columns and pointed gable,
cap = coloured band, wall / two = colours where the photo is misleading, tpl = no usable photo: typical building of its kind, by = built by hand, same = same building as another one, r = own recipe"""
import json, os
H = dict(
 # malls
 P151=dict(p=0, n=6, panel=1), P153=dict(p=2, n=5, brick=1), P154=dict(p=2, n=5, panel=1), P156=dict(p=0, n=4, glass=1, panel=1),
 # hospitals
 P099=dict(p=0, n=9), P102=dict(p=1, n=6), P103=dict(p=0, n=6, glass=1, two='#8d2f35'), P104=dict(p=0, n=5), P105=dict(p=2, n=5), P106=dict(p=0, n=6), P107=dict(p=1, n=3), P108=dict(p=0, n=7, glass=1), P109=dict(p=1, n=9), P110=dict(p=0, n=6),
 P111=dict(p=0, n=6), P112=dict(p=0, n=5), P113=dict(p=0, n=12), P115=dict(p=0, n=6), P116=dict(p=0, n=4), P117=dict(p=1, n=2), P119=dict(p=0, n=6), P120=dict(tpl=1, n=4, wall='#d9d3dc', sign='#6b2a7a'), P122=dict(p=0, n=5), P124=dict(p=1, n=6), P125=dict(p=3, n=5, blank=1), P126=dict(p=0, n=5), P129=dict(p=0, n=11, arch=1),
 # colleges
 P060=dict(p=2, n=6), P061=dict(p=1, n=9), P063=dict(p=0, n=2), P064=dict(p=1, n=5), P065=dict(p=1, n=2, roof='tiles', brick=1), P066=dict(p=1, n=2, roof='tiles', brick=1, same='P065'), P068=dict(p=1, n=5), P070=dict(p=3, n=4), P071=dict(p=1, n=2, roof='tiles'), P074=dict(p=1, n=9), P076=dict(p=0, n=4, arch=1), P077=dict(p=0, n=7),
 P078=dict(p=0, n=4), P081=dict(p=0, n=4), P082=dict(p=0, n=2, roof='tiles'), P083=dict(p=1, n=5), P084=dict(p=0, n=7), P086=dict(p=0, n=7), P087=dict(p=2, n=2, roof='tiles', whole=1), P088=dict(p=0, n=3, arch=1), P090=dict(p=1, n=2, roof='tiles', brick=1, arch=1), P458=dict(p=1, n=10),
 # churches, temples, mosques
 P041=dict(p=0, r='church'), P042=dict(p=1, r='church'), P043=dict(p=2, by=1), P044=dict(p=0, r='church'), P045=dict(p=0, r='church'), P046=dict(p=1, r='church', roof='tiles'), P047=dict(p=0, r='church'),
 P230=dict(p=0, r='temple'), P231=dict(p=0, r='temple'), P232=dict(p=1, r='temple'), P234=dict(p=0, r='temple'), P237=dict(p=0, n=3), P163=dict(p=0, r='mosque'), P164=dict(p=2, n=4, arch=1, minaret=1),
 # stations, buses, market
 P180=dict(p=1, n=3, roof='tiles', arch=1), P181=dict(p=0, n=3, roof='tiles'), P037=dict(p=0, n=3, glass=0), P038=dict(r='shed'), P039=dict(r='shed'), P157=dict(r='shed'),
 # schools
 P204=dict(p=0, n=4), P205=dict(p=0, n=6, blank=1, stripes='#d9c3ad'), P206=dict(p=0, n=3), P208=dict(p=0, n=3, roof='tiles'), P209=dict(p=1, n=3), P210=dict(p=0, n=4), P211=dict(p=0, n=3, roof='tiles'), P214=dict(p=2, n=3), P216=dict(p=0, n=2, roof='tiles'), P218=dict(p=0, n=3, arch=1, port=4), P219=dict(p=1, n=4), P220=dict(p=0, n=3, roof='tiles'), P222=dict(p=0, n=3), P223=dict(p=0, n=3),
 # hotels
 P130=dict(p=0, n=4), P132=dict(p=0, n=8), P133=dict(p=1, n=11), P134=dict(p=0, n=10), P135=dict(p=1, n=8), P136=dict(p=0, n=6, brick=1), P137=dict(p=0, n=11), P138=dict(p=1, n=5), P140=dict(p=0, n=6), P141=dict(p=1, n=3), P142=dict(p=0, n=8), P143=dict(p=0, n=5),
 # halls, offices, flats, others
 P096=dict(p=0, by=1), P097=dict(p=0, n=2), P098=dict(p=2, n=2, port=6), P093=dict(p=0, n=7), P094=dict(p=0, n=3), P007=dict(p=0, n=20), P008=dict(tpl=1, n=2, wall='#7fa3bd'), P019=dict(p=0, n=25), P020=dict(p=3, n=22), P029=dict(p=1, n=32), P030=dict(p=2, n=28), P032=dict(p=0, n=14), P033=dict(p=0, n=4), P035=dict(p=2, n=30),
 P166=dict(p=1, r='clock'), P150=dict(p=1, n=2, roof='tiles'), P050=dict(by=1), P051=dict(p=0, n=3), P054=dict(p=0, n=3), P004=dict(p=0, n=5, glass=1))
# entrances: slab = metal roof on rods, drive = wide roof for cars, portal = high frame, tiles = small tiled porch, gable = pointed porch, shops = row of shops, flat = concrete roof on pillars, none
E = dict(slab='P151 P154 P110 P115 P116 P120 P124 P074 P076 P084 P086 P458 P164 P037 P132 P136 P141 P143 P051 P054 P004 P109', shops='P153 P156 P077 P219 P133 P134 P137 P033 P136', drive='P099 P102 P108 P111 P119 P126 P129 P060 P061 P180 P214 P135 P140 P007 P019 P020 P029 P030 P035 P032',
         portal='P103 P104 P204 P142', flat='P105 P106 P107 P112 P113 P117 P122 P125 P063 P064 P068 P070 P078 P083 P205 P209 P210 P223 P093 P097 P150 P008', tiles='P065 P066 P071 P082 P087 P090 P181 P208 P211 P216 P220 P130 P094', gable='P081 P088 P206 P222 P138')
# more: corr = open corridors, metres between the pillars; rl = railing; one = one long house; ex = place of the entrance (0 left .. 1 right); gl = kind of glass
X = dict(P078=dict(corr=3.), P088=dict(corr=2.9, rl='old', e='gable'), P211=dict(corr=3.2, rl='metal', one=1), P209=dict(corr=3.6, two='#a8433a'), P208=dict(corr=3.4, one=1), P222=dict(ex=.75), P181=dict(one=1, e='gable', ex=.42, wall='#e6e0d8', two='#7a3a30'), P130=dict(ex=.5, gl='blue'), P103=dict(gl='mirror'), P004=dict(gl='mirror'), P156=dict(gl='green'), P108=dict(gl='blue'), P109=dict(gl='green'),
         P090=dict(brick=2), P099=dict(gl='mirror'), P077=dict(gl='dark'), P019=dict(gl='blue'), P035=dict(gl='blue'), P214=dict(one=1, ex=.7), P216=dict(one=1), P220=dict(one=1), P223=dict(one=1), P060=dict(one=1), P125=dict(one=1), P051=dict(ex=.75))
for i, x in X.items(): H[i].update(x)
for i in 'P077 P084 P083 P081 P074 P124 P068 P076 P138 P102 P137'.split(): H[i]['nowing'] = 1      # the photo shows the whole front, the map has more houses in one
for k, v in E.items(): [H[i].__setitem__('e', k) for i in v.split()]
for i, x in X.items(): H[i].update(x)
json.dump(H, open(os.path.dirname(os.path.abspath(__file__)) + '/hints.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(len(H), 'buildings')
