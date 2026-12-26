"""Full tour of the compound from the walk map: finds the way from place to place. -> Saved/Shots/tour.json (used by Build/96_ue_walk_tour.py)"""
import json,math,os,heapq
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=json.load(open(P+'/Saved/Shots/walk_map.json')); st=d['step']; C=d['cells']; E=d['edges']; G={}; D=((1,0),(-1,0),(0,1),(0,-1))
for n,(i,j,z) in enumerate(C): G.setdefault((i,j),[]).append((z,n))
def nb(n):
    i,j,z=C[n]
    for b,(a,c) in enumerate(D):
        if E[n]>>b&1:
            q=min(G.get((i+a,j+c),[]),key=lambda t:abs(t[0]-z),default=None)
            if q and abs(q[0]-z)<.62: yield q[1]
edge=[4-len(list(nb(n))) for n in range(len(C))]
def near(x,y,z): return min((n for n in range(len(C)) if abs(C[n][2]-z)<.9),key=lambda n:(C[n][0]*st-x)**2+(C[n][1]*st-y)**2+edge[n]*.15)
def way(a,b):
    bi,bj,bz=C[b]; H=[(0,0,a,-1)]; came={}; best={a:0}
    while H:
        f,g,n,p=heapq.heappop(H)
        if n in came: continue
        came[n]=p
        if n==b:
            L=[]
            while n!=-1: L.append(n); n=came[n]
            return L[::-1]
        for m in nb(n):
            c=g+1+edge[m]*.8
            if m in came or c>=best.get(m,1e9): continue
            best[m]=c; heapq.heappush(H,(c+abs(C[m][0]-bi)+abs(C[m][1]-bj),c,m,n))
u=(28/32.861,-17.2/32.861); BK=lambda x,y:(-72+u[0]*x-u[1]*y,50.2+u[1]*x+u[0]*y); FR=lambda x,y:(-76.6+x,30+y); F0,F1=-6.4,-2.95
T=[('road outside',-113,5,-6.3),('gate',-105,28,F0),('club door',*FR(11.5,-3),F0),('club lobby',*FR(4,3.6),F0),('games room',*FR(15.5,4),F0),('stairs down',*FR(20.2,2.6),F0),('stairs up',*FR(26.9,1.),F1),('foosball hall',*FR(17.5,3),F1),('snooker',*FR(5,1),F1),('red corridor',-64,42,F1),('gym lobby',*BK(9.9,1.6),F1),('gym',*BK(5.2,4.4),F1),('yoga',*BK(14.5,4.4),F1),('ladies B1',*BK(19.6,4),F1),('gents B1',*BK(21.9,3.4),F1),('up to G entrance',*FR(21.,1.1),.05),('back in',-52,35.6,F1),('club door again',*FR(11.5,-3),F0),('garden',-68.5,43,F0),('party hall',*BK(5,.9),F0),('hall from garden',-62,43,F0),('table tennis',*BK(18.4,1.4),F0),('squash',*BK(26,4.4),F0),('club hall',-54,37,F0),('changing rooms',-81.6,42,F0),('lower parking door',-48,25.5,F0),('lower parking',0,12,-7.05),('lower parking C',150,-66,-7.05),('lower parking door 2',-48,25.5,F0),('parking ramp',-62,19,-4.),('upper parking',0,12,-3.55),('upper parking C',150,-66,-3.55),('parking ramp 2',-62,19,-4.),('podium ramp',-48,-1,-.6),('podium west',-36,24,0),('club entrance G',*FR(27.2,1.1),.05),('past the stairs',*FR(21.,1.1),.05),('ladies pool',*FR(18.6,6),.54),('gents pool',*FR(16.1,6),.54),('roof garden',-66,33,.5),('pool deck',-80,46,.06),('white bridge',-62,41.5,.95),('back roof garden',*BK(16,4),.5),('podium',-30,-10,0),('tunnel A',14,0,0),('lift hall A',0,-1.2,0),('supermarket',5.5,-11,0),('garden walk',38,-18,0),('play area',66,6,.05),('lobby B',75,-26,0),('football',112,-45,0),('basketball',82,-62,0),('play area 2',58,-60,0),('lobby C',154,-62,0),('far end',186,-62,0),('start',46,-8,0)]
N=[(t[0],near(*t[1:])) for t in T]; out=[]; tot=0
for (a,na),(b,nb_) in zip(N,N[1:]):
    L=way(na,nb_)
    if not L: print('NO WAY',a,'->',b); out.append(dict(name=b,pts=None,to=[C[nb_][0]*st,C[nb_][1]*st,C[nb_][2]])); continue
    q=L[::2]+([L[-1]] if (len(L)-1)%2 else []); tot+=len(L)*st; out.append(dict(name=b,pts=[[round(C[n][0]*st,2),round(C[n][1]*st,2),C[n][2]] for n in q]))
json.dump(out,open(P+'/Saved/Shots/tour.json','w')); print('legs',len(out),'length m',round(tot),'| nearest place more than 1.2 m away:',[(t[0],round(math.dist((C[n][0]*st,C[n][1]*st),t[1:3]),1)) for t,(_,n) in zip(T,N) if math.dist((C[n][0]*st,C[n][1]*st),t[1:3])>1.2])
