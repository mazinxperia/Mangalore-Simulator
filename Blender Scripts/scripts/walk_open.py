"""Opens the walk-through copy ready to fly. Used by "Walk Through NorthernSky.bat" """
import bpy,os,math,sys,time
from mathutils import Vector
PLACES={'ONE':'Camera 17 ','TWO':'Camera 10 ','THREE':'Camera 20 ','FOUR':'Camera 11 ','FIVE':'Camera 55 ','SIX':'Camera 04 ','SEVEN':'Camera 03 ','EIGHT':'Camera 05 ','NINE':'Camera 46 '}
NAMES='1 Towers  2 Gate  3 Pool  4 Garden  5 Entrance road  6 NH66  7 Pumpwell  8 River  9 Balcony'
def v3d():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type=='VIEW_3D': return w,a,next(r for r in a.regions if r.type=='WINDOW')
    return None
def jump(k):
    q=v3d(); r3=q[1].spaces.active.region_3d; c=next(o for o in bpy.data.objects if o.type=='CAMERA' and PLACES[k] in o.name); m=c.matrix_world; r3.view_perspective='PERSP'; r3.view_rotation=m.to_quaternion(); r3.view_distance=1.; r3.view_location=m.translation+m.to_quaternion()@Vector((0,0,-1.)); q[1].spaces.active.lens=c.data.lens*1.35
class NS_OT_jump(bpy.types.Operator):
    bl_idname='view3d.ns_jump'; bl_label='Jump to a place'; key:bpy.props.StringProperty()
    def execute(s,c): jump(s.key); fly(); return {'FINISHED'}
def fly():
    w,a,r=v3d()
    with bpy.context.temp_override(window=w,area=a,region=r): bpy.ops.view3d.walk('INVOKE_DEFAULT')
class NS_OT_fly(bpy.types.Operator):
    bl_idname='view3d.ns_fly'; bl_label='Fly around'
    def execute(s,c): fly(); return {'FINISHED'}
def bar(s,c): s.layout.label(text='Press F to fly.   Jump:  '+NAMES)
def setup():
    if not v3d(): return .3
    for c in(NS_OT_jump,NS_OT_fly): bpy.utils.register_class(c)
    p=bpy.context.preferences; w=p.inputs.walk_navigation; w.walk_speed=9.; w.walk_speed_factor=5.; w.mouse_speed=.8; w.use_gravity=False; p.view.show_splash=False
    km=bpy.context.window_manager.keyconfigs.addon.keymaps.new(name='3D View',space_type='VIEW_3D'); om=bpy.context.window_manager.keyconfigs.addon.keymaps.new(name='Object Mode',space_type='EMPTY')
    for m in(km,om):
        for k in PLACES: m.keymap_items.new('view3d.ns_jump',k,'PRESS',head=True).properties.key=k
        m.keymap_items.new('view3d.ns_fly','F','PRESS',head=True)
    bpy.types.VIEW3D_HT_header.prepend(bar); W,a,r=v3d(); s=a.spaces.active; s.overlay.show_overlays=False; s.show_gizmo=False; s.clip_start=.15; s.clip_end=60000; s.shading.type='RENDERED'; jump('ONE')
    with bpy.context.temp_override(window=W,area=a,region=r):
        try: bpy.ops.screen.screen_full_area('INVOKE_DEFAULT',use_hide_panels=False)
        except Exception as e: print('full',e)
    if 'NS_TEST' in os.environ: bpy.app.timers.register(test,first_interval=2.)
    else: bpy.app.timers.register(lambda:(fly(),None)[1],first_interval=1.5)
ST=[0]
def test():
    """speed and picture check, then leaves the window open"""
    out=os.environ['NS_TEST']; ks=['ONE','TWO','FIVE','SIX']; w,a,r=v3d(); i=ST[0]
    if i>=len(ks)*2: jump('ONE'); print('TESTDONE',flush=True); bpy.app.timers.register(lambda:(fly(),None)[1],first_interval=1.); return None
    if i%2==0: jump(ks[i//2]); a.tag_redraw(); ST[0]+=1; return 7. if i==0 else 3.
    with bpy.context.temp_override(window=w,area=a,region=r):
        t=time.time(); n=12
        for _ in range(n): a.spaces.active.region_3d.view_location.x+=.05; bpy.ops.wm.redraw_timer(type='DRAW_WIN',iterations=1)
        print('SPEED',ks[i//2],'frames per second',round(n/(time.time()-t),1),flush=True); bpy.ops.screen.screenshot(filepath=f'{out}/w{i//2}.png')
    ST[0]+=1; return .3
bpy.app.timers.register(setup,first_interval=1.)
