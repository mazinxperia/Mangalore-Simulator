"""puts pictures of a test side by side. args: <scratch> <out name> <columns> <width of one> names..."""
import sys; S=sys.argv[1]; sys.path.insert(0,S+'/pylib'); from PIL import Image
c,w=int(sys.argv[3]),int(sys.argv[4]); I=[Image.open(f'{S}/{n}.jpg').convert('RGB') for n in sys.argv[5:]]; h=round(w*I[0].height/I[0].width); o=Image.new('RGB',(w*c,h*(-(-len(I)//c)))); [o.paste(m.resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h)) for i,m in enumerate(I)]; o.save(f'{S}/{sys.argv[2]}.jpg',quality=88); print(o.size,'one was',I[0].size)
