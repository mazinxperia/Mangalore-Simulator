"""City Centre Mall for the photo set: signs, shop windows and street lamps lit, wet road. Needs looks.py first; the file City Centre Mall.blend is only opened, never saved."""
def princ(m): return next((q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None) if m and m.node_tree else None
def lit(sign=1.1, lamp=60., room=2.4):
    for n, e in (('street_lamp', lamp), ('room_warm', room)):
        b = princ(bpy.data.materials.get(n))
        if b: b.inputs['Emission Strength'].default_value = e
    for m in bpy.data.materials:
        if m.name.startswith(('sign_', 'cc_red', 'l_white', 'l_yellow', 'kn_')):
            b = princ(m)
            if not b: continue
            i = b.inputs['Base Color'].links
            if i: m.node_tree.links.new(i[0].from_socket, b.inputs['Emission Color'])
            else: b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value
            b.inputs['Emission Strength'].default_value = sign
def wet(names=('asphalt', 'road', 'tar'), rough=.10, dark=.55):
    for m in bpy.data.materials:
        b = princ(m)
        if not b or not any(w in m.name.lower() for w in names) or m.get('wet'): continue
        m['wet'] = 1; t = m.node_tree; L = t.links; n = t.nodes.new('ShaderNodeTexNoise'); g = t.nodes.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'], n.inputs['Vector']); n.inputs['Scale'].default_value = .35; n.inputs['Detail'].default_value = 5; r = t.nodes.new('ShaderNodeMapRange'); L.new(n.outputs[0], r.inputs[0]); r.inputs[1].default_value = .42; r.inputs[2].default_value = .56; r.inputs[3].default_value = rough; r.inputs[4].default_value = .38; [L.remove(l) for l in list(b.inputs['Roughness'].links)]; L.new(r.outputs[0], b.inputs['Roughness'])
        c = b.inputs['Base Color']; x = t.nodes.new('ShaderNodeHueSaturation'); x.inputs['Value'].default_value = dark
        if c.links: L.new(c.links[0].from_socket, x.inputs['Color'])
        else: x.inputs['Color'].default_value = c.default_value
        L.new(x.outputs[0], c); print('wet', m.name)
