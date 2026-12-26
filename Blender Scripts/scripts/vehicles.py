# Light vehicle models. Front of every vehicle points to +X. Shares variables with build_city.py
print('>> vehicles',flush=True)
def mat_vehicles():
    h=newmat('Car Paint'); r=h.n('ShaderNodeObjectInfo').outputs['Random']; cr=h.n('ShaderNodeValToRGB',{'Fac':r}); e=cr.color_ramp; e.interpolation='CONSTANT'
    cols=[(.0,(232,232,230)),(.40,(168,172,176)),(.56,(84,88,94)),(.68,(140,22,26)),(.76,(28,30,34)),(.84,(30,62,118)),(.90,(196,186,164)),(.95,(118,60,34))]
    while len(e.elements)<len(cols): e.elements.new(.5)
    for i,(p,c) in enumerate(cols): e.elements[i].position=p; e.elements[i].color=srgb(*c)
    surf(h,bsdf(h,Base_Color=cr.outputs[0],Roughness=.32,Metallic=.15,Coat_Weight=1.,Coat_Roughness=.04))
    plain('Tyre',srgb(20,20,21),.85); plain('Alloy',srgb(170,172,175),.3,.9); plain('Black Trim',srgb(18,18,20),.5); plain('Lamp White',srgb(236,238,240),.15); plain('Tail Red',srgb(150,14,16),.25); plain('Auto Yellow',srgb(232,150,30),.45); plain('Auto Black',srgb(22,22,24),.55); plain('Auto Green',srgb(30,120,52),.5); plain('Bus Blue',srgb(108,158,214),.4); plain('Bus Yellow',srgb(228,204,44),.4); plain('Bus Stripe',srgb(40,60,130),.4); plain('Lorry Orange',srgb(206,92,30),.5); plain('Lorry Red',srgb(150,40,34),.55,var=.1); plain('Lorry Wood',srgb(120,86,56),.8,var=.2); plain('Plate Yellow',srgb(236,190,40),.5); plain('Plate White',srgb(232,232,228),.5); plain('Bike Red',srgb(150,24,30),.3); plain('Bike Grey',srgb(110,112,118),.35,.3); plain('Seat Black',srgb(24,24,26),.75)
    h=newmat('Car Glass'); surf(h,bsdf(h,Base_Color=srgb(14,18,22),Roughness=.03,Specular_IOR_Level=.8))
mat_vehicles()
def wheel(b,x,y,r,w=.2,rim='Alloy'):
    n=18; s=1 if y>0 else -1; A=[(math.cos(i*2*math.pi/n),math.sin(i*2*math.pi/n)) for i in range(n)]
    y0,y1=y-w/2,y+w/2; yo=y1 if s>0 else y0
    for i in range(n): a,c=A[i],A[(i+1)%n]; b.poly([(x+a[0]*r,y0,r+a[1]*r),(x+a[0]*r,y1,r+a[1]*r),(x+c[0]*r,y1,r+c[1]*r),(x+c[0]*r,y0,r+c[1]*r)],'Tyre')
    for q,m,off in((1.,'Tyre',0),(.66,rim,.012*s),(.2,'Black Trim',.02*s)): P_=[(x+a*r*q,yo+off,r+c*r*q) for a,c in A]; b.poly(P_ if s<0 else P_[::-1],m)
    P_=[(x+a*r,y0 if s>0 else y1,r+c*r) for a,c in A]; b.poly(P_[::-1] if s<0 else P_,'Black Trim')
def loft(b,st,mat,glass,gx):
    """st rows: x, z bottom, z belt, z roof, half width bottom, belt, roof ; glass between belt and roof for gx[0]<x<gx[1]"""
    rows=[]
    for x,zb,zl,zr,wb,wl,wr in st:
        zm=zb+(zl-zb)*.55; rows.append([(x,wb*.86,zb),(x,wb,zb+.10),(x,wl*1.015,zm),(x,wl,zl),(x,wr,zr-.05 if zr>zl+.1 else zr),(x,wr*.72,zr+.015),(x,0,zr+.03)])
    for A,B in zip(rows,rows[1:]):
        xm=(A[0][0]+B[0][0])/2
        for i in range(6):
            tall=min(A[4][2]-A[3][2],B[4][2]-B[3][2])>.02 or max(A[4][2]-A[3][2],B[4][2]-B[3][2])>.25; m=mat
            if i==3 and gx[0]<xm<gx[1] and tall: m=glass
            if i in(4,5) and (gx[0]-.05<xm<gx[2] or gx[3]<xm<gx[1]+.05) : m=glass
            q=[A[i],B[i],B[i+1],A[i+1]]; b.poly(q[::-1],m); b.poly([(x,-y,z) for x,y,z in q],m)
        b.poly([A[0],(A[0][0],-A[0][1],A[0][2]),(B[0][0],-B[0][1],B[0][2]),B[0]],'Black Trim')
    for R_,rev in((rows[0],False),(rows[-1],True)):
        L_=R_+[(x,-y,z) for x,y,z in R_[-2::-1]]; b.poly(L_ if rev else L_[::-1],mat)
def car(name,L_=3.85,W_=1.68,H=1.5,suv=0,mpv=0):
    b=MB(); h=L_/2; w=W_/2; g=.19+.05*suv; bl=.92+.12*suv; hd=.80+.16*suv; r=H
    if mpv: st=[(-h,g+.12,bl,bl+.02,w*.86,w*.9,w*.8),(-h+.10,g,bl,bl+.12,w*.95,w*.97,w*.84),(-h+.32,g,bl,r-.06,w,w,w*.84),(-h+.8,g,bl,r,w,w,w*.86),(-.2,g,bl,r+.01,w,w,w*.87),(.45,g,bl,r-.03,w,w,w*.86),(.75,g,bl,r-.12,w,w,w*.85),(1.35,g,bl,bl+.02,w,w,w*.86),(h-.35,g,hd,hd+.02,w*.97,w*.95,w*.8),(h-.08,g+.03,hd-.12,hd-.08,w*.88,w*.88,w*.7),(h,g+.1,hd-.28,hd-.24,w*.76,w*.76,w*.6)]; gx=(-h+.2,1.33,-h+.35,.72)
    else: st=[(-h,g+.14,bl-.05,bl-.02,w*.84,w*.86,w*.74),(-h+.10,g,bl,bl+.04,w*.94,w*.95,w*.80),(-h+.52,g,bl,r-.08,w,w,w*.80),(-h+.95,g,bl,r,w,w,w*.82),(-.25,g,bl,r+.01,w,w,w*.83),(.28,g,bl,r-.05,w,w,w*.82),(.55,g,bl,r-.16,w,w,w*.81),(1.08,g,bl-.01,bl+.02,w,w,w*.84),(h-.40,g,hd,hd+.03,w*.97,w*.95,w*.8),(h-.10,g+.03,hd-.13,hd-.09,w*.88,w*.88,w*.7),(h,g+.1,hd-.3,hd-.26,w*.76,w*.76,w*.6)]; gx=(-h+.12,1.06,-h+.55,.54)
    loft(b,st,'Car Paint','Car Glass',gx); wr=.30+.05*suv
    for x in(-h+.72,h-.76):
        for s in(1,-1):
            wheel(b,x,s*(w-.10),wr); n=12; P_=[(x+math.cos(a*math.pi/n)*(wr+.055),s*(w+.004),max(g,wr+math.sin(a*math.pi/n)*(wr+.055))) for a in range(n+1)]; b.poly(P_ if s<0 else P_[::-1],'Black Trim')
    for s in(1,-1):
        b.box(h-.24,h-.05,s*(w*.80)-.17,s*(w*.80)+.12,hd-.20,hd-.07,'Lamp White'); b.box(-h-.005,-h+.13,s*(w*.80)-.12,s*(w*.80)+.10,bl-.24,bl-.04,'Tail Red'); b.box(.62,.80,s*(w+.0),s*(w+.17),bl-.02,bl+.12,'Black Trim'); b.box(-.32,-.27,s*w*.86,s*(w+.004),bl,r-.12,'Black Trim')
        b.box(-h+.45,h-.45,s*(w-.03),s*(w+.012),g+.02,g+.11,'Black Trim')
    b.box(h-.03,h+.015,-.36,.36,g+.14,g+.32,'Black Trim'); b.box(h,h+.022,-.25,.25,g+.18,g+.28,'Plate White'); b.box(-h-.015,-h,-.25,.25,.62,.73,'Plate White')
    return b.mesh(name)
def auto(name,c1):
    b=MB(); B_='Auto Black'
    b.box(-1.28,.62,-.62,.62,.26,.40,B_); b.box(-1.30,-.52,-.66,.66,.40,.98,B_); b.box(-1.31,-.50,-.665,.665,.70,.86,c1); b.box(-1.30,.62,-.64,.64,.40,.47,c1)       # floor, engine box, yellow band
    b.box(-1.16,-.60,-.56,.56,.98,1.10,'Seat Black'); b.box(-1.22,-1.08,-.58,.58,1.02,1.60,'Seat Black'); b.box(.10,.42,-.22,.22,.72,.82,'Seat Black'); b.box(.18,.34,-.12,.12,.40,.72,B_)
    F_=[(.55,.60,.40),(.95,.50,.30),(1.30,.30,.34),(1.42,.17,.52)]; T_=[(.55,.60,1.04),(.88,.50,1.04),(1.18,.32,.98),(1.34,.18,.88)]                                       # rounded front cowl
    for (a,c),(d,e) in zip(zip(F_,T_),zip(F_[1:],T_[1:])):
        for s in(1,-1): q=[(a[0],s*a[1],a[2]),(d[0],s*d[1],d[2]),(e[0],s*e[1],e[2]),(c[0],s*c[1],c[2])]; b.poly(q if s<0 else q[::-1],c1)
        b.poly([(c[0],-c[1],c[2]),(e[0],-e[1],e[2]),(e[0],e[1],e[2]),(c[0],c[1],c[2])],B_)
    b.poly([(1.42,-.17,.52),(1.42,.17,.52),(1.34,.18,.88),(1.34,-.18,.88)],c1)
    b.poly([(.90,-.50,1.04),(.90,.50,1.04),(.62,.54,1.66),(.62,-.54,1.66)],'Car Glass'); [beam(b,(.90,s*.52,1.03),(.60,s*.57,1.68),.05,.05,B_) for s in(1,-1)]
    for s in(1,-1): b.box(-1.28,-1.22,s*.60-.03,s*.60+.03,.9,1.66,B_); b.box(-.50,-.46,s*.62-.02,s*.62+.02,.47,1.68,B_); b.box(-1.24,-.90,s*.655-.01,s*.655+.01,.98,1.66,B_); b.box(-.46,.55,s*.63-.012,s*.63+.012,.47,.60,B_)
    P_=[(.98,1.64),(.60,1.76),(-.2,1.82),(-.95,1.80),(-1.33,1.62)]                       # hood
    for (x0,zq),(x1,z1) in zip(P_,P_[1:]):
        b.poly([(x0,-.60,zq),(x0,.60,zq),(x1,.60,z1),(x1,-.60,z1)][::1],B_)
        for s in(1,-1): q=[(x0,s*.60,zq),(x1,s*.60,z1),(x1,s*.70,z1-.20),(x0,s*.68,zq-.15)]; b.poly(q if s<0 else q[::-1],B_)
    b.poly([(-1.33,-.62,.98),(-1.33,-.60,1.62),(-1.33,.60,1.62),(-1.33,.62,.98)][::-1],B_); b.poly([(-1.335,-.32,1.22),(-1.335,-.32,1.48),(-1.335,.32,1.48),(-1.335,.32,1.22)][::-1],'Car Glass'); b.box(-1.34,-1.30,-.2,.2,.52,.64,'Plate Yellow')
    for s in(1,-1): b.box(-1.33,-1.29,s*.54-.06,s*.54+.06,.74,.92,'Tail Red'); wheel(b,-.88,s*.55,.25,.13); b.box(.90,1.0,s*.62-.02,s*.62+.10,1.18,1.32,B_)
    b.cyl(1.36,0,.66,.80,.09,'Lamp White',12); b.box(1.33,1.45,-.08,.08,.64,.80,'Lamp White'); wheel(b,1.06,.001,.25,.13); beam(b,(1.06,0,.25),(.92,0,.98),.07,.07,B_); return b.mesh(name)
def bus(name,c1,c2,L_=10.4):
    b=MB(); h=L_/2; w=1.27; b.box(-h,h,-w,w,.42,3.05,c1); b.box(-h+.15,h-.1,-w+.12,w-.12,3.05,3.18,c1); b.box(-h-.004,h+.004,-w-.004,w+.004,.95,1.22,c2)
    for s in(1,-1):
        n=8; x=-h+.55; dw=(L_-1.9)/n
        for i in range(n): b.box(x+i*dw,x+(i+1)*dw-.09,s*w-.02 if s>0 else -w-.012,s*w+.012 if s>0 else -w+.02,1.62,2.62,'Car Glass')
        for X in(-h+2.3,h-2.2): wheel(b,X,s*(w-.12),.50,.28); n2=12; P_=[(X+math.cos(a*math.pi/n2)*.62,s*(w+.006),.42+max(0,math.sin(a*math.pi/n2)*.66)) for a in range(n2+1)]; b.poly(P_ if s<0 else P_[::-1],'Black Trim')
        b.box(h-.02,h+.02,s*.95-.16,s*.95+.16,.7,.9,'Lamp White'); b.box(-h-.02,-h+.02,s*1.08-.08,s*1.08+.08,.75,1.35,'Tail Red')
    b.box(h-.01,h+.015,-1.12,1.12,1.35,2.65,'Car Glass'); b.box(h-.01,h+.02,-.9,.9,2.72,2.98,'Black Trim'); b.box(-h-.015,-h+.01,-1.0,1.0,1.7,2.6,'Car Glass'); b.box(h,h+.025,-.3,.3,.5,.62,'Plate Yellow'); b.box(-3.3,2.6,-.55,.55,3.18,3.4,'Pot White'); return b.mesh(name)
def lorry(name):
    b=MB(); b.box(1.9,3.55,-1.15,1.15,.75,2.55,'Lorry Orange'); b.box(3.54,3.57,-.98,.98,1.55,2.3,'Car Glass'); b.box(1.9,3.6,-1.2,1.2,2.55,2.95,'Lorry Red'); b.box(-3.6,1.75,-1.2,1.2,.95,1.1,'Dark Metal')
    for s in(1,-1):
        for i in range(5): b.box(-3.6,1.75,s*1.18-.03,s*1.18+.03,1.15+i*.36,1.42+i*.36,'Lorry Wood' if i%2 else 'Lorry Red')
        for x in(-3.55,-1.8,0,1.7): b.box(x-.05,x+.05,s*1.21-.04,s*1.21+.04,1.0,3.0,'Lorry Red')
        for x in(-2.4,-1.3,2.7): wheel(b,x,s*(1.02),.48,.3,'Lorry Red')
        b.box(3.55,3.6,s*.85-.13,s*.85+.13,.95,1.15,'Lamp White'); b.box(2.3,3.2,s*1.15-.01,s*1.15+.012,1.6,2.25,'Car Glass')
    b.box(-3.62,-3.56,-1.2,1.2,1.1,2.9,'Lorry Wood'); b.box(3.56,3.62,-1.0,1.0,.62,.85,'Bus Yellow'); return b.mesh(name)
def scooter(name,c):
    b=MB(); wheel(b,-.62,0.001,.22,.10); wheel(b,.62,0.001,.22,.10); b.box(-.80,-.12,-.17,.17,.36,.66,c); b.box(-.78,.02,-.15,.15,.66,.76,'Seat Black'); b.box(-.15,.42,-.16,.16,.24,.32,c); b.poly([(.40,-.18,.28),(.40,.18,.28),(.52,.16,.86),(.52,-.16,.86)],c); b.poly([(.40,.18,.28),(.40,-.18,.28),(.50,-.16,.86),(.50,.16,.86)],c); beam(b,(.62,0,.24),(.46,0,1.0),.06,.06,'Black Trim'); b.box(.42,.48,-.32,.32,.98,1.02,'Black Trim'); b.box(.50,.58,-.07,.07,.84,.97,'Lamp White'); b.box(-.84,-.79,-.08,.08,.5,.6,'Tail Red')
    for s in(1,-1): b.cyl(.40,s*.26,1.02,1.20,.05,'Black Trim',8)
    beam(b,(-.1,.16,.28),(-.05,.32,.02),.03,.03,'Black Trim'); return b.mesh(name)
def tempo(name):
    b=MB(); b.box(.55,1.7,-.72,.72,.35,1.75,'Plate White'); b.poly([(1.72,-.62,1.02),(1.72,.62,1.02),(1.70,.60,1.62),(1.70,-.60,1.62)],'Car Glass'); b.box(-1.85,.45,-.74,.74,.55,.62,'Dark Metal')
    for s in(1,-1): b.box(-1.85,.45,s*.72-.02,s*.72+.02,.62,1.0,'Bus Stripe'); wheel(b,-1.1,s*.62,.27,.16); wheel(b,1.1,s*.62,.27,.16); b.box(.75,1.45,s*.72-.01,s*.72+.012,1.05,1.6,'Car Glass'); b.box(1.69,1.73,s*.5-.1,s*.5+.1,.62,.78,'Lamp White')
    b.box(-1.88,-1.84,-.74,.74,.62,1.0,'Bus Stripe'); b.box(-1.7,.3,-.6,.6,.62,1.25,'Terracotta'); return b.mesh(name)
for me_ in(): pass
def smooth_(me,ang=35):
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    try: me.set_sharp_from_angle(angle=math.radians(ang))
    except Exception: pass
    return me
VM=dict(hatch=smooth_(car('Hatchback Car')),suv=smooth_(car('SUV Car',4.25,1.78,1.66,1)),mpv=smooth_(car('Family Car (MPV)',4.55,1.80,1.76,.7,1)),sedan=smooth_(car('Compact Car',4.0,1.72,1.48)),auto=auto('Auto Rickshaw','Auto Yellow'),autog=auto('CNG Auto Rickshaw','Auto Green'),bus=bus('KSRTC City Bus','Bus Blue','Plate White'),busy=bus('Yellow City Bus','Bus Yellow','Bus Stripe'),lorry=lorry('Goods Lorry'),scoot=scooter('Scooter Red','Bike Red'),scoot2=scooter('Scooter Grey','Bike Grey'),tempo=tempo('Small Goods Truck'))
VN=list(VM); LV=library('Vehicles',[VM[k] for k in VN]); VI={k:i for i,k in enumerate(VN)}
