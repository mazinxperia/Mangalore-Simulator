README='''READ ME FIRST - NorthernSky City, Mangaluru
===========================================
You cannot break anything: press Ctrl+Z to undo.

LOOK AROUND
  Hold the middle mouse button (wheel) and move = turn around
  Scroll the wheel = zoom          Shift + middle mouse = slide
  Click something in the list, then press "." on the number pad = go to it
  Press Z, then choose "Rendered" = see real light and materials

SEE A PLACE THROUGH A CAMERA
  In the list open CAMERAS and click one. Press Ctrl + 0 on the number pad.
  01-09 city   10-17 compound   20-30 clubhouse rooms   40-48 flats   50-51 highway

MAKE A PICTURE
  Choose a camera as above, then press F12.

CHANGE THE TIME OF DAY  (top right corner, next to the word "Scene")
  1 SUNSET     2 DAY     3 NIGHT

CHANGE THE LIGHTS
  Right side panel > Scene tab (cone and ball icon) > Custom Properties
  inside_lights = clubhouse, flats, parking      city_lights = houses around
  street_lights = road and garden lamps          window_lights = homes in the tower
  0 = off, 1 = normal, 2 = brighter

THE FOLDERS (list at the top right)
  TOWER A                    A9 = the floor with real furnished flats
  TOWER B, TOWER C           same building as A, with their own balcony items
  2 COMPOUND                 podium, parking, gate, ramps, courts, garden
     2.8 CLUBHOUSE           pool, deck, gym, snooker, squash, lobby, party hall
  3 CITY AROUND              real map: land, roads, flyover, houses, trees, railway
     3.8 Place Names         yellow names that help you find places (not in pictures)
  4 HIGHWAY SHOPS            shops, billboards, direction boards
  5 VEHICLES                 traffic
  9 PARTS LIBRARY            hidden parts that are copied around. Do not delete.
  Click the eye icon beside a folder to hide or show it.

WHY TREES LOOK LIKE DOTS WHILE YOU WORK
  Real trees are switched off on screen so your PC stays fast.
  They appear in every picture (F12). To see them live: click a tree object,
  open the blue wrench tab, and press the small screen icon.

MOVE OR HIDE A TOWER
  Click "TOWER A - MOVE ME" (or B, or C) and press G. The whole tower follows.
  Click the eye icon beside a tower folder to hide or show that tower.
  In B and C the small things inside (curtains, beds, pots) show only in pictures.

Map data: OpenStreetMap contributors, Google Open Buildings, Overture Maps,
Copernicus DEM and Sentinel-2, Meta/WRI tree height map.
'''
tx=bpy.data.texts.new('READ ME FIRST'); tx.write(README); bpy.context.window.scene=sc
from mathutils import Euler
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active; sp.clip_end=30000; sp.clip_start=.2; sp.overlay.show_relationship_lines=False; sp.overlay.show_extras=False; sp.shading.type='SOLID'; sp.shading.color_type='MATERIAL'; sp.shading.light='STUDIO'; sp.shading.show_cavity=False
            r3=sp.region_3d; r3.view_perspective='PERSP'; r3.view_location=(5,-15,18); r3.view_distance=330; r3.view_rotation=Euler((math.radians(62),0,math.radians(28))).to_quaternion()
    if scr.name=='Layout':
        for ar in scr.areas:
            if ar.type in('DOPESHEET_EDITOR','TIMELINE'): ar.type='TEXT_EDITOR'; ar.spaces.active.text=tx; ar.spaces.active.top=0; ar.spaces.active.show_line_numbers=False
