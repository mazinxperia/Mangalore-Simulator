import sys,time,base64,io,json,subprocess,urllib.request; sys.stdout.reconfigure(encoding='utf-8'); sys.path.append(r'D:\AI Models\programs\py\Lib\site-packages'); from PIL import Image
W=r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Blender Models\Mangalore Real Places\Factory\work'+'\\'; M=r'D:\AI Models\models\Qwen3-VL-8B-Instruct-GGUF'+'\\'
s=subprocess.Popen([r'D:\AI Models\programs\llama\llama-server.exe','-m',M+'Qwen3VL-8B-Instruct-Q4_K_M.gguf','--mmproj',M+'mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf','--host','127.0.0.1','--port','8099','-c','8192','-ngl','99'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x08000000)
def call(u,d=None): return json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8099'+u,data=json.dumps(d).encode() if d else None,headers={'Content-Type':'application/json'}),timeout=90))
def ask(I,q,n,sch):
    C=[]
    for f in I: i=Image.open(f).convert('RGB'); i.thumbnail((1000,1000)); b=io.BytesIO(); i.save(b,'JPEG',quality=90); C.append({'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()}})
    t=time.time(); r=call('/v1/chat/completions',dict(messages=[dict(role='user',content=C+[{'type':'text','text':q}])],temperature=.1,repeat_penalty=1.08,max_tokens=n,response_format={'type':'json_schema','json_schema':{'name':'a','strict':True,'schema':sch}})); return round(time.time()-t,1),r['choices'][0]['message']['content']
A={'type':'object','properties':{'parts':{'type':'array','maxItems':16,'items':{'type':'string','maxLength':34}}},'required':['parts'],'additionalProperties':False}
E={'type':'object','properties':{'missing_in_model':{'type':'array','maxItems':8,'items':{'type':'string','maxLength':70}},'wrong_in_model':{'type':'array','maxItems':8,'items':{'type':'string','maxLength':70}}},'required':['missing_in_model','wrong_in_model'],'additionalProperties':False}
try:
    for _ in range(60):
        try:
            if call('/health').get('status')=='ok': break
        except Exception: pass
        time.sleep(1)
    for i,k in (('C_KFC',2),('P154',2),('P113',0)): print(i,'PARTS',*ask([W+f'{i}\\{k}_photo.jpg'],'Look at the main building only. List every different kind of building part you can see on its outside, each as a short visual name of 1 to 3 words that a person could point at (shape and material, for example "wooden shutter"). No people, cars, trees.',260,A))
    for i,k in (('C_KFC',2),('P113',0)): print(i,'REPAIR',*ask([W+f'{i}\\{k}_photo.jpg',W+f'{i}\\model_photo.jpg'],'Picture 1 is the real building. Picture 2 is our 3D model of it. Compare only the building. Which parts of the real building are missing in the model, and what is wrong in the model? Be specific about where.',420,E))
finally: s.kill()
