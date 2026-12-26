"""Two more menu icons in the same thin line as a62_ui_pictures.py (its drawing kit is used): a walking man (New walk) and three sliders (Advanced). python a86_ui_icons.py <pylib> -> SourceFiles/Mangalore/ui"""
import sys; _f=__file__.replace('\\','/').rsplit('/',1)[0]+'/'; sys.path[:0]=[sys.argv[1],_f]
_s=open(_f+'a62_ui_pictures.py',encoding='utf-8').read(); exec(_s[:_s.index("if want('logo'):")])
def gap(x,y,x0,x1,r=5.5): return [Pa(x0,y,x-r,y),Pa(x+r,y,x1,y),circ(x,y,r)]
NEW=dict(walk=lambda a,l:a.line([circ(36.5,11.5,5.2),Pa(35,21.5,31.5,37.5),Pa(31.5,37.5,39.5,45,42.5,56.5),Pa(31.5,37.5,27.5,47.5,19,56),Pa(34.6,23.5,26,28,22,36.5),Pa(34.6,23.5,41,31,49,33.5)],l),
    advanced=lambda a,l:a.line(gap(41,17,9,55)+gap(22,32,9,55)+gap(36,47,9,55),l))
for k,f in NEW.items(): a=Art(64,64); f(a,2.4); save(a.png(),'icon_%s.png'%k)
if len(sys.argv)>2:
    S=Image.new('RGB',(900,240),(30,34,40)); x=20
    for n in('icon_play','icon_walk','icon_pin','icon_settings','icon_advanced','icon_controls','icon_quit'): im=Image.open(UI+n+'.png').resize((112,112),Image.LANCZOS); S.paste(im,(x,20),im); im=Image.open(UI+n+'.png').resize((34,34),Image.LANCZOS); S.paste(im,(x+40,170),im); x+=124
    S.save(sys.argv[2])
