"""Cuts the 6 km box round home out of the open Overture map (OpenStreetMap, Google, Microsoft...). args: <pylib> <out folder> [theme/type ...]"""
import sys,os,time; sys.path.insert(0,sys.argv[1]); import duckdb
O=sys.argv[2]; R='s3://overturemaps-us-west-2/release/2026-12-16.0/'; la,lo,d,e=12.863719,74.868637,.0545,.0555
T=sys.argv[3:] or ['buildings/building','places/place','transportation/segment','base/water','base/land_use','base/infrastructure','base/land']
c=duckdb.connect(); c.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2'; SET memory_limit='4GB'; SET threads=8")
for t in T:
    a,b=t.split('/'); t0=time.time(); f=f'{O}/{b}.parquet'
    c.execute(f"COPY (SELECT * FROM read_parquet('{R}theme={a}/type={b}/*.parquet') WHERE bbox.xmin<{lo+e} AND bbox.xmax>{lo-e} AND bbox.ymin<{la+d} AND bbox.ymax>{la-d}) TO '{f}' (FORMAT PARQUET)")
    print(t,c.execute(f"SELECT count(*) FROM read_parquet('{f}')").fetchone()[0],round(os.path.getsize(f)/1e6,1),'MB',round(time.time()-t0),'s',flush=True)
