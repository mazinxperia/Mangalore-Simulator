"""Shows if a .blend file finds all its pictures. fix=1 looks for lost ones at their new place and saves. blender -b file.blend -P check_links.py -- [fix=1]"""
import bpy, os, sys
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; N = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/'); lost = ok = fixed = 0; W = []
for L in (bpy.data.images, bpy.data.libraries, bpy.data.sounds, bpy.data.fonts):
    for i in L:
        p = i.filepath
        if not p or getattr(i, 'packed_file', None) or p.startswith('<') or getattr(i, 'source', '') == 'GENERATED' or getattr(i, 'type', '') == 'RENDER_RESULT': continue
        f = os.path.normpath(bpy.path.abspath(p)).replace('\\', '/')
        if os.path.exists(f): ok += 1; continue
        for a, b in (('3 Game project/', '/Game Project/'), ('4 Blender models/', '/Blender Models/'), ('Unreal Projects/NorthernSkyCity', 'Game Project/NorthernSkyCity'), ('/Blender/', '/Blender Models/'), ('Windows/Fonts/', 'C:/Windows/Fonts/')):
            if a in f:
                g = (b if ':' in b else N + '/' + b.strip('/') + '/') + f.split(a, 1)[1].lstrip('/')
                if os.path.exists(g) and 'fix=1' in A: i.filepath = g if ':' in b else bpy.path.relpath(g); fixed += 1; break
        else: lost += 1; W.append(f[-70:])
if fixed: bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile()
print('@@', os.path.basename(bpy.data.filepath), 'found', ok, 'repaired', fixed, 'lost', lost, W[:3])
