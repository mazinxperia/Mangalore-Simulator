"""Google Open Buildings 2.5D (2023, open data): height raster for the 6 km box. args: <pylib> <out folder>"""
import sys; sys.path.insert(0,sys.argv[1]); import rasterio,numpy as np; from rasterio.warp import transform_bounds; from rasterio.windows import from_bounds
O=sys.argv[2]; la,lo,d,e=12.863719,74.868637,.0545,.0555
u='https://storage.googleapis.com/open-buildings-temporal-data/v1/geotiffs/3ba34_2023_06_30/tile_9ynd_Uh8TR4.tif'
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT=60):
    with rasterio.open(u) as f:
        B=transform_bounds('EPSG:4326',f.crs,lo-e,la-d,lo+e,la+d); print(f.count,f.descriptions,f.res,'tile',[round(v) for v in f.bounds],'want',[round(v) for v in B],flush=True); q=max(1,round(1/f.res[0])); w=from_bounds(*B,f.transform).round_offsets().round_lengths(); sh=(int(w.height/q),int(w.width/q))
        for i,n in enumerate(f.descriptions,1):
            a=f.read(i,window=w,out_shape=sh,boundless=True,fill_value=0); a=np.nan_to_num(a); t=f.window_transform(w)*rasterio.Affine.scale(w.width/sh[1],w.height/sh[0])
            with rasterio.open(f'{O}/google25d_{n or i}.tif','w',driver='GTiff',width=sh[1],height=sh[0],count=1,dtype='float32',crs=f.crs,transform=t,compress='deflate') as g: g.write(a.astype('float32'),1)
            print(n,sh,a.min(),np.percentile(a,[50,95,99.9]),a.max(),flush=True)
