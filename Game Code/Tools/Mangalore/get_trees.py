"""Tree heights, 1 m (Meta and World Resources Institute, v1, CC BY 4.0). Only the window of the 10 km box is fetched. args: <pylib> <out folder>"""
import sys,math; sys.path.insert(0,sys.argv[1]); import rasterio,numpy as np; from rasterio.windows import from_bounds
O=sys.argv[2]; la,lo,d,e=12.863719,74.868637,.0475,.0485; z=9; n=2**z; x=int((lo+180)/360*n); y=int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)
qk=''.join(str(((x>>i)&1)+2*((y>>i)&1)) for i in range(z-1,-1,-1)); R=6378137.; mx=lambda l:math.radians(l)*R; my=lambda l:math.asinh(math.tan(math.radians(l)))*R
u=f'https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/{qk}.tif'; print(u,flush=True)
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT=120,GDAL_HTTP_MAX_RETRY=4,GDAL_HTTP_RETRY_DELAY=3):
    with rasterio.open(u) as f:
        print(f.crs,f.shape,f.res,f.dtypes,flush=True); w=from_bounds(mx(lo-e),my(la-d),mx(lo+e),my(la+d),f.transform).round_offsets().round_lengths(); a=f.read(1,window=w); t=f.window_transform(w); crs=f.crs
print(a.shape,a.dtype,'max',a.max(),'share over 3 m',(a>3).mean(),flush=True)
with rasterio.open(O+'/tree_height_1m.tif','w',driver='GTiff',width=a.shape[1],height=a.shape[0],count=1,dtype='uint8',crs=crs,transform=t,compress='deflate') as g: g.write(np.clip(a,0,255).astype('uint8'),1)
print('saved')
