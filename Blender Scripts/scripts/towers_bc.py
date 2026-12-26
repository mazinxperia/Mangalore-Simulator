# Towers B and C: same building as Tower A (shared shapes), but their own curtains, laundry, plants and lamps. Runs right after build_tower_a.py
print('>> towers B and C: structure',flush=True)
TB={'B':dict(plan=(70.07,-26.72),turn=0.,seed=21,home=.93),'C':dict(plan=(154.68,-63.78),turn=-19.,seed=35,home=.62)}   # C is newer: fewer lived-in balconies
_t=open(os.path.join(HERE,'tower_parts.py'),encoding='utf-8').read(); cut_=lambda a,b=None: _t[_t.index(a):(_t.index(b) if b else len(_t))]
_add,_show,_rnd=add,SHOWF,random.getstate(); GOT=[]
def add(me,c,M=None,name=None): GOT.append((me,'Sky Garden Plants' if c is cN and PLACE=='Sky Garden Plants' and not me.name.startswith('Pot') else PLACE if c is cN and not me.name.startswith('Pot') else 'Balcony Pots' if c is cN else 'Curtains' if me.name.startswith('Curtain') else 'Room Furniture' if c is cI else 'Balcony Lights' if me.name=='Balcony lamp' else 'Room Lights' if c is cL else 'AC Units' if me.name=='AC Unit' else 'Chairs and Tables' if me.name.startswith(('Chair','Balcony Table')) else 'Laundry',M))
SHOWF=0
exec(cut_("b=MB(); b.frame((0,0),(1,0),(0,1)); b.prism(octa(-.6,False),-.6,-.02,'Granite')","# ============================================================ STAIR GLASS + ROOF").replace("shop=(f=='SW' and m==1)","shop=False"))
GF_=GOT.pop()[0]; GF_.name='Ground Floor (no shop)'                                       # only one tower has the shop
_m=lambda n: bpy.data.objects[n].data
SG_,RF_,LED_=_m('Staircase Glass (both sides)'),_m('Roof, Railing Wall and Plant Rooms'),next(o.data for o in root.all_objects if 'LED' in o.data.name) if False else next(o.data for o in root.all_objects if o.type=='MESH' and 'LED' in o.data.name)
for q,d in TB.items():
    r_=math.radians(-40); x,y=d['plan']; nm=f'Tower {q}'
    c0=d['coll']=newcol(f'TOWER {q}',city,'COLOR_01'); e=d['empty']=bpy.data.objects.new(f'TOWER {q} - MOVE ME (moves whole tower)',None); e.empty_display_size=6; e.empty_display_type='ARROWS'
    e.location=(x*math.cos(r_)-y*math.sin(r_),x*math.sin(r_)+y*math.cos(r_),0); e.rotation_euler=(0,0,r_+math.radians(d['turn'])); c0.objects.link(e)
    k_=[newcol(f'{q}{i} {n}',c0,t) for i,n,t in((1,'Floors and Balconies','COLOR_05'),(2,'Red Corners and Honeycomb','COLOR_01'),(3,'Roof','COLOR_05'),(4,'Inside the Rooms','COLOR_03'),(5,'Lights','COLOR_02'),(6,'Balcony Items','COLOR_07'),(7,'Plants','COLOR_04'))]; d['sub']=k_
    def link(me,c,name,z=0.): o=bpy.data.objects.new(name,me); o.parent=e; o.location=(0,0,z); c.objects.link(o)
    link(GF_,k_[0],f'{nm} - Floor 00 (Ground Floor, Lobby)'); link(SG_,k_[0],f'{nm} - Staircase Glass (both sides)'); link(RF_,k_[2],f'{nm} - Roof, Railing Wall and Plant Rooms'); link(LED_,k_[4],f'{nm} - Outside Edge Lights')
    for k in range(1,NF): link(fl,k_[0],f'{nm} - Floor {k:02d}',k*FH)
    for o in list(cG.objects): link(o.data,k_[1],f'{nm} - {o.name}',o.matrix_basis.translation.z)
    TNOW_=d; NMT_=nm; random.seed(d['seed']); GOT=[]; exec(cut_("for k in range(1,NF):\n    z=k*FH\n    for f in FACES:").replace('home=R()<.93',f"home=R()<{d['home']}")); TNOW_['life']=GOT
    print(f'   {NMT_}: small things',len(GOT),flush=True)
add,SHOWF=_add,_show; random.setstate(_rnd); CTX=''
