# Blender: list everything in the model (shapes, copies, materials) -> SourceFiles/Layout/inventory.json
import bpy,json,os,sys,re
import numpy as np
OUT=sys.argv[sys.argv.index('--')+1]
def path(c,t={}):
    if not t:
        def w(k,p):
            for q in k.children: t.setdefault(q.name,p+'/'+q.name); w(q,p+'/'+q.name)
        w(bpy.context.scene.collection,'')
    return t.get(c.name,c.name)
R=[]
for o in bpy.data.objects:
    if o.type not in('MESH','LIGHT','CAMERA') or not o.users_collection: continue
    p=path(o.users_collection[0]); m=[x for x in o.modifiers if x.type=='NODES']; r=dict(n=o.name,t=o.type,c=p,d=o.data.name)
    if o.type=='MESH': r.update(f=len(o.data.polygons),v=len(o.data.vertices),mats=[x.name for x in o.data.materials if x],uv=len(o.data.uv_layers),nodes=bool(m))
    if m:
        g=m[0].node_group; r['lib']=[n.inputs['Collection'].default_value.name for n in g.nodes if n.type=='COLLECTION_INFO' and n.inputs['Collection'].default_value]; k=o.data.attributes.get('kind')
        if k: a=np.empty(len(k.data),np.int32); k.data.foreach_get('value',a); u,c=np.unique(a,return_counts=True); r['kinds']={int(x):int(y) for x,y in zip(u,c)}
    R.append(r)
M={}
for m in bpy.data.materials:
    if not m.users or not m.node_tree: continue
    d={'avg':None,'tex':[],'rough':None,'metal':0,'emit':None,'alpha':False,'imgs':[]}
    for n in m.node_tree.nodes:
        if n.type=='BSDF_DIFFUSE' and not n.inputs[0].is_linked and d['avg'] is None: d['avg']=[round(v,4) for v in n.inputs[0].default_value[:3]]
        if n.type=='BSDF_PRINCIPLED':
            if not n.inputs['Base Color'].is_linked: d['base']=[round(v,4) for v in n.inputs['Base Color'].default_value[:3]]
            if not n.inputs['Roughness'].is_linked: d['rough']=round(n.inputs['Roughness'].default_value,3)
            if not n.inputs['Metallic'].is_linked: d['metal']=round(n.inputs['Metallic'].default_value,3)
            if n.inputs['Emission Strength'].is_linked or n.inputs['Emission Strength'].default_value>0: d['emit']=[round(v,3) for v in n.inputs['Emission Color'].default_value[:3]]
        if n.type=='EMISSION': d['emit']=[round(v,3) for v in n.inputs[0].default_value[:3]]
        if n.type=='BSDF_TRANSPARENT': d['alpha']=True; d['tint']=[round(v,3) for v in n.inputs[0].default_value[:3]]
        if n.type=='TEX_IMAGE' and n.image:
            if n.image.name not in d['imgs']: d['imgs'].append(n.image.name)
            if n.image.name.endswith('Diffuse'):
                l=n.inputs[0].links; s=None
                if l and l[0].from_node.type=='MAPPING': s=round(1/max(l[0].from_node.inputs['Scale'].default_value[0],1e-6),2)
                d['tex'].append([n.image.name[:-8],s])
        if n.type=='MIX' and len(n.inputs)>7 and not n.inputs[6].is_linked and 'mix6' not in d: d['mix6']=[round(v,4) for v in n.inputs[6].default_value[:3]]
        if n.type=='MATH' and n.operation=='MULTIPLY' and not n.inputs[1].is_linked and n.inputs[1].default_value>1.5 and d['emit']: d['strength']=round(n.inputs[1].default_value,2)
    M[m.name]=d
L={c.name:[(o.name,o.data.name,len(o.data.polygons)) for o in c.objects if o.type=='MESH'] for k in bpy.data.collections if k.name.startswith('9 PARTS') for c in k.children}
json.dump(dict(objects=R,materials=M,libs=L),open(OUT,'w'),indent=0); print('INV objects',len(R),'materials',len(M),'libs',len(L)); print('ALLDONE',flush=True); os._exit(0)
