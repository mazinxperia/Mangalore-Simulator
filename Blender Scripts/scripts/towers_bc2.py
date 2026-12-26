# Towers B and C, part 2: curtains, furniture, lamps, laundry, AC units, pots and plants, placed as light copies. Runs after city2.py
ME_=[]; 
for d in TB.values():
    for me,_,_ in d['life']:
        if me not in ME_: ME_.append(me)
LTW=library('Tower Small Parts',ME_); IX_={m.name:i for i,m in enumerate(ME_)}
def scatter3(name,items,coll,parent,view):
    """items = (mesh, category, matrix); keeps full turn, stretch and mirror of every copy"""
    n=len(items); me=bpy.data.meshes.new(name+' points'); me.vertices.add(n); D_=[M.decompose() for _,_,M in items]
    me.vertices.foreach_set('co',np.array([p for p,_,_ in D_],np.float32).ravel())
    for nm,v in(('rot',[q.to_euler() for _,q,_ in D_]),('scl',[s for _,_,s in D_])): a=me.attributes.new(nm,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([tuple(i) for i in v],np.float32).ravel())
    a=me.attributes.new('kind','INT','POINT'); a.data.foreach_set('value',np.array([IX_[m.name] for m,_,_ in items],np.int32)); me.update(); o=put(me,coll,name); o.parent=parent
    ng=bpy.data.node_groups.new('Place '+name,'GeometryNodeTree'); ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N_=ng.nodes; L_=ng.links
    gi=N_.new('NodeGroupInput'); go=N_.new('NodeGroupOutput'); ip=N_.new('GeometryNodeInstanceOnPoints'); ci=N_.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=LTW; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    def at_(nm,t): a=N_.new('GeometryNodeInputNamedAttribute'); a.data_type=t; a.inputs['Name'].default_value=nm; return next(s for s in a.outputs if s.enabled and s.name=='Attribute')
    e2=N_.new('FunctionNodeEulerToRotation'); L_.new(at_('rot','FLOAT_VECTOR'),e2.inputs[0]); L_.new(gi.outputs[0],ip.inputs['Points']); L_.new(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True; L_.new(at_('kind','INT'),ip.inputs['Instance Index']); L_.new(e2.outputs[0],ip.inputs['Rotation']); L_.new(at_('scl','FLOAT_VECTOR'),ip.inputs['Scale']); L_.new(ip.outputs[0],go.inputs[0])
    md=o.modifiers.new('Place copies','NODES'); md.node_group=ng; md.show_viewport=view; return o
WHERE={'Curtains':(3,False),'Room Furniture':(3,False),'Room Lights':(4,False),'Balcony Lights':(4,False),'AC Units':(5,True),'Laundry':(5,True),'Chairs and Tables':(5,True),'Balcony Pots':(6,False),'Sky Garden Plants':(6,True),'Roof Plants':(6,True),'Entrance Plants':(6,True)}
for q,d in TB.items():
    for cat,(i,view) in WHERE.items():
        L__=[t for t in d['life'] if t[1]==cat]
        if L__: scatter3(f'Tower {q} - {cat}',L__,d['sub'][i],d['empty'],view)
