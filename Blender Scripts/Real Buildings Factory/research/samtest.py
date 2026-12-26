import sys,time,json,numpy as np,torch,cv2; from PIL import Image; from transformers import Sam3Processor,Sam3Model
sys.stdout.reconfigure(encoding='utf-8'); W=r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Blender Models\Mangalore Real Places\Factory\work'; OUT=sys.argv[1]
p=Sam3Processor.from_pretrained(r'D:\AI Models\models\sam3'); m=Sam3Model.from_pretrained(r'D:\AI Models\models\sam3',dtype=torch.float16).to('cuda').eval()
def enc(im): q=p(images=im,return_tensors='pt').to('cuda'); return m.get_vision_features(pixel_values=q.pixel_values.half())
def one(im,v,w,t=.45):
    x=p(text=w,return_tensors='pt').to('cuda'); r=p.post_process_instance_segmentation(m(vision_embeds=v,**x),threshold=t,mask_threshold=.5,target_sizes=[im.size[::-1]])[0]; return r['masks'].cpu().numpy().astype(np.uint8),r['scores'].tolist()
def iou(z,y):
    a,b=cv2.boundingRect(z),cv2.boundingRect(y); w=max(0,min(a[0]+a[2],b[0]+b[2])-max(a[0],b[0])); h=max(0,min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1])); n=w*h; return n/(a[2]*a[3]+b[2]*b[3]-n)
with torch.no_grad():
    # 1 right words for this one building
    im=Image.open(W+r'\C_KFC\2_photo.jpg').convert('RGB'); v=enc(im); V=np.array(im)[:,:,::-1].copy(); C=[(0,200,255),(255,120,0),(0,0,255),(200,0,200),(80,255,80),(255,255,0),(0,140,255),(160,160,255)]
    for i,w in enumerate(['louver','vertical slat','vertical concrete fin','wooden beam','glass door','entrance steps','window frame','planter']):
        Z,s=one(im,v,w); print('KFC word',repr(w),'found',len(Z),'best',round(max(s),2) if s else '-')
        if w in ('vertical slat','glass door','entrance steps','planter') or w=='vertical concrete fin' and not len(one(im,v,'vertical slat')[0]):
            for z in Z: V[z>0]=(V[z>0]*.45+np.array(C[i])*.55).astype(np.uint8)
    cv2.imwrite(OUT+r'\kfc_words.jpg',V)
    # 2 whole picture or four enlarged quarters
    for i,k,w in (('P113',0,'window'),('P154',2,'window'),('P044',0,'pillar')):
        im=Image.open(f'{W}\\{i}\\{k}_photo.jpg').convert('RGB'); a=len(one(im,enc(im),w)[0]); X,Y=im.size; n=0
        for x in (0,1):
            for y in (0,1): c=im.crop((int(x*X*.45),int(y*Y*.45),int(x*X*.45+X*.55),int(y*Y*.45+Y*.55))); n+=len(one(c,enc(c),w)[0])
        print(i,w,'whole picture',a,'| four enlarged parts',n,'(with doubles on the seams)')
    # 3 several words in one go
    words=['window','door','pillar','balcony','railing','shop sign','canopy','archway']; im=Image.open(W+r'\P044\0_photo.jpg').convert('RGB'); v=enc(im); torch.cuda.synchronize(); t=time.time(); A=[len(one(im,v,w)[0]) for w in words]; torch.cuda.synchronize(); t1=time.time()-t
    try:
        import copy
        def ex(o,n):
            if torch.is_tensor(o): return o.expand(n,*o.shape[1:]) if o.shape[0]==1 else o
            if isinstance(o,(list,tuple)): return type(o)(ex(q,n) for q in o)
            return o
        v2=copy.copy(v)
        for k in list(v.keys()): v2[k]=ex(v[k],len(words))
        x=p(text=words,return_tensors='pt',padding=True).to('cuda'); torch.cuda.synchronize(); t=time.time(); r=p.post_process_instance_segmentation(m(vision_embeds=v2,**x),threshold=.45,mask_threshold=.5,target_sizes=[im.size[::-1]]*len(words)); torch.cuda.synchronize(); t2=time.time()-t; B=[len(q['masks']) for q in r]; print('8 words one by one',round(t1,2),'s',A,'| all together',round(t2,2),'s',B,'| memory GB',round(torch.cuda.max_memory_allocated()/1e9,1))
    except Exception as e: print('together failed:',str(e)[:200])
    # 4 SAM 3 as judge: same words on photo and on our model picture
    for i,k in (('P044',0),('P113',0),('P154',2),('C_KFC',2)):
        a=Image.open(f'{W}\\{i}\\{k}_photo.jpg').convert('RGB'); b=Image.open(f'{W}\\{i}\\model_photo.jpg').convert('RGB').resize(a.size); va,vb=enc(a),enc(b); T=[]
        for w in ('window','door','pillar','shop sign','railing','archway','canopy'):
            A,B=one(a,va,w)[0],one(b,vb,w)[0]; A=[z for z in A if z.sum()>200]; B=[z for z in B if z.sum()>200]; hit=0; used=set()
            for z in A:
                best=max(((iou(z,y),j) for j,y in enumerate(B) if j not in used),default=(0,-1))
                if best[0]>.3: hit+=1; used.add(best[1])
            if len(A)+len(B): T.append((w,len(A),len(B),hit))
        f=2*sum(t[3] for t in T)/max(1,sum(t[1]+t[2] for t in T)); print('JUDGE',i,'agreement',round(100*f),'% | (part, in photo, in model, same place)',T)
