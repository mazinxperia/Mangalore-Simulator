# New camera places for the realistic pictures
say('cameras')
CCAM=next(c for c in bpy.data.collections if c.name.startswith('CAMERAS'))
def rcam(name,pos,tgt,lens,fstop=None):
    for o in find('^'+re.escape(name)+'$'): d=o.data; bpy.data.objects.remove(o); bpy.data.cameras.remove(d)
    c=bpy.data.cameras.new(name); c.lens=lens; c.clip_start=.05; c.clip_end=120000; o=bpy.data.objects.new(name,c); a,b=Vector(pos),Vector(tgt); o.location=a; o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler(); CCAM.objects.link(o)
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(b-a).length
    return o
def onroad(x,y,h,vx,vy,look,up,lens,name,side=0.):
    X,Y=x-vy*side,y+vx*side; return rcam(name,(X,Y,float(Tz(X,Y))+h),(X+vx*look,Y+vy*look,float(Tz(X+vx*look,Y+vy*look))+up),lens)
rcam('Camera 52 - Towers and the Western Ghats Mountains',(-820.,-300.,205.),(80.,-70.,62.),46)
onroad(139.3,228.4,1.75,.65,.76,30.,2.7,26,'Camera 53 - Lane near Home',1.0)
onroad(196.,-779.3,1.75,1.,.04,24.,2.4,26,'Camera 54 - Street with Shops',1.6)
def ent(k,j,h,up,lens,name,off=0.): a,b=ENTW[k],ENTW[j]; d=(b-a)/np.hypot(*(b-a)); X,Y=a[0]-d[1]*off,a[1]+d[0]*off; rcam(name,(X,Y,float(Tz(X,Y))+h),(18.,-20.,up),lens)
ent(int(os.environ.get('ENTK',42)),int(os.environ.get('ENTK',42))+6,1.85,19.,27,'Camera 55 - Entrance Road and Towers',-.8)
rcam('Camera 56 - Football Court at Eye Level',(*P2W(104.4,-58.6),1.65),(*P2W(116.5,-37.),2.3),24)
rcam('Camera 57 - Podium Garden Path',(*P2W(41.,-7.5),1.7),(*P2W(20.,-24.),2.0),24)
for o in bpy.data.objects:
    if o.type=='CAMERA': o.data.clip_end=max(o.data.clip_end,120000)
