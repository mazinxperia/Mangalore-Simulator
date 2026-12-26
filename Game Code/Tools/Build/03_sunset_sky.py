"""Blender: paint the sunset sky (sun almost gone, orange, small lit clouds) as one 360 degree picture for Unreal"""
import bpy,sys,os,math
A=sys.argv[sys.argv.index('--')+1:]; ROOT,BL=A[0],A[1]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
src=open(BL+'/scripts/sunset_sky.py',encoding='utf-8').read(); ns={}
l=bpy.data.lights.new('s','SUN'); o=bpy.data.objects.new('s',l); s.collection.objects.link(o)
class NG: nodes=[]
src=src.replace("s.compositing_node_group.nodes","[]").replace("s.view_settings.look='AgX - Punchy';","").replace("m('ADD',1.,m('MULTIPLY',lp.outputs['Is Diffuse Ray'],1.5))","m('ADD',1.,0.)"); src=src.replace('e[i].position=p/90.','e[i].position=min(p*2.1,88.)/90.').replace('(1.0,.24,.04)','(1.35,.36,.06)').replace('(1.10,.32,.07)','(1.4,.42,.09)').replace('(1.0,.35,.11)','(1.15,.42,.13)')          # orange reaches higher, clouds catch more fire
exec(compile(src,'sky','exec'),ns); ns['glowing'](s,BL,az=float(A[2]),el=float(A[3]),expo=0.)
c=bpy.data.cameras.new('c'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); co.rotation_euler=(math.pi/2,0,0); s.camera=co          # middle of the picture looks north (+y)
s.render.engine='CYCLES'; s.cycles.samples=4; s.cycles.use_denoising=False; s.cycles.device='CPU'; s.render.resolution_x,s.render.resolution_y=int(A[4]),int(A[4])//2; s.render.resolution_percentage=100; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='HDR'; s.render.filepath=ROOT+'/SourceFiles/Textures/Sky_Sunset.hdr'; bpy.ops.render.render(write_still=True); print('SKY ok',os.path.getsize(s.render.filepath)); print('ALLDONE',flush=True); os._exit(0)
