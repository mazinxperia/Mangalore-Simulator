# small client for the local Unreal connection: python ue.py tool '{"json":1}'   (read-only unless the tool changes something)
import sys as _s
try: _s.stdout.reconfigure(encoding='utf-8')
except Exception: pass
import json,sys,urllib.request
import os; U='http://127.0.0.1:%s/mcp'%os.environ.get('UEPORT','8000'); H={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
def post(d,t=60):
    r=urllib.request.urlopen(urllib.request.Request(U,json.dumps(d).encode(),H),timeout=t); s=r.read().decode('utf-8','replace'); i=r.headers.get('Mcp-Session-Id')
    if i: H['Mcp-Session-Id']=i
    if s.lstrip().startswith(('event:','data:')): s=[l[5:] for l in s.splitlines() if l.startswith('data:')][-1]
    return json.loads(s) if s.strip() else None
post({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'setup-check','version':'1'}}}); post({'jsonrpc':'2.0','method':'notifications/initialized'})
r=post({'jsonrpc':'2.0','id':2,'method':'tools/call','params':{'name':sys.argv[1],'arguments':json.loads(sys.argv[2] if len(sys.argv)>2 else '{}')}},int(sys.argv[3]) if len(sys.argv)>3 else 60)
for c in r.get('result',{}).get('content',[]): print(c.get('text','')[:200000])
if 'error' in r: print('ERROR',r['error'])
