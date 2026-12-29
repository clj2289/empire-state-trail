import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc, time,sys
from concurrent.futures import ThreadPoolExecutor
s3=fs.S3FileSystem(anonymous=True,region="us-west-2",proxy_options=__import__('os').environ.get("HTTPS_PROXY"))
R="overturemaps-us-west-2/release/2026-12-16.0"
f=(pc.field("bbox","xmin")<-81.80)&(pc.field("bbox","xmax")>-82.80)&(pc.field("bbox","ymin")<30.45)&(pc.field("bbox","ymax")>29.40)
for th,ty in [("transportation","segment"),("transportation","connector"),("base","land_use")]:
    t=time.time()
    d=ds.dataset(f"{R}/theme={th}/type={ty}/",filesystem=s3,format="parquet")
    T=d.to_table(filter=f); pq.write_table(T,f"data/{ty}.parquet"); print(ty,T.num_rows,T.schema.names,time.time()-t,flush=True)
