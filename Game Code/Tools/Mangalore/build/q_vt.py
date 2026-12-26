# Unreal: which textures are "virtual" and which surfaces and meshes use them (they may crash the Lumen step). Needs no level
import unreal,json,collections
ar=unreal.AssetRegistryHelpers.get_asset_registry(); eal=unreal.EditorAssetLibrary; f=unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath('/Script/Engine','Texture2D')],package_paths=['/Game'],recursive_paths=True); V=[]
for a in ar.get_assets(f):
    v=str(a.get_tag_value('VirtualTextureStreaming') or '')
    if v.lower()=='true': V.append(str(a.package_name))
o=dict(virtual=len(V)); seen=collections.defaultdict(set); opt=unreal.AssetRegistryDependencyOptions(include_soft_package_references=False,include_hard_package_references=True,include_searchable_names=False,include_soft_management_references=False,include_hard_management_references=False)
lev=set(V)
for step in range(4):
    nx=set()
    for p in lev:
        for r in(ar.get_referencers(p,opt) or []):
            r=str(r)
            if r not in seen: seen[r].add(p); nx.add(r)
    lev=nx
o['users']=collections.Counter('/'.join(r.split('/')[:5]) for r in seen).most_common(30); o['meshes']=sorted(r for r in seen if '/SM_' in r)[:60]; o['tex']=sorted({'/'.join(v.split('/')[:5]) for v in V})[:20]
json.dumps(o)
