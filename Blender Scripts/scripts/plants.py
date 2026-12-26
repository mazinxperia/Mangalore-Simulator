# plant models shared by the whole project
def coconut(name,h,seed,fr=24):
    b=MB(); rr=random.Random(seed); lean=rr.uniform(.08,.22)*h; ph=rr.uniform(0,6.28); pts=[]
    for i in range(12): t=i/11; pts.append((Vector((math.cos(ph)*lean*t**1.8,math.sin(ph)*lean*t**1.8,h*t)),.17*(1-t*.45)+(.10 if i==0 else 0)))
    for (p,r),(q,s) in zip(pts,pts[1:]):
        for k in range(8): a,c=k*6.283/8,(k+1)*6.283/8; b.poly([tuple(p+Vector((math.cos(a)*r,math.sin(a)*r,0))),tuple(p+Vector((math.cos(c)*r,math.sin(c)*r,0))),tuple(q+Vector((math.cos(c)*s,math.sin(c)*s,0))),tuple(q+Vector((math.cos(a)*s,math.sin(a)*s,0)))],'Palm Trunk')
    top=pts[-1][0]
    for i in range(6): a=rr.uniform(0,6.28); c=top+Vector((math.cos(a)*.28,math.sin(a)*.28,-.32)); b.cyl(c.x,c.y,c.z-.14,c.z+.14,.13,'Coconut',7)
    for i in range(fr):
        a=i*2.399+rr.uniform(-.15,.15); el=1.15-1.75*(i/fr)**.9; ln=rr.uniform(3.9,4.9); P=[top+Vector((0,0,.1))]; d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); n=18; mat='Palm Old' if i>fr-4 else None
        for k in range(n): d=(d+Vector((0,0,-.075-.024*k/n))).normalized(); P.append(P[-1]+d*ln/n)
        side_=Vector((-math.sin(a),math.cos(a),0))
        for k in range(n): w=.035*(1-k/n)+.008; b.poly([tuple(P[k]-side_*w),tuple(P[k]+side_*w),tuple(P[k+1]+side_*w*.9),tuple(P[k+1]-side_*w*.9)],mat or 'Palm Leaf')
        for k in range(2,n+1):
            f=(P[k]-P[k-1]).normalized()
            for j in range(2):
                p=P[k-1].lerp(P[k],j/2); u=(k+j/2)/n; l=1.12*math.sin(math.pi*min(1,u*.86+.12))**.7+.12
                for s in(1,-1): leafq(b,p,side_*s+f*.55+Vector((0,0,-.40-rr.uniform(0,.45))),Vector((0,0,1)),l*rr.uniform(.88,1.1),.15,mat or ('Palm Leaf' if rr.random()<.7 else 'Leaf Light'))
    return b.mesh(name)
leaf('Palm Leaf',srgb(52,86,30),srgb(104,126,48)); leaf('Palm Old',srgb(120,96,44),srgb(156,128,66)); plain('Palm Trunk',srgb(118,106,90),.9,bump=.6,bscale=14,var=.25); plain('Coconut',srgb(122,126,52),.5)
