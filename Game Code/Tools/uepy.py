import sys,json,subprocess,os
print(subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'ue.py'),'call_tool',json.dumps({'toolset_name':'editor_toolset.toolsets.python_scripting.PythonScriptingTools','tool_name':'execute_python','arguments':{'script':{'content':sys.stdin.read(),'language':'Python'}}}),'50'],capture_output=True,text=True,encoding='utf-8').stdout)
