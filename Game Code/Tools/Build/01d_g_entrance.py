"""Part of 01c_real_club.py. After the owner's answers: clubhouse door on G floor -> stairs down (foosball, pool table, gym) -> past the stairs -> pool door
(the only way to the pool). Washrooms beside the pool door on G floor and on B1."""
def wc(b,M,sign,W,L,X1,n,DR,basins,Z0,ZW,urinals=(),out='Club Cream',sg=True):
    """washroom. local: x 0 = open side, W = back of the cabins; y 0 = wall with the basins, L = door wall"""
    T='Wash Tile Cream'; D_=(DR[0],DR[1],Z0-1,Z0+2.1); b.box(M,0,W,0,L,Z0-.012,Z0,T); b.wall(M,'y',0,.03,0,L,Z0,ZW,T); b.wall(M,'x',0,.03,0,W,Z0,ZW,T); b.wall(M,'y',W-.02,W,0,L,Z0,ZW,T); b.wall(M,'x',L-.03,L,0,W,Z0,ZW,T,[D_]); b.wall(M,'x',L,L+.10,0,W,Z0,ZW,out,[D_]); b.face(M,[(0,0,ZW),(0,L,ZW),(W,L,ZW),(W,0,ZW)],'Club Hall White')
    b.wall(M,'x',L-.05,L+.12,DR[0]-.08,DR[1]+.08,Z0,Z0+2.18,'Door Walnut',[D_]); w_=DR[1]-DR[0]-.13; D=M@Matrix.Translation((DR[0]+.02,L-.02,Z0))@Matrix.Rotation(math.radians(-92),4,'Z'); b.box(D,0,w_,-.02,.02,.01,2.08,'Door Walnut')
    for s in(-1,1): b.box(D,w_-.22,w_-.175,*sorted((s*.02,s*.05)),1.0,1.03,'Steel'); b.tube(D,(w_-.20,s*.05,1.015),(w_-.32,s*.05,1.015),.010,'Steel',8)
    w=.92; e=W-.02
    for k in range(n+1): y=.75+k*w; b.box(M,X1-.02,e,y-.012,y+.012,Z0+.12,Z0+2.0,'Cubicle Grey'); k in(0,n) and b.box(M,X1-.03,X1+.02,y-.045,y+.045,Z0,Z0+2.02,'Track Black')
    for k in range(n):
        y=.75+k*w; a=14 if k==1 else 38 if k==3 else 0; Q=M@Matrix.Translation((X1,y+.02,Z0))@Matrix.Rotation(math.radians(90-a),4,'Z'); c=y+w/2; b.box(Q,0,w-.16,-.013,.013,.14,1.96,'Cubicle Grey'); b.box(M,X1-.013,X1+.013,y+w-.13,y+w,Z0+.14,Z0+1.96,'Cubicle Grey'); [b.tube(Q,(w-.22,s*.013,1.0),(w-.22,s*.04,1.0),.024,'Track Black',14) for s in(-1,1)]
        b.tube(M,(W-.35,c,Z0),(W-.35,c,Z0+.38),.15,'Goal White',20); b.cone(M,W-.42,c,Z0+.36,Z0+.41,.18,.20,'Goal White',20); b.disc(M,W-.42,c,Z0+.41,.20,.20,'Goal White',True,20); b.box(M,W-.20,W-.03,c-.19,c+.19,Z0+.40,Z0+.78,'Goal White')
    b.box(M,X1-.03,X1+.02,.70,.80+n*w,Z0+1.98,Z0+2.04,'Track Black'); cx=X1-.03; b.box(M,.03,cx,.03,.58,Z0+.80,Z0+.86,'Counter Cream'); b.box(M,.10,cx-.05,.035,.045,Z0+1.08,Z0+1.86,'Mirror')
    for q in range(basins):
        x=.03+(cx-.03)*(q+.5)/basins; b.disc(M,x,.32,Z0+.868,.19,.17,'Cream Plastic',True,24); b.cone(M,x,.32,Z0+.86,Z0+.885,.235,.225,'Goal White',28); b.cone(M,x,.32,Z0+.70,Z0+.80,.10,.20,'Goal White',28)
        for k in range(28): p,r=k*math.pi/14,(k+1)*math.pi/14; b.face(M,[(x+.225*math.cos(p),.32+.225*math.sin(p),Z0+.885),(x+.225*math.cos(r),.32+.225*math.sin(r),Z0+.885),(x+.19*math.cos(r),.32+.17*math.sin(r),Z0+.885),(x+.19*math.cos(p),.32+.17*math.sin(p),Z0+.885)],'Goal White')
        b.tube(M,(x,.12,Z0+.86),(x,.12,Z0+1.0),.020,'Steel'); b.tube(M,(x,.12,Z0+.985),(x,.25,Z0+.97),.013,'Steel',8); b.tube(M,(x,.12,Z0+1.0),(x,.17,Z0+1.05),.010,'Steel',8); b.tube(M,(x,.32,Z0+.70),(x,.32,Z0+.50),.022,'Steel',10); spot(b,M,x,.36,ZW,6,340,30)
    for y in urinals: b.box(M,W-.32,W-.03,y-.17,y+.17,Z0+.55,Z0+.66,'Goal White'); b.box(M,W-.10,W-.03,y-.17,y+.17,Z0+.66,Z0+1.20,'Goal White'); b.box(M,W-.40,W-.02,y+.37,y+.39,Z0+.55,Z0+1.35,'Cubicle Grey'); b.tube(M,(W-.06,y,Z0+1.2),(W-.06,y,Z0+1.42),.013,'Steel',8)
    m=max(1,round((L-1)/2.4))
    for k in range(m): y=.9+(L-1.)*(k+.5)/m; x=X1*.55; b.box(M,x-.3,x+.3,y-.3,y+.3,ZW-.012,ZW-.002,'Panel Light'); light(M,x,y,ZW-.07,'Club Real',7.5,560,76,(0,0,-1),(255,240,222))
    if sg: b.hexsign(M,(DR[1]+.30,L+.10,Z0+1.65),(-1,0,0),(0,1,0),sign,.13)
TURN=lambda M,x,y:M@Matrix.Translation((x,y,0))@Matrix.Rotation(math.pi,4,'Z')
# ---- B1: behind the orange wall, small lobby and two doors side by side
b=RC(); Z0=F1+.024; ZW=RF-.62; YE=22.44; b.box(BAK,YX+.02,YE,.25,1.86,F1+.001,Z0-.003,'Club Tile Grey')
wc(b,TURN(BAK,20.36,8.52),'Sign_Ladies',3.04,6.66,1.80,5,(.35,1.52),3,Z0,ZW); wc(b,TURN(BAK,22.42,8.52),'Sign_Gents',2.04,6.66,1.0,2,(.12,1.25),2,Z0,ZW,(3.15,3.95,4.75))
b.wall(BAK,'x',.25,.27,YX+.02,YE,Z0,ZW,'Club Cream',[WD]); b.wall(BAK,'y',YX+.02,YX+.04,.25,1.76,Z0,ZW,'Club Cream'); b.wall(BAK,'y',YE-.02,YE,.25,1.76,Z0,ZW,'Club Cream'); b.face(BAK,[(YX+.02,.25,ZW),(YX+.02,1.78,ZW),(YE,1.78,ZW),(YE,.25,ZW)],'Club Hall White'); [spot(b,BAK,x,1.0,ZW,9,440,62) for x in(18.6,21.2)]
fill(BAK,18.6+.8,4.2,F1+1.6,4,430); fill(BAK,21.6,4.2,F1+1.6,3.4,400); fill(BAK,19.8,1.0,F1+1.6,2.4,300); b.done('Washrooms B1',R1)
# ---- G floor: entrance house on the wooden deck, round the top of the stairs
b=RC(); XW_,XO,YN,H,ZF=19.66,28.3,3.86,2.95,.05; W_,I_='Clubhouse White','Club Hall White'
for q in((19.92,XZ,.1,YN-.1),(XZ,25.86,.1,1.87),(XZ,25.86,3.43,YN-.1),(25.86,XO,.1,YN-.1)): b.box(FRO,*q,.012,ZF,'Club Tile Grey')
WS=[(20.5,23.0,.95,2.35),(23.7,26.2,.95,2.35)]; WN=[(20.3,21.7,.95,2.35),(26.4,27.7,.95,2.35)]; WE=[(.32,1.88,0,2.35),(2.3,3.5,.95,2.35)]; WP=[(2.21,3.69,0,RF+2.25)]
b.wall(FRO,'x',0,.12,XW_,XO,.0,H,W_,WS); b.wall(FRO,'x',.12,.135,19.9,XO-.12,ZF,H,I_,WS); b.wall(FRO,'x',YN-.12,YN,XW_,XO,.0,H,W_,WN); b.wall(FRO,'x',YN-.135,YN-.12,19.9,XO-.12,ZF,H,I_,WN)
b.wall(FRO,'y',XO-.12,XO,.12,YN-.12,.0,H,W_,WE); b.wall(FRO,'y',XO-.135,XO-.12,.12,YN-.12,ZF,H,I_,WE); b.wall(FRO,'y',XW_,19.9,.12,YN-.12,.0,H,W_,WP); b.wall(FRO,'y',19.955,19.97,.12,YN-.12,ZF,H,I_,WP)
b.wall(FRO,'y',19.9,19.955,.12,YN-.12,ZF,H,I_,WP)
for L,y in((WS,.06),(WN,YN-.06)):
    for a0,a1,z0,z1 in L: b.box(FRO,a0,a1,y-.006,y+.006,z0,z1,'Club Glass'); n=max(2,round((a1-a0)/.85)); [b.box(FRO,x-.025,x+.025,y-.05,y+.05,z0,z1,'Frame White') for x in[a0+.025+(a1-a0-.05)*k/n for k in range(n+1)]]; [b.box(FRO,a0,a1,y-.05,y+.05,z,z+.05,'Frame White') for z in(z0,z1-.05)]
b.box(FRO,XO-.066,XO-.054,2.3,3.5,.95,2.35,'Club Glass'); [b.box(FRO,XO-.11,XO-.01,y-.025,y+.025,.95,2.35,'Frame White') for y in(2.325,2.9,3.475)]; [b.box(FRO,XO-.11,XO-.01,2.3,3.5,z,z+.05,'Frame White') for z in(.95,2.30)]
b.lining(FRO,XO-.12,XO,.32,1.88,.04,2.35,'Frame White',axis='y'); gdoor(b,FRO,XO,.35,.72,5,.04,2.28); gdoor(b,FRO,XO,1.85,.72,-5,.04,2.28); b.box(FRO,XO-.10,XO+.02,.32,1.88,.03,.052,'Coping Stone')
b.lining(FRO,XW_,19.9,2.21,3.69,RF+.004,RF+2.25,'Frame White',axis='y'); gdoor(b,FRO,XW_,2.25,.68,176,RF+.02,2.15); gdoor(b,FRO,XW_,3.65,.68,184,RF+.02,2.15)
b.box(FRO,19.50,XO+1.3,-.15,YN+.12,H,H+.20,W_); b.box(FRO,XW_+.2,XO-.12,.12,YN-.12,H-.02,H-.001,I_); [b.box(FRO,XO+1.14,XO+1.24,y,y+.10,.03,H,'Pergola Steel') for y in(-.08,YN-.05)]
b.pic(FRO,(XO+1.306,1.95,H+.10),(0,1,0),(0,0,1),.76,.19,'Sign_Clubhouse'); b.pic(FRO,(XO+.004,1.10,H-.30),(0,1,0),(0,0,1),1.84,.46,'Sign_Clubhouse')
b.hexsign(FRO,(19.97,1.45,ZF+1.85),(0,1,0),(1,0,0),'Sign_Pool',.21); ext(b,FRO,19.97,.55,ZF+.95,(1,0,0)); b.box(FRO,XO-1.5,XO-.3,.5,1.7,ZF,ZF+.012,'Pad Black'); b.pic(FRO,(27.0,.136,ZF+1.5),(-1,0,0),(0,0,1),.13,.26,'Sign_FireAlarm')
skirt(b,FRO,'x',.135,.15,19.97,XO-.135,ZF); skirt(b,FRO,'x',YN-.15,YN-.135,19.97,XO-.135,ZF)
for x,y in((27.2,1.1),(25.0,1.0),(22.9,1.0),(20.9,1.0),(20.9,2.9),(27.2,3.0)): spot(b,FRO,x,y,H-.02,10,480,62)
spot(b,FRO,24.0,2.65,H-.02,14,640,58); spot(b,FRO,XO+.7,1.1,H,11,520,62); fill(FRO,26.6,1.6,1.7,4.5,560); fill(FRO,21.4,1.6,1.7,4.5,560); b.done('Clubhouse Entrance G',COL)
# ---- G floor: washrooms just after the pool door, on the garden roof
b=RC(); Z0=RF+.045; ZW=RF+2.42; YS,YB=4.50,7.90
wc(b,TURN(FRO,19.18,YB),'Sign_Ladies',2.40,YB-YS,1.32,2,(.12,1.27),2,Z0,ZW,out=W_); wc(b,TURN(FRO,16.72,YB),'Sign_Gents',2.40,YB-YS,1.32,2,(.12,1.27),2,Z0,ZW,out=W_)
b.box(FRO,14.22,14.32,YS-.10,YB+.10,RF-.02,H,W_); b.box(FRO,19.18,19.28,YS-.10,YB+.10,RF-.02,H,W_); b.box(FRO,14.32,19.18,YB,YB+.10,RF-.02,H,W_); b.box(FRO,16.72,16.78,YS-.10,YB,RF,H,W_); b.box(FRO,14.10,19.40,YS-.95,YB+.2,H,H+.16,W_)
b.box(FRO,14.3,19.59,1.75,YS-.09,RF-.01,RF+.028,'Slate Strip'); [spot(b,FRO,x,YS-.5,H,9,440,62) for x in(15.4,18.1)]; b.done('Pool Washrooms G',COL)
# ---- changing rooms under the pool: lamps only
b=RC(); [spot(b,PLN,-81.5,y,-1.97,13,640,66) for y in(36,40,44,48)]; b.done('Changing Room Lamps',R1)
