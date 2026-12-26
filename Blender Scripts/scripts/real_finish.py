# Tidy the file for a first-time Blender user: guide text, sliders, clear names, no left-overs
say('finishing')
README='''READ ME FIRST - NorthernSky City, Mangaluru (REALISTIC VERSION 2)
==============================================================
You cannot break anything: press Ctrl+Z to undo.

KEEP THE FOLDER TOGETHER
  This file uses pictures from the folders "assets" and "mapdata" beside it.
  Do not move this file alone. Copy the whole Blender folder.

LOOK AROUND
  Hold the middle mouse button (wheel) and move = turn around
  Scroll the wheel = zoom          Shift + middle mouse = slide
  Click something in the list, then press "." on the number pad = go to it

MAKE A PICTURE
  1. Choose the light at the top right (next to the word "Scene")
  2. In the list open CAMERAS, click one, press Ctrl + 0 on the number pad
  3. Press F12. The first picture takes longer, the next ones are faster.
  4. In the picture window: Image > Save As

THE LIGHT (top right corner)
  1 SUNSET      golden sun, sun rays       cameras 01 05 09 20 46 52
  2 DAY         morning sun from the east  cameras 02 03 08 11 12 14 16 17
  3 NIGHT       just after sunset, lamps   cameras 01 04 07 10 20 54
  4 AFTERNOON   sun from the west          cameras 04 07 10 21 22 50 51 53 55
  5 ROOMS       soft daylight for inside   cameras 13 23-30 40-48 58-66 75

NEW IN VERSION 2 (made from real photos and videos)
  cameras 58-65 and 75   entrance tunnel, lobby, lift hall, light well, corridor, stairs, lift
  cameras 66 67          supermarket in Tower A
  cameras 68-71          second play area, basketball, football with net roof
  cameras 72 73 74       roof garden, name sign, red sky gardens

LIGHT SLIDERS
  Right side panel > Scene tab (cone and ball icon) > Custom Properties
  inside_lights = clubhouse, flats, parking     city_lights = houses and shops
  street_lights = street lamps and car lamps    window_lights = homes in the towers
  facade_lights = light lines on the towers     wet_roads = 1 looks like after rain
  0 = off, 1 = normal, 2 = brighter

WHY TREES, CARS AND PEOPLE LOOK LIKE DOTS WHILE YOU WORK
  There are 640,000 trees and plants. They are switched off on the screen so your
  PC stays fast. They appear in every picture (F12). To see one group live:
  click it, open the blue wrench tab, press the small screen icon.

THE FOLDERS (list at the top right)
  TOWER A, B, C               A9 = the floor with real furnished flats
                              A10 B10 C10 = lobby, lifts, corridors, stairs
  2 COMPOUND                  podium, parking, gate, ramps, courts, garden, clubhouse
  3 CITY AROUND               real map: hills, rivers, roads, houses, trees, railway
  4 HIGHWAY SHOPS             shops, hoardings, direction boards
  5 VEHICLES                  traffic (car lamps switch on in the evening)
  6 PEOPLE AND STREET LIFE    people, parked bikes, shop goods, wires
  9 PARTS LIBRARY             hidden parts that are copied around. Do not delete.
  Click the eye icon beside a folder to hide or show it.

MOVE A TOWER
  Click "TOWER A - MOVE ME" (or B, or C) and press G.

WHAT IS REAL AND WHAT IS A GUESS
  Real data: heights of the land and hills, roads, house positions, tree positions.
  Guess: tree types, house colours and windows, shop names, cars and people.

Map data: OpenStreetMap contributors, Overture Maps, Google Open Buildings, NASA SRTM,
Copernicus Sentinel-2 and DEM, Meta/WRI tree height map.
Free 3D models and textures: see assets/CREDITS.md
'''
tx=bpy.data.texts.get('READ ME FIRST') or bpy.data.texts.new('READ ME FIRST'); tx.clear(); tx.write(README)
for q in [q for q in bpy.data.texts if q!=tx]: bpy.data.texts.remove(q)                    # notes that came with downloaded models
DSC={'inside_lights':'Lights inside the clubhouse, show flats and parking','city_lights':'Windows and shops of the city','street_lights':'Street lamps, garden lamps and vehicle lamps','window_lights':'Homes in the three towers','facade_lights':'Light lines on the towers and the name sign','stair_lights':'Staircase lights','lobby_lights':'Ground floor lobby lights','wet_roads':'0 = dry, 1 = shining like after rain'}
for s in bpy.data.scenes:
    if 'haze_color' in s: s.id_properties_ui('haze_color').update(subtype='COLOR',min=0.,max=1.,description='Colour of the air in front of the far mountains')
for s in bpy.data.scenes:
    if 'wet_roads' not in s: s['wet_roads']=0.
    for k,d in DSC.items():
        if k in s: s[k]=float(s[k]); s.id_properties_ui(k).update(min=0,max=5 if k!='wet_roads' else 1,soft_max=2 if k!='wet_roads' else 1,description=d)
    s.render.resolution_x,s.render.resolution_y=1920,1080; s.render.resolution_percentage=100; s.cycles.samples=220; s.render.image_settings.file_format='PNG'; s.render.filepath='//renders/My picture '; s.render.use_persistent_data=False; s.cycles.denoising_use_gpu=False; s.cycles.use_auto_tile=True; s.cycles.tile_size=1280; s.render.use_border=False
def cam_(n): return next(o for o in bpy.data.objects if o.type=='CAMERA' and f'Camera {n} ' in o.name)
for k,n in(('SUNSET','01'),('DAY','17'),('NIGHT','01'),('AFTERNOON','55'),('ROOMS','40')): SC[k].camera=cam_(n)
# parts nobody uses any more
def used(): return {n.inputs['Collection'].default_value.name for g in bpy.data.node_groups for n in g.nodes if n.type=='COLLECTION_INFO' and n.inputs['Collection'].default_value}
for g in [g for g in bpy.data.node_groups if g.users==0]: bpy.data.node_groups.remove(g)
u=used(); gone=[]
for c in list(LIBC.children):
    if c.name not in u and c.objects and not any(k.name in u for k in c.children_recursive): gone.append(c.name); [drop(o) for o in list(c.objects)]; bpy.data.collections.remove(c)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True); print('   removed unused parts:',gone,flush=True)
# clear names
def tidy(col,fallback):
    for d in list(col):
        m=re.match(r'^(.*)\.(\d{3})$',d.name)
        if not m: continue
        b=m[1]; i=2
        while f'{b} {i}' in col: i+=1
        d.name=f'{b} {i}'
tidy(bpy.data.objects,'object'); tidy(bpy.data.collections,'folder'); tidy(bpy.data.scenes,'scene')
order=['1 SUNSET','2 DAY','3 NIGHT','4 AFTERNOON','5 ROOMS']; print('   scenes',[s.name for s in bpy.data.scenes])
miss=[i.name for i in bpy.data.images if i.source=='FILE' and i.users and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]; print('   missing pictures',miss,flush=True)
try: bpy.context.window.scene=SC['SUNSET']
except Exception as e: print('   scene',e)
hid=0
for o in bpy.data.objects:                                                 # heavy plants only in pictures, so the screen stays fast
    if o.type=='MESH' and o.data.name.startswith('Real ') and len(o.data.polygons)>4500: o.hide_viewport=True; hid+=1
print('   plants shown only in pictures',hid,flush=True)
def excl(lc):
    for k in lc.children:
        if k.collection.name.startswith('9 '): k.exclude=True
        else: excl(k)
for s in bpy.data.scenes:
    for vl in s.view_layers: excl(vl.layer_collection)
nv=sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH' and not o.hide_viewport and not any(m.type=='NODES' for m in o.modifiers)); print('   faces on screen',round(nv/1e6,2),'million',flush=True)
