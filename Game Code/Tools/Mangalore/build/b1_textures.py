"""Surfaces for the game: _D colour, _N normal (Unreal direction), _M masks (R rough, G height, B shade). Also: laterite block wall, wall leaks, leaves, manholes, potholes gravel.
 -> SourceFiles/Mangalore/tex/*.png|jpg , tex_mean.json"""
import sys,os,glob; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from PIL import Image; from scipy.ndimage import gaussian_filter,map_coordinates; import concurrent.futures as cf
A=BL+'assets/'; T=OUT+'tex/'; os.makedirs(T,exist_ok=True); PH=A+'polyhaven/textures/'; AC=A+'ambientcg/'
L='''asphalt_04 asphalt_02 worn_asphalt road_damaged dirty_concrete concrete_floor_damaged_01 cracked_concrete damaged_concrete_floor red_mud_stones red_dirt_mud_01 red_laterite_soil_stones brown_mud gravel_road leafy_grass sparse_grass forest_leaves_03 brown_mud_leaves_01 leaf_scattered_gravel
 concrete_pavers interlocking_concrete_pavers worn_patterned_pavers brick_pavement_02 patterned_concrete_pavers plastered_wall_04 plastered_wall_02 worn_mossy_plasterwall painted_plaster_wall peeling_painted_wall damaged_plaster concrete_wall_006 concrete_moss concrete_block_wall old_stone_wall stacked_stone_wall
 clay_roof_tiles_03 clay_roof_tiles corrugated_iron_02 rusty_corrugated_iron worn_corrugated_iron terracotta_floor_tiles painted_metal_shutter worn_shutter rusted_shutter rusty_painted_metal weathered_brown_planks dark_wood coast_sand_01 rock_pitted_mossy excavated_soil_wall slab_tiles'''.split()
def op(f,m='RGB',s=2048): i=Image.open(f).convert(m); return i if i.size==(s,s) else i.resize((s,s),Image.LANCZOS)
def pack(k):
    p=f'{PH}{k}/{k}_'; D=op(p+'Diffuse_2k.jpg'); D.save(T+f'T_MG_{k}_D.jpg',quality=94); mean=[float(v) for v in ((np.asarray(D.resize((64,64),Image.BOX))/255.)**2.2).reshape(-1,3).mean(0)]
    n=np.asarray(op(p+'nor_gl_2k.jpg')).copy(); n[...,1]=255-n[...,1]; Image.fromarray(n).save(T+f'T_MG_{k}_N.png',compress_level=1)
    g=lambda s,d:np.asarray(op(p+s+'_2k.jpg','L')) if os.path.exists(p+s+'_2k.jpg') else np.full((2048,2048),d,np.uint8)
    h=g('Displacement',128).astype(float); a,b=np.percentile(h,[1,99]); h=np.clip((h-a)/max(b-a,1)*255,0,255).astype('u1'); Image.fromarray(np.stack([g('Rough',200),h,g('AO',255)],-1)).save(T+f'T_MG_{k}_M.png',compress_level=1); return k,mean
def nrm(h,s): gy,gx=np.gradient(np.pad(h,2,'wrap')); gx,gy=gx[2:-2,2:-2]*s,gy[2:-2,2:-2]*s; l=np.sqrt(gx*gx+gy*gy+1); return (np.stack([-gx/l,-gy/l,1/l],-1)*127.5+127.5).clip(0,255).astype('u1')       # Unreal: green points down the picture
def tile_noise(n,cell,rg): m=n//cell; a=rg.standard_normal((m,m)); y,x=np.mgrid[0:n,0:n]/cell; return map_coordinates(a,[y,x],order=3,mode='grid-wrap')
def laterite():
    rg=np.random.default_rng(8); n=2048; src=[np.asarray(op(f'{PH}{k}/{k}_Diffuse_2k.jpg')).astype(np.float32)/255 for k in('red_mud_stones','red_dirt_mud_01','gravel_road','excavated_soil_wall')]; ds=[np.asarray(op(f'{PH}{k}/{k}_Displacement_2k.jpg','L')).astype(np.float32)/255 for k in('worn_cracked_plaster','rock_pitted_mossy')]
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n*2.4; warp=(tile_noise(n,128,rg)*.006,tile_noise(n,128,rg)*.006); x=x+warp[0]+tile_noise(n,16,rg)*.0016; y=y+warp[1]+tile_noise(n,16,rg)*.0016
    row=np.floor(y/.20).astype(int)%12; xo=x+(row%2)*.2; col=np.floor(xo/.40).astype(int)%6; fx=np.abs((xo/.40)%1-.5)*.40; fy=np.abs((y/.20)%1-.5)*.20; ed=np.minimum(.2-fx,.1-fy); joint=np.clip((ed-.004)/.012,0,1); idx=row*6+col; r1,r2,r3=rg.random(72),rg.random(72),rg.random(72); C=np.zeros((n,n,3),np.float32); Hh=np.zeros((n,n),np.float32)
    for q in range(72):
        m=idx==q; yy,xx=np.nonzero(m); oy,ox=rg.integers(0,2048,2); s=src[[0,1,0,2,3][rg.integers(5)]]; c=s[(yy+oy)%2048,(xx+ox)%2048]; c=c/c.mean(0)*(np.array([.47,.20,.105])*(1-r2[q])+np.array([.56,.30,.14])*r2[q])*(.66+.6*r1[q]); d=ds[0][(yy*2+oy)%2048,(xx*2+ox)%2048]*.6+ds[1][(yy+ox)%2048,(xx+oy)%2048]*.4; pit=np.clip((.42-d)*4,0,1); C[yy,xx]=c*(1-.55*pit)[:,None]; Hh[yy,xx]=d*.55+r3[q]*.12-.35*pit
    pits=np.clip((tile_noise(n,9,rg)*.6+tile_noise(n,21,rg)*.6-1.05)*1.6,0,1); C*=(1-.6*pits)[...,None]; Hh-=pits*.45; mort=np.array([.38,.33,.28])*(.85+.12*tile_noise(n,8,rg))[...,None]*(.9+.1*tile_noise(n,64,rg))[...,None]; J=joint[...,None]; C=mort*(1-J)+C*J; Hh=Hh*joint+(joint-1)*.35+.5; moss=np.clip((tile_noise(n,170,rg)+.6*tile_noise(n,40,rg)-.75)*1.1,0,1)*(1-.5*J[...,0]*.0); C=C*(1-.62*moss[...,None])+np.array([.10,.115,.055])*.62*moss[...,None]; C=C.clip(0,1); Hh=np.clip(Hh/1.25,0,1)
    Image.fromarray((C**(1/1.0)*255).astype('u1')).save(T+'T_MG_laterite_D.jpg',quality=94); Image.fromarray(nrm(gaussian_filter(Hh,.8,mode='wrap'),16.)).save(T+'T_MG_laterite_N.png',compress_level=1); ao=np.clip(1-(gaussian_filter(Hh,14,mode='wrap')-Hh)*2.4,.3,1); Image.fromarray(np.stack([np.full((n,n),236,'u1'),(Hh*255).astype('u1'),(ao*255).astype('u1')],-1)).save(T+'T_MG_laterite_M.png',compress_level=1); return 'laterite',[float(v) for v in (C**2.2).reshape(-1,3).mean(0)]
def ac(k,s): 
    f=glob.glob(f'{AC}{k}/*_{s}.*'); return f[0] if f else None
def masks():
    m=lambda k,s=2048:np.asarray(op(ac(k,'Opacity') or ac(k,'Color'),'L',s))
    Image.fromarray(np.stack([m('Leaking002'),m('Leaking007'),m('Leaking006')],-1)).save(T+'T_MG_Leaks_M.png',compress_level=1); Image.fromarray(np.stack([m('SurfaceImperfections003',1024),m('Smear001',1024),m('Leaking009',1024)],-1)).save(T+'T_MG_Smears_M.png',compress_level=1)
    for k in('ScatteredLeaves001','ScatteredLeaves003','ScatteredLeaves005','ManholeCover005','ManholeCover008','ManholeCover009','AsphaltDamage001'):
        c=op(ac(k,'Color'),'RGB',1024); a=op(ac(k,'Opacity'),'L',1024) if ac(k,'Opacity') else Image.new('L',(1024,1024),255); c.putalpha(a); c.save(T+f'T_MG_{k}_D.png',compress_level=1); n=np.asarray(op(ac(k,'NormalGL'),'RGB',1024)).copy(); n[...,1]=255-n[...,1]; Image.fromarray(n).save(T+f'T_MG_{k}_N.png',compress_level=1)
    return 'masks',None
if __name__=='__main__':
    with cf.ThreadPoolExecutor(10) as ex: M=dict([*ex.map(pack,L)]); 
    k,v=laterite(); M[k]=v; masks(); json.dump(M,open(OUT+'tex_mean.json','w')); f=os.listdir(T); say('files',len(f),'MB',round(sum(os.path.getsize(T+x) for x in f)/1e6)); 
    a=Image.new('RGB',(1200,400)); [a.paste(Image.open(T+f'T_MG_laterite_{s}').convert('RGB').resize((400,400),Image.LANCZOS),(i*400,0)) for i,s in enumerate(('D.jpg','N.png','M.png'))]; a.save(sys.argv[2])
