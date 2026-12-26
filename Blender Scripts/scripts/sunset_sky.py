"""Glowing sunset like the user's beach photo: blue above, orange at the sea, small lit clouds, low sun disc.  Used by sunset_pictures.py"""
import bpy,math,os
from mathutils import Vector
AZ,EL=283.,3.6
def glowing(s,root,az=AZ,el=EL,cloudturn=0.,expo=1.35):
    w=bpy.data.worlds.get('Glowing Sunset Sky') or bpy.data.worlds.new('Glowing Sunset Sky'); w.use_nodes=True; t=w.node_tree; t.nodes.clear(); s.world=w; L=t.links
    def n(typ,ins=None,out=0,**k):
        d=t.nodes.new(typ); [setattr(d,a,b) for a,b in k.items()]
        for a,b in (ins or {}).items():
            if hasattr(b,'is_output'): L.new(b,d.inputs[a])
            else: d.inputs[a].default_value=b
        return d.outputs[out]
    m=lambda op,a,b=0.,c=False:n('ShaderNodeMath',{0:a,1:b},operation=op,use_clamp=c); v=lambda op,a,b:n('ShaderNodeVectorMath',{0:a,1:b},operation=op)
    dot=lambda a,b:n('ShaderNodeVectorMath',{0:a,1:b},out=1,operation='DOT_PRODUCT'); rng=lambda x,a,b,c=0.,d=1.:n('ShaderNodeMapRange',{0:x,1:a,2:b,3:c,4:d},interpolation_type='SMOOTHSTEP')
    def mix(f,a,b): d=t.nodes.new('ShaderNodeMix'); d.data_type='RGBA'; [L.new(x,d.inputs[i]) if hasattr(x,'is_output') else setattr(d.inputs[i],'default_value',x if i==0 else (*x[:3],1)) for i,x in((0,f),(6,a),(7,b))]; return d.outputs[2]
    def ramp(f,st):
        d=t.nodes.new('ShaderNodeValToRGB'); L.new(f,d.inputs[0]); e=d.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for i,(p,c) in enumerate(st): e[i].position=p/90.; e[i].color=(*c,1)
        return d.outputs[0]
    D=n('ShaderNodeTexCoord'); z=n('ShaderNodeSeparateXYZ',{0:D},out=2); deg=m('MULTIPLY',m('ARCSINE',m('MAXIMUM',z,0.)),57.2958); f=m('DIVIDE',deg,90.); a,e_=math.radians(az),math.radians(el); sd=(math.sin(a)*math.cos(e_),math.cos(a)*math.cos(e_),math.sin(e_)); ca=dot(D,sd)
    near=ramp(f,[(0,(.62,.13,.022)),(2.5,(.72,.19,.036)),(6,(.66,.25,.075)),(9.5,(.42,.27,.17)),(15,(.17,.22,.31)),(25,(.065,.135,.31)),(80,(.024,.062,.20))]); away=ramp(f,[(0,(.13,.10,.15)),(4,(.24,.13,.15)),(11,(.21,.165,.22)),(20,(.11,.155,.27)),(35,(.055,.115,.27)),(80,(.024,.062,.20))]); sky=mix(rng(ca,-.45,.93),away,near)
    img=bpy.data.images.load(root+'/assets/polyhaven/hdri/evening_road_01_puresky_8k.hdr',check_existing=True); rot=(.5-.86)*2*math.pi-math.atan2(math.cos(a),math.sin(a))+math.radians(cloudturn); d=n('ShaderNodeMapping',{'Vector':D,'Rotation':(0,0,rot)}); tx=n('ShaderNodeTexEnvironment',{'Vector':d},image=img); c=t.nodes.new('ShaderNodeSeparateColor'); L.new(tx,c.inputs[0]); rb=m('DIVIDE',c.outputs[0],m('ADD',c.outputs[2],.001)); mask=m('MULTIPLY',rng(rb,.56,1.02),rng(deg,2.5,9.)); lum=c.outputs[1]
    lit=ramp(f,[(0,(1.0,.24,.04)),(10,(1.10,.32,.07)),(20,(1.0,.35,.11)),(35,(.60,.33,.22)),(70,(.26,.25,.31))]); lit=mix(rng(ca,-.6,.7),(.34,.20,.22),lit); shade=ramp(f,[(0,(.15,.065,.07)),(12,(.11,.075,.11)),(30,(.055,.07,.125)),(70,(.035,.052,.115))]); edge=m('MULTIPLY',mask,m('SUBTRACT',1.,mask)); br=rng(rb,1.30,.66); cl=mix(br,shade,lit); sky=mix(m('MULTIPLY',mask,.94),sky,cl)
    ang=m('MULTIPLY',m('ARCCOSINE',m('MINIMUM',ca,1.)),57.2958); glow=m('ADD',m('MULTIPLY',m('EXPONENT',m('MULTIPLY',ang,-.45)),1.1),m('MULTIPLY',m('EXPONENT',m('MULTIPLY',ang,-.10)),.26)); disc=rng(ang,.62,.50)
    add=lambda a_,col,k:v('ADD',a_,n('ShaderNodeVectorMath',{0:col,'Scale':k},operation='SCALE')); sky=add(sky,(1.,.34,.06),glow); sky=add(sky,(7.5,3.9,.75),disc)
    L.new(n('ShaderNodeBackground',{'Color':sky,'Strength':1.}),n('ShaderNodeOutputWorld').node.inputs[0]) if 0 else None
    bg=t.nodes.new('ShaderNodeBackground'); lp=t.nodes.new('ShaderNodeLightPath'); L.new(m('ADD',1.,m('MULTIPLY',lp.outputs['Is Diffuse Ray'],1.5)),bg.inputs[1]); o=t.nodes.new('ShaderNodeOutputWorld'); L.new(sky,bg.inputs[0]); L.new(bg.outputs[0],o.inputs[0])
    l=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'); l.data.energy=3.6; l.data.color=(1.,.40,.12); l.data.angle=math.radians(.9); l.rotation_euler=Vector((math.sin(a)*math.cos(.10),math.cos(a)*math.cos(.10),math.sin(.10))).to_track_quat('Z','Y').to_euler(); l.hide_render=False
    s.view_settings.exposure=expo; s.view_settings.look='AgX - Punchy'; s.cycles.sample_clamp_direct=5.
    hz=next((q for q in s.compositing_node_group.nodes if q.name.startswith('DISTANCE HAZE')),None)
    return hz
