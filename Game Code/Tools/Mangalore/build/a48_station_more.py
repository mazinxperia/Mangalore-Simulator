"""Stations, second round: footbridges at Central and Junction, a front for the Central station building, a low girder bridge at (2469,852),
and filtered copy lists. -> glb/stations2.glb, inst/mast2.bin, inst/pier2.bin, inst/st_*2.bin, stations_lamps2.json. No existing file is changed."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.argv=sys.argv[:2]
_S=open(os.path.join(HERE,'a40_stations.py'),encoding='utf-8').read(); __file__=os.path.join(HERE,'a40_stations.py')
exec(_S.split('# ---------------------------------------------------------------- bridges over roads')[0])          # platform shapes, tracks, helpers
exec('def beam'+_S.split('\ndef beam',1)[1].split('\nBD=np.fromfile')[0])
GL=GLB(); TRIS={}; _pl=np.load(OUT+'plan.npz'); PL={k_:_pl[k_] for k_ in _pl.files}
steel=(.09,.12,.13,1); rust=(.13,.07,.045,1); green=(.035,.13,.09,1); cream=(.62,.55,.38,1); dark=(.03,.033,.04,1); white=(.7,.7,.66,1); galv=(.5,0,0,1); red=(.28,.05,.03,1)
from kit import wall,frame; from street_shapes import rotz
def P_(m,c,B,mat='P_Paint',**k): m.boxes(mat,B,col=c,**k)
# ---------------------------------------------------------------- footbridges
W=1.2; FOOT=[]          # half clear width; footprints (centre, along, across, half along, half across, z low, z high)
def flight(m,top,dirn,z_top,z_bot):
    """stair going down from the point 'top' (deck edge) in direction dirn; returns its length"""
    n=int(math.ceil((z_top-z_bot)/.165)); r=(z_top-z_bot)/n; per=int(math.ceil(n/math.ceil(n/18.)))
    d=np.r_[dirn,0]; s=0.; z=z_top; segs=[]; done=0
    while done<n:
        k=min(per,n-done); s0=s; z0=z
        for i in range(k):
            z-=r
            if done+i<n-1 and i<k-1:
                beam(m,'P_Concrete',np.r_[top,0]+d*s,np.r_[top,0]+d*(s+.30),-W,W,z-.05,z,(.55,0,0,1))
                beam(m,'P_Paint',np.r_[top,0]+d*s,np.r_[top,0]+d*(s+.04),-W,W,z-.004,z+.006,(.6,.42,.03,1))
                beam(m,'P_Paint',np.r_[top,0]+d*s,np.r_[top,0]+d*(s+.015),-W,W,z-.05,z+r,steel)
                s+=.30
        done+=k; segs.append((s0,z0,s,z))
        if done<n:
            beam(m,'P_Concrete',np.r_[top,0]+d*s,np.r_[top,0]+d*(s+1.5),-W,W,z-.10,z,(.5,0,0,1)); beam(m,'P_Paint',np.r_[top,0]+d*s,np.r_[top,0]+d*(s+.015),-W,W,z-.05,z+r,steel)
            segs.append((s,z,s+1.5,z)); s+=1.5
            for x in(-W-.05,W+.05):
                p=top+dirn*(s-.75)+np.array([dirn[1],-dirn[0]])*x; beam(m,'P_Paint',np.r_[p-dirn*.08,0],np.r_[p+dirn*.08,0],-.08,.08,z_bot-.1,z-.1,green)
        else: beam(m,'P_Paint',np.r_[top,0]+d*s,np.r_[top,0]+d*(s+.015),-W,W,z_bot,z+r,steel)
    nx=np.array([dirn[1],-dirn[0]])
    for s0,z0,s1,z1 in segs:
        a=np.r_[top+dirn*s0,z0]; b=np.r_[top+dirn*s1,z1]
        for x in(-1,1):
            x0,x1=sorted([x*W,x*(W+.10)]); beam(m,'P_Paint',a,b,x0,x1,-.34,.08,green)                                    # stringer
            for h,t in((1.10,.05),(.62,.03),(.30,.03)): beam(m,'P_Paint',a,b,x*(W+.05)-.025,x*(W+.05)+.025,h-t,h,white if h>1 else green)
            for u in np.linspace(0,1,int((s1-s0)/1.2)+2):
                p=a+(b-a)*u; p2=p+np.r_[dirn*.04,0]; beam(m,'P_Paint',p-np.r_[dirn*.02,0],p+np.r_[dirn*.02,0],x*(W+.05)-.02,x*(W+.05)+.02,0,1.08,green)
            for u in np.linspace(0,1,int((s1-s0)/3.0)+2):
                p=a+(b-a)*u; beam(m,'P_Paint',p-np.r_[dirn*.035,0],p+np.r_[dirn*.035,0],x*(W+.11)-.035,x*(W+.11)+.035,-.1,2.62,green)
        for x0,x1,dz in((-W-.4,0,2.62),(0,W+.4,2.62)): beam(m,'H_Sheet',a,b,x0,x1,dz,dz+.03,(.5,0,0,1))
    return s
def footbridge(name,st,O,t,stops):
    """O = point on the deck line, t = along the platforms (stairs go this way). stops: (across offset v, level at the stair foot)"""
    n=np.array([t[1],-t[0]]); m=MB(31); at=lambda v,u:O+n*v+t*u
    vs=[v for v,_ in stops]; v0,v1=min(vs)-W-.15,max(vs)+W+.15
    I=np.array(TT.query_ball_point(at((v0+v1)/2,0),(v1-v0)/2+3),int); d=np.c_[TX[I],TY[I]]-O; k=(np.abs(d@t)<3.5)&(d@n>v0-2)&(d@n<v1+2)
    rail=float(TZ[I][k].max()); U=rail+6.25; F=U+.40; a=np.r_[at(v0,0),0]; b=np.r_[at(v1,0),0]
    beam(m,'P_Concrete',a,b,-W,W,F-.08,F,(.55,0,0,1))
    for x in(-W-.10,W+.10):                                                   # side girders
        beam(m,'P_Paint',a,b,x-.07,x+.07,U,U+.10,green); beam(m,'P_Paint',a,b,x-.015,x+.015,U+.10,F+.05,green)
    for v in np.arange(v0+.1,v1,1.5): p=at(v,0); beam(m,'P_Paint',np.r_[p-n*.05,0],np.r_[p+n*.05,0],-W-.1,W+.1,U+.02,F-.08,steel) if False else beam(m,'P_Paint',np.r_[at(v,-W-.1),0],np.r_[at(v,W+.1),0],-.05,.05,U+.02,F-.08,steel)
    # rails, posts, roof; the north side (+u) is open where a stair starts
    for side in(-1,1):
        cuts=sorted((v-W,v+W) for v in vs) if side>0 else []; s=v0
        for c0,c1 in cuts+[(v1,v1)]:
            if c0-s>.1:
                p0=np.r_[at(s,side*(W+.05)),0]; p1=np.r_[at(c0,side*(W+.05)),0]
                for h,th in((1.10,.05),(.62,.03)): beam(m,'P_Paint',p0,p1,-.025,.025,F+h-th,F+h,white if h>1 else green)
                beam(m,'P_Paint',p0,p1,-.008,.008,F+.02,F+.55,green)
                for v in np.linspace(s,c0,int((c0-s)/1.3)+2): beam(m,'P_Paint',np.r_[at(v-.025,side*(W+.05)),0],np.r_[at(v+.025,side*(W+.05)),0],-.025,.025,F,F+1.08,green)
            s=max(s,c1)
        for v in np.linspace(v0,v1,int((v1-v0)/2.6)+2): beam(m,'P_Paint',np.r_[at(v-.04,side*(W+.11)),0],np.r_[at(v+.04,side*(W+.11)),0],-.04,.04,U,F+2.66,green)
        beam(m,'P_Paint',np.r_[at(v0,side*(W+.11)),0],np.r_[at(v1,side*(W+.11)),0],-.05,.05,F+2.52,F+2.66,green)
    for x0,x1 in((-W-.45,0),(0,W+.45)): beam(m,'H_Sheet',a,b,x0,x1,F+2.66,F+2.69,(.5,0,0,1))
    for v in np.arange(v0+2,v1-1,5.): beam(m,'P_Light',np.r_[at(v,0),0],np.r_[at(v+1.2,0),0],-.05,.05,F+2.58,F+2.62,(.75,.8,.72,1))
    for v in(v0,v1):                                                                               # closed ends
        for u in np.linspace(-W,W,9): beam(m,'P_Paint',np.r_[at(v-.02,u),0],np.r_[at(v+.02,u),0],-.02,.02,F,F+1.1,green)
        beam(m,'P_Paint',np.r_[at(v,-W),0],np.r_[at(v,W),0],-.03,.03,F+1.05,F+1.10,white)
    FOOT.append((at((v0+v1)/2,0),n,t,(v1-v0)/2,W+.2,U,F+2.7))
    for v,zb in stops:
        for s in(-1,1):
            p=at(v+s*(W+.02),-W-.02); beam(m,'P_Paint',np.r_[p-t*.11,0],np.r_[p+t*.11,0],-.11,.11,zb-.1,U,green); beam(m,'P_Concrete',np.r_[p-t*.22,0],np.r_[p+t*.22,0],-.22,.22,zb-.1,zb+.25,(.5,0,0,1))
        L=flight(m,at(v,W),t,F,zb); FOOT.append((at(v,W+L/2),t,n,L/2+.2,W+.25,zb-.1,F+2.7))
        print('  stair at',np.round(at(v,W)).tolist(),'to',np.round(at(v,W+L)).tolist(),'rise %.2f length %.1f'%(F-zb,L))
    L_=m.merged(); GL.add(name,L_); TRIS[name]=m.tris()
    print(name,'deck from',np.round(at(v0,0)).tolist(),'to',np.round(at(v1,0)).tolist(),'underside above rail %.2f'%(U-rail))
def line_at(R,axis,val):
    """point of a platform run where x (axis 0) or y (axis 1) equals val"""
    o=np.argsort(R['mid'][:,axis]); c=R['mid'][o,axis]; f=lambda v:float(np.interp(val,c,v[o])); return np.array([f(R['mid'][:,0]),f(R['mid'][:,1])]),f(R['z']),f(R['W'])
# Central: the two long platforms, plus a stair to the forecourt ground west of the tracks
A,B_=[R for R in RUNS if R['st']=='central' and R['L']>400]; A,B_=sorted([A,B_],key=lambda R:-R['mid'][:,0].mean())
yb=28.; pa,za,_=line_at(A,1,yb); pb,zb_,_=line_at(B_,1,yb); pa2=line_at(A,1,yb+14)[0]; pb2=line_at(B_,1,yb+14)[0]
t=(pa2-pa)+(pb2-pb); t/=np.linalg.norm(t); n=np.array([t[1],-t[0]]); O=pa; vb=float((pb-pa)@n)
def clear_ground(v):
    for u in np.arange(W,26,.5):
        for dv in(-W-.45,0,W+.45):
            p=O+n*(v+dv)+t*u
            if TT.query(p)[0]<1.9 or BR[cell(p[0],p[1])]: return False
            if any(math.hypot(p[0]-q['x'][r],p[1]-q['y'][r])<q['hw'][r]+.3 for r in RT.query_ball_point(p,9.)): return False
            if any(plan_in(i,p,.3) for i in NEARH): return False
    return True
def plan_in(i,p,pad):
    d=p-[PL['x'][i],PL['y'][i]]; c,s=math.cos(PL['yaw'][i]),math.sin(PL['yaw'][i]); return abs(d[0]*c+d[1]*s)<PL['a'][i]/2+pad and abs(-d[0]*s+d[1]*c)<PL['b'][i]/2+pad
NEARH=np.flatnonzero((PL['arch']>=0)&(np.hypot(PL['x']+2725,PL['y']-30)<130))
west=[v for v in np.arange(vb-7.,vb-45,-.5) if clear_ground(v)]
stops=[(0.,za),(vb,zb_)]
if west:
    v=west[0]; p=O+n*v+t*14; stops.append((float(v),float(zg(p[0],p[1]))+.02))
else: print('no free ground for a west stair at Central')
footbridge('SM_Station_Footbridge_central','central',O,t,stops)
# Junction: west of the roofs, stairs go west
A,B_=[R for R in RUNS if R['st']=='junction']; xb=1017.
pa,za,_=line_at(A,0,xb); pb,zb_,_=line_at(B_,0,xb); t=(line_at(A,0,xb-14)[0]-pa)+(line_at(B_,0,xb-14)[0]-pb); t/=np.linalg.norm(t); n=np.array([t[1],-t[0]])
footbridge('SM_Station_Footbridge_junction','junction',pa,t,[(0.,za),(float((pb-pa)@n),zb_)])
# ---------------------------------------------------------------- front of the Central station building (house 6643), its right (south) half is flat
h=6643; hx,hy,hz,yw=[float(PL[k][h]) for k in('x','y','z','yaw')]; c_,s_=math.cos(yw),math.sin(yw)
def world(P): P=np.asarray(P,float); return np.stack([hx+c_*P[...,0]-s_*P[...,1],hy+s_*P[...,0]+c_*P[...,1],hz+P[...,2]],-1)
m=MB(32); X0,X1=8.,38.; FL=.6; YB,YF=-1.95,-2.02          # floor level of the building; face of the new wall
def box(c,x0,x1,y0,y1,z0,z1,mat='P_Paint',**k): P_(m,c,[(x0,x1,y0,y1,z0,z1)],mat,**({'r':.010,**k} if c in(cream,white,red) else k))
def cham(mat,col,x,y,r,z0,z1,n=20): m.cyl(mat,(x,y,z0),(x,y,z1),r,n,col=col)
doors=[(17.,19.6),(21.7,24.3),(26.4,29.0)]; wins=[10.,12.6,32.2,34.8]; DZ=FL+3.0
# wall with real openings for doors and ticket windows
xs=[X0]+[v for o in sorted([(a,b,FL,DZ) for a,b in doors]+[(w,w+1.3,FL+1.05,FL+2.15) for w in wins]) for v in o[:2]]+[X1]
ops=sorted([(a,b,FL,DZ) for a,b in doors]+[(w,w+1.3,FL+1.05,FL+2.15) for w in wins])
wall(m,frame((X0,YF),(X1,YF)),X1-X0,FL,FL+4.0,[(a-X0,b-X0,z0,z1,'o') for a,b,z0,z1 in ops],mat='P_Paint',rev=YB-YF+.10,col=cream)
for a,b in zip([X0]+[d[1] for d in doors],[d[0] for d in doors]+[X1]): box(red,a+.10,b-.10,YF-.012,YF,FL,FL+.55,skip='k',r=.005)          # dado, stops at the doors
for a,b in doors:
    box(dark,a,b,-1.93,-1.91,FL,DZ)
    for x in(a,b): box(white,x-.09,x+.09,YF-.06,YF,FL,DZ,flat='tk'); box(white,x-.105,x+.105,YF-.075,YF,FL,FL+.16,flat='kb')
    box(white,a-.09,b+.09,YF-.06,YF,DZ,DZ+.18,flat='k'); box(white,a-.13,b+.13,YF-.10,YF,DZ+.18,DZ+.23,flat='k'); box(white,(a+b)/2-.10,(a+b)/2+.10,YF-.085,YF-.04,DZ-.02,DZ+.20,r=.012); box((.35,.36,.37,1),(a+b)/2-.03,(a+b)/2+.03,-1.99,-1.94,FL,DZ-.55); [box((.35,.36,.37,1),x0_,x1_,-1.985,-1.935,z0_,z1_) for q_ in(0,1) for u0,u1 in(((a+q_*((b-a)/2+.03)+.004),(a+(b-a)/2-.034+q_*((b-a)/2+.03))),) for x0_,x1_,z0_,z1_ in((u0,u0+.05,FL+.01,DZ-.61),(u1-.05,u1,FL+.01,DZ-.61),(u0+.05,u1-.05,FL+.01,FL+.20),(u0+.05,u1-.05,DZ-.67,DZ-.61),(u0+.05,u1-.05,FL+1.02,FL+1.10))]; [m.tube('W_Metal',[((a+b)/2+q_*.075,-1.985,FL+.92),((a+b)/2+q_*.075,-2.035,FL+.92),((a+b)/2+q_*.075,-2.035,FL+1.22),((a+b)/2+q_*.075,-1.985,FL+1.22)],.010,10,(.55,.56,.57,1),bend=.02) for q_ in(-1,1)]; box((.35,.36,.37,1),a,b,-1.99,-1.94,DZ-.6,DZ-.54)
    for x in np.arange(a+.2,b,.2): m.cyl('W_Metal',(x,-1.97,DZ-.54),(x,-1.97,DZ),.012,6,False,col=(.15,.16,.17,1))
for w in wins:
    box(dark,w,w+1.3,-1.93,-1.91,FL+1.05,FL+2.15); box((.9,.7,.4,1),w+.1,w+1.2,-1.945,-1.93,FL+1.9,FL+2.05,'P_Light')
    for x in np.arange(w+.12,w+1.29,.13): m.cyl('W_Metal',(x,-2.0,FL+1.35),(x,-2.0,FL+2.15),.01,6,False,col=(.55,.56,.57,1))
    for z in(FL+1.35,FL+1.75): m.cyl('W_Metal',(w,-2.0,z),(w+1.3,-2.0,z),.012,6,False,col=(.55,.56,.57,1))
    box((.5,0,0,1),w-.12,w+1.42,-2.3,-1.95,FL+.98,FL+1.05,'P_Concrete',flat='k'); box((.35,.36,.37,1),w,w+1.3,-1.99,-1.94,FL+1.05,FL+1.095); box((.35,.36,.37,1),w,w+1.3,-1.99,-1.94,FL+2.105,FL+2.15); [box((.35,.36,.37,1),x_,x_+.045,-1.99,-1.94,FL+1.095,FL+2.105) for x_ in(w,w+.6275,w+1.255)]; [m.hexa('P_Concrete',[[[(x_+u_*.03,yy,FL+(.72 if yy>-2.0 else .92)*(1-k_)+.985*k_) for k_ in(0,1)] for yy in(-2.24,-2.02)][::1] for u_ in(-1,1)],.008,col=(.5,0,0,1)) for x_ in(w+.1,w+1.2)]; box(green,w-.1,w+1.4,YF-.04,YF,FL+2.25,FL+2.62); box(white,w+.15,w+1.15,YF-.045,YF-.04,FL+2.36,FL+2.51)
    for x in(w-.225,w+1.525): m.tube('P_Galv',[(x,-3.375,FL),(x,-3.375,FL+.925),(x,-2.02,FL+.925)],.025,14,bend=.12); m.cyl('P_Galv',(x,-3.35,FL+.50),(x,-2.02,FL+.50),.016,12); m.lathe('P_Galv',(x,-3.375,FL),[(.06,0),(.06,.008),(.027,.012)],16); [m.lathe('P_Galv',(x,-2.032,FL+z_),[(.045,0),(.045,.006),(.026,.010)],16,ax=(0,-1,0)) for z_ in(.925,.50)]
for x in(X0,X1):                                                                                  # end pilasters
    box(cream,x-.3,x+.3,YF-.12,YB,FL,FL+4.0,flat='tb'); box((.5,0,0,1),x-.38,x+.38,YF-.2,YB,FL,FL+.3,'P_Concrete',flat='b'); box(white,x-.34,x+.34,YF-.16,YB,FL+3.62,FL+3.74); box(white,x-.36,x+.36,YF-.18,YB,FL+3.84,FL+4.0)
# porch: columns, roof slab, stepped cornice
CY=-5.6
for x in(9.,15.6,20.65,25.35,30.4,37.):
    box((.55,0,0,1),x-.38,x+.38,CY-.38,CY+.38,FL,FL+.40,'P_Concrete',flat='b',r=.02); m.lathe('P_Concrete',(x,CY,FL+.395),[(.355,0),(.365,.02),(.355,.045),(.325,.055),(.305,.075),(.300,.09)],32,(.55,0,0,1)); m.lathe('P_Paint',(x,CY,FL+.45),[(.29,0),(.29,.54),(.285,.55),(.272,.552)],32,red); m.lathe('P_Paint',(x,CY,FL+.99),[(.272,0),(.272,.9),(.262,1.9),(.252,2.50)],32,cream); m.lathe('P_Concrete',(x,CY,FL+3.44),[(.252,0),(.275,.008),(.275,.03),(.256,.04),(.256,.10),(.27,.115),(.31,.17),(.335,.215),(.335,.26)],32,(.7,0,0,1)); box((.7,0,0,1),x-.4,x+.4,CY-.4,CY+.4,FL+3.7,FL+4.0,'P_Concrete',flat='t')
box(cream,X0-.6,X1+.6,-6.0,YB,FL+4.0,FL+4.25); box((.65,0,0,1),X0-.75,X1+.75,-6.15,YB,FL+4.25,FL+4.33,'P_Concrete'); box(white,X0-.85,X1+.85,-6.25,YB,FL+4.33,FL+4.45); box((.65,0,0,1),X0-.95,X1+.95,-6.35,YB,FL+4.45,FL+4.52,'P_Concrete')
for x in(12.3,18.1,23.,27.9,33.7): box(white,x-.62,x+.62,-4.05,-3.85,FL+3.94,FL+4.0,flat='t'); [m.cyl('P_Light',(x-.57,y_,FL+3.905),(x+.57,y_,FL+3.905),.0165,12,col=(.8,.85,.75,1)) for y_ in(-4.0,-3.9)]; [box(white,x+s_*.59-.014,x+s_*.59+.014,-4.04,-3.86,FL+3.885,FL+3.945,r=.004) for s_ in(-1,1)]
for x in np.arange(X0-.3,X1+.5,.45): box(cream,x-.07,x+.07,-6.1,-6.0,FL+4.06,FL+4.24)                  # dentils
# parapet, name board, pediment with clock
box(cream,X0-.6,X1+.6,-6.0,-5.75,FL+4.52,FL+5.15)
for x in(X0-.45,13.5,X1-5.5,X1+.45): box((.7,0,0,1),x-.22,x+.22,-6.08,-5.7,FL+4.52,FL+5.35,'P_Concrete')
BX0,BX1,BZ0,BZ1=19.2,26.8,FL+4.6,FL+7.13
box(cream,BX0-.35,BX1+.35,-6.0,-5.75,FL+4.52,BZ1+.12); box((.7,0,0,1),BX0-.45,BX1+.45,-6.1,-5.68,BZ1+.12,BZ1+.3,'P_Concrete')
box(dark,BX0-.08,BX1+.08,-6.04,-6.0,BZ0,BZ1+.08)
m.quad('Sign_Station',(BX0,-6.07,BZ0+.03),(BX1,-6.07,BZ0+.03),(BX1,-6.07,BZ1+.05),(BX0,-6.07,BZ1+.05),uv=[(0,1/3-.002),(1,1/3-.002),(1,.002),(0,.002)],col=(.6,0,0,1))
for x in(BX0+1.2,BX1-1.2): box(dark,x-.12,x+.12,-6.45,-6.3,BZ0-.05,BZ0+.05); box((1.,.85,.6,1),x-.1,x+.1,-6.43,-6.32,BZ0+.05,BZ0+.06,'P_Light')
CZ=BZ1+1.15
box(cream,21.6,24.4,-6.0,-5.75,BZ1+.3,CZ+.75); box((.7,0,0,1),21.45,24.55,-6.1,-5.68,CZ+.75,CZ+.92,'P_Concrete'); box((.7,0,0,1),21.9,24.1,-6.06,-5.72,CZ+.92,CZ+1.1,'P_Concrete')
m.lathe('P_Paint',(23,-6.0,CZ),[(.70,0),(.70,.05),(.68,.075),(.655,.09),(.62,.095),(.60,.085),(.585,.07)],48,dark,(0,-1,0)); m.cyl('P_Paint',(23,-6.02,CZ),(23,-6.0,CZ),.60,40,col=dark) if False else None; m.cyl('P_Paint',(23,-6.10,CZ),(23,-6.03,CZ),.592,44,col=(.8,.8,.76,1),rim=.0005)
for i in range(12):
    a=i*math.pi/6; r0=.43 if i%3==0 else .49; m.cyl('P_Paint',(23+math.sin(a)*r0,-6.108,CZ+math.cos(a)*r0),(23+math.sin(a)*.54,-6.108,CZ+math.cos(a)*.54),.012,5,col=dark)
for a,l,r in((-math.pi/3,.30,.022),(math.pi/3,.46,.015)): m.cyl('P_Paint',(23,-6.115,CZ),(23+math.sin(a)*l,-6.115,CZ+math.cos(a)*l),r,6,col=dark)
# plinth with coping, and steps down to the ground
pts=world([(x,-7.9,0) for x in np.linspace(X0,X1,16)]); gz=zg(pts[:,0],pts[:,1]); g0=float(gz.min())-hz; gmax=float(gz.max())-hz
box((.45,0,0,1),X0-.9,X1+.9,-6.5,YB,g0-.3,FL-.06,'Bridge_Concrete'); box((.6,0,0,1),X0-.98,X1+.98,-6.58,YB,FL-.06,FL,'P_Concrete')
ns=max(1,int(math.ceil((FL-gmax)/.16))); rise=(FL-gmax)/ns
for i in range(1,ns):
    z=FL-i*rise; box((.55,0,0,1),14.,32.,-6.58-i*.30,-6.58-(i-1)*.30,g0-.3,z,'P_Concrete',flat='kb'); box((.6,.42,.03,1),14.,32.,-6.58-i*.30,-6.58-i*.30+.04,z,z+.004)
for o in m.d.values():
    for i,(P,F,uv,uv1,col,Nr) in enumerate(o):
        P2=world(P); N2=world(Nr)-[hx,hy,hz]; u1=uv1.copy(); u1[:,0]=2.; o[i]=(P2,F,uv,u1,col,N2)
L_=m.merged(); GL.add('SM_Station_Front_central',L_); TRIS['SM_Station_Front_central']=m.tris()
print('front: centre',np.round(world((23,-4,0))[:2]).tolist(),'floor z %.2f ground %.2f..%.2f steps %d riser %.3f'%(hz+FL,hz+g0,hz+gmax,ns,rise))
# ---------------------------------------------------------------- low girder bridge at (2469,852)
k=np.flatnonzero((np.hypot(q['x']-2470,q['y']-860)<60)&~q['br']); near=cKDTree(np.c_[q['x'][k],q['y'][k]])
I=np.array(TT.query_ball_point((2461,855),14.),int); dn,ni=near.query(np.c_[TX[I],TY[I]]); on=(dn<q['hw'][k][ni]+.3); I,ni=I[on],ni[on]
low=(TZ[I]-q['z'][k][ni]<3.5); I,ni=I[low],ni[low]; P=np.c_[TX[I],TY[I]]; cen=P.mean(0); dd_=np.c_[TDX[I],TDY[I]]; dd_*=np.where(dd_@dd_[0]<0,-1,1)[:,None]; d=dd_.mean(0); d/=np.linalg.norm(d); s=(P-cen)@d; fit=np.polyfit(s,TZ[I],1)
print('low track points',len(I),cen,d); nx=np.array([d[1],-d[0]]); z_=lambda u:float(np.polyval(fit,u))
def onroad(u):
    return any(math.hypot(*(cen+d*(u+du)+nx*v-[q['x'][r],q['y'][r]]))<q['hw'][r] and q['z'][r]<z_(u)-.8 for du in(-.7,0,.7) for v in(-2.2,0,2.2) for r in RT.query_ball_point(cen+d*u+nx*v,8.))
ends=[]
for sg,u in((-1,s.min()-2),(1,s.max()+2)):
    for sh in np.arange(0,12,.5):
        if not onroad(u+sg*sh): break
    ends.append(u+sg*sh)
u0,u1=ends; m=MB(33); a=np.r_[cen+d*u0,z_(u0)]; b=np.r_[cen+d*u1,z_(u1)]
# through girders beside the track; nothing lower than the ballast that is there already (rail - 0.79)
for x in(-2.55,2.55):
    beam(m,'P_Paint',a,b,x-.012,x+.012,-.80,.25,steel); beam(m,'P_Paint',a,b,x-.14,x+.14,.25,.285,steel); beam(m,'P_Paint',a,b,x-.14,x+.14,-.83,-.80,rust)
    for u in np.linspace(u0+.15,u1-.15,int((u1-u0)/1.2)+2):
        p=np.r_[cen+d*u,z_(u)]; o=1 if x>0 else -1; beam(m,'P_Paint',p-np.r_[d*.008,0],p+np.r_[d*.008,0],min(x,x+o*.11),max(x,x+o*.11),-.80,.25,steel)
beam(m,'P_Paint',a,b,-2.54,2.54,-.815,-.795,rust)
for end,u in((-1,u0),(1,u1)):
    road=[q['z'][r] for v in(-2.8,0,2.8) for r in RT.query_ball_point(cen+d*u+nx*v,6.)]; gnd=[float(zg(*(cen+d*u+nx*v))) for v in(-2.8,0,2.8)]
    base=min(road+gnd)-.6; p=cen+d*(u+end*.1); beam(m,'Bridge_Concrete',np.r_[p-d*.55,0],np.r_[p+d*.55,0],-2.9,2.9,base,z_(u)-.83,(.45,0,0,1))
L_=m.merged(); GL.add('SM_Rail_Bridge_13',L_); TRIS['SM_Rail_Bridge_13']=m.tris()
rz=q['z'][k][ni]; print('low bridge span %.1f at'%(u1-u0),np.round(cen).tolist(),'clearance %.2f..%.2f m'%(float((TZ[I]-.83-rz).min()),float((TZ[I]-.83-rz).max())))
GL.save(OUT+'glb/stations2.glb')
# ---------------------------------------------------------------- filtered copy lists
def inside(p,z0,z1,pad=0.):
    return any(abs((p-c)@a)<ha+pad and abs((p-c)@b)<hb+pad and z0<zh and z1>zl for c,a,b,ha,hb,zl,zh in FOOT)
def load(f): return np.fromfile(OUT+f'inst/{f}.bin','<f4').reshape(-1,10)
def yaw_of(r): return -2*math.atan2(r[5],r[6])
M=load('mast'); keep=np.ones(len(M),bool); nplat=nfoot=0
for i,row in enumerate(M):
    yaw=yaw_of(row); e=np.array([math.cos(yaw),math.sin(yaw)]); base=np.array([row[0]/100,-row[1]/100]); zz=row[2]/100; p=base-2.68*e
    for R in RUNS:
        v=p-R['c']; u=v@R['d']; w=v@R['n']
        if R['u'][0]<u<R['u'][-1] and np.interp(u,R['u'],R['a'])<w<np.interp(u,R['u'],R['b']): keep[i]=False; nplat+=1; break
    if keep[i] and any(inside(base+e*x,zz+z0,zz+6.6,.25) for x,z0 in((-2.68,-.6),(-1.8,5.2),(-.9,6.0),(.4,6.0))): keep[i]=False; nfoot+=1
M[keep].tofile(OUT+'inst/mast2.bin'); print('mast %d -> mast2 %d (on platforms %d, at footbridges %d)'%(len(M),keep.sum(),nplat,nfoot))
Pm=load('pier_rail'); pk=np.ones(len(Pm),bool)
for i,row in enumerate(Pm):
    p=(row[0]/100,-row[1]/100)
    if any(math.hypot(p[0]-q['x'][r],p[1]-q['y'][r])<q['hw'][r]+.7 and q['z'][r]<row[2]/100-3 for r in RT.query_ball_point(p,8.)): pk[i]=False
Pm[pk].tofile(OUT+'inst/pier2.bin'); print('pier_rail %d -> pier2 %d'%(len(Pm),pk.sum()))
for f in('station_roof','station_bench','station_lamp','station_tap','station_dustbin','station_clock','station_trolley','station_teastall','station_board_central','station_board_junction'):
    A_=load('st_'+f); ok=np.array([not inside(np.array([r[0]/100,-r[1]/100]),r[2]/100,r[2]/100+(5. if 'lamp' in f else 2.8),1.6 if 'board' in f or 'tea' in f else .6) for r in A_])
    if not ok.all():
        A_[ok].tofile(OUT+f'inst/st_{f}2.bin'); print('st_%s %d -> st_%s2 %d'%(f,len(A_),f,ok.sum()))
        if f=='station_lamp':
            L=json.load(open(OUT+'stations_lamps.json')); gone=A_[~ok]
            L=[h for h in L if not any(math.hypot(h[0]-r[0]/100,h[1]+r[1]/100)<1.5 for r in gone)]; json.dump(L,open(OUT+'stations_lamps2.json','w')); print('lamp heads ->',len(L))
# ---------------------------------------------------------------- check: road clearance and houses
G_=glb_load(OUT+'glb/stations2.glb'); H=np.flatnonzero(PL['arch']>=0); HT=cKDTree(np.c_[PL['x'][H],PL['y'][H]])
for name,prims in G_.items():
    V=np.concatenate([p for _,p,_ in prims]); V=np.c_[V[:,0],-V[:,2],V[:,1]][::3]; bad=0; hs={}
    dd,ii=RT.query(V[:,:2],k=6,distance_upper_bound=12.); f=np.isfinite(dd); ii=np.where(f,ii,0)
    bad=int((f&(dd<q['hw'][ii]-.1)&(V[:,2:3]>q['z'][ii]+.1)&(V[:,2:3]<q['z'][ii]+4.5)&~q['br'][ii]).any(1).sum())
    for v,near_ in zip(V,HT.query_ball_point(V[:,:2],60.)):
        for j in near_:
            i=H[j]
            if i!=6643 and plan_in(i,v[:2],-.1) and v[2]>PL['z'][i]-.5: hs[int(i)]=hs.get(int(i),0)+1
    print('check',name,'tris',TRIS[name],'points in road clearance',bad,'houses touched',{i:(str(PL['kind'][i]),int(n)) for i,n in hs.items()})
say('done')
