"""Ground heights of the 6 km box, only that window is fetched. args: <pylib> <out folder>"""
import sys; sys.path.insert(0,sys.argv[1]); import rasterio,numpy as np; from rasterio.windows import from_bounds
O=sys.argv[2]; la,lo,d,e=12.863719,74.868637,.0545,.0555
U=dict(bare_ground_gedtm30=['https://s3.opengeohub.org/global/edtm/gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v1.2.tif','https://s3.opengeohub.org/global/dtm/v1.2/gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v1.2.tif','https://s3.opengeohub.org/global/edtm/legendtm_rf_30m_m_s_20000101_20231231_go_epsg.4326_v20250130.tif'],copernicus30=['https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N12_00_E074_00_DEM/Copernicus_DSM_COG_10_N12_00_E074_00_DEM.tif'])
for n,L in U.items():
    for u in L:
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT=40):
                with rasterio.open(u) as f:
                    w=from_bounds(lo-e,la-d,lo+e,la+d,f.transform).round_offsets().round_lengths(); a=f.read(1,window=w); p=f.profile; t=f.window_transform(w); s=(f.scales[0],f.offsets[0])
            p.update(driver='GTiff',width=a.shape[1],height=a.shape[0],transform=t,tiled=False,compress='deflate'); [p.pop(k,None) for k in('blockxsize','blockysize')]
            with rasterio.open(f'{O}/{n}.tif','w',**p) as g: g.write(a,1)
            print(n,'ok',a.shape,a.dtype,'min/median/max',np.min(a),np.median(a),np.max(a),'scale',s,u[-60:],flush=True); break
        except Exception as x: print(n,'failed',str(x)[:140],flush=True)
