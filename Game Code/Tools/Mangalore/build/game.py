"""Talk to the running game (started without the editor) over Unreal's own local connection (this PC only).
from game import G;  g=G();  g.call('Engine.ConsoleSubsystem','Tool',{...});  g.cmd('stat fps')"""
import json,urllib.request,urllib.error,os,time
class G:
    U='http://127.0.0.1:%s/mcp'%os.environ.get('UEPORT','8000')
    def __init__(s): s.H={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}; s.n=1; s.post({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'game-test','version':'1'}}}); s.post({'jsonrpc':'2.0','method':'notifications/initialized'})
    def post(s,d,t=60):
        try: r=urllib.request.urlopen(urllib.request.Request(s.U,json.dumps(d).encode(),s.H),timeout=t)
        except urllib.error.HTTPError as e: raise RuntimeError('HTTP %d %s'%(e.code,e.read().decode('utf-8','replace')[:600]))
        x=r.read().decode('utf-8','replace'); i=r.headers.get('Mcp-Session-Id')
        if i: s.H['Mcp-Session-Id']=i
        if x.lstrip().startswith(('event:','data:')): x=[l[5:] for l in x.splitlines() if l.startswith('data:')][-1]
        return json.loads(x) if x.strip() else None
    def rpc(s,m,p,t=60): s.n+=1; return s.post({'jsonrpc':'2.0','id':s.n,'method':m,'params':p},t)
    def meta(s,name,args,t=60): r=s.rpc('tools/call',{'name':name,'arguments':args},t); return '\n'.join(c.get('text','') for c in r.get('result',{}).get('content',[]))+(' ERROR '+json.dumps(r['error']) if 'error' in r else '')
    def call(s,ts,tool,args={},t=60): return s.meta('call_tool',{'toolset_name':ts,'tool_name':tool,'arguments':args},t)
