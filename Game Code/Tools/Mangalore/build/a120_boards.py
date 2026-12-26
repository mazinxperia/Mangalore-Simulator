"""The folding board in front of the shops with a real painted sheet on both sides (surface Board_Ads, 16 offers, every copy another one) -> glb/board_ads.glb (mesh SM_D_Board, same place and size as before). args: <pylib>"""
import sys,os; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
s=open(os.path.dirname(os.path.abspath(__file__))+'/a42_street_details.py',encoding='utf-8').read(); __file__=os.path.abspath(__file__); exec(s[:s.index("m=new('RainPipe'")])
m=new('Board',.66,.5,.95,70); W2=C(.60,.60,.57); BK=C(.05,.05,.055)
for s_ in(-1,1):
    R=rot('x',s_*.235); o=V3(0,s_*.23,0); cbox(m,'P_Paint',-.292,.292,-.010,.010,.165,.915,BK,.004,R=R,o=o)
    for x in(-.3,.3): cbox(m,'P_Galv',x-.016,x+.016,-.016,.016,0,.95,STEEL,.004,R=R,o=o)
    for z in(.155,.925): cbox(m,'P_Galv',-.3,.3,-.016,.016,z-.016,z+.016,STEEL,.004,R=R,o=o)
    x0=-.282 if s_<0 else .282; P=np.array([(x0,s_*.0115,.174),(-x0,s_*.0115,.174),(-x0,s_*.0115,.906),(x0,s_*.0115,.906)]); P=P@np.asarray(R).T+np.asarray(o) if np.allclose(np.asarray(R)@np.asarray(R).T,np.eye(3)) else P; n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)
    m.add('Board_Ads',P,np.array([[0,1,2],[0,2,3]]),np.array([[0,1],[1,1],[1,0],[0,0]],float),np.full((4,2),.25 if s_<0 else .75),np.tile([1.,1.,1.,1.],(4,1)),np.tile(n,(4,1))); print('sheet looks to',np.round(n,2))
G=GLB(); O=m.merged(); G.add('SM_D_Board',O); G.save(OUT+'glb/board_ads.glb'); A=np.concatenate([q['P'] for q in O]); print(A.min(0).round(3),A.max(0).round(3),[q['mat'] for q in O])
