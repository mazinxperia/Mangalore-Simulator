# MG_LEVEL=Mangalore/Maps/Mangalore opens that level first. Runs a normal editor script in the silent mode (cmdlet.sh): MG_SCRIPT=name.py, MG_ARGS="a b=c". No waiting steps, answer goes to Saved/mrun_last/<name>.txt
import unreal,os,re
unreal.AssetRegistryHelpers.get_asset_registry().search_all_assets(True)
R_=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); n=os.environ['MG_SCRIPT']; ARGS=os.environ.get('MG_ARGS','').split(); t=open(R_+'Tools/Mangalore/build/'+n,encoding='utf-8').read().rstrip(); t=re.sub(r'await asyncio\.sleep\([^)]*\)','None',t).replace('await call_tool(','NOTOOL('); lv=os.environ.get('MG_LEVEL'); L=t.splitlines(); k=L[-1].rfind('json.dumps('); L[-1]=L[-1][:k]+'RESULT_='+L[-1][k:] if k>=0 else L[-1]; g=dict(ARGS=ARGS,__name__='x')
def NOTOOL(*a,**k): raise RuntimeError('no tool in silent mode')
g['NOTOOL']=NOTOOL; unreal.SystemLibrary.execute_console_command(None,'grass.Enable 0')
if lv: print('MGX level',unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/'+lv))
try: exec(compile('\n'.join(L),n,'exec'),g); r=str(g.get('RESULT_','ok'))
except BaseException as e: import traceback; r='FAILED '+repr(e)[:400]+' '+traceback.format_exc()[-500:]
os.makedirs(R_+'Saved/mrun_last',exist_ok=True); open(R_+'Saved/mrun_last/'+n+'.txt','w').write(r); print('MGX',r[:1800].replace('\n',' | '))
