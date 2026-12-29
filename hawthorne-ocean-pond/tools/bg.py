import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc,os
s3=fs.S3FileSystem(anonymous=True,region="us-west-2",proxy_options=os.environ.get("HTTPS_PROXY"))
f=(pc.field("bbox","xmin")<-81.80)&(pc.field("bbox","xmax")>-82.65)&(pc.field("bbox","ymin")<30.35)&(pc.field("bbox","ymax")>29.50)
for p in("theme=base/type=water","theme=divisions/type=division"):
    T=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/"+p+"/",filesystem=s3,format="parquet").to_table(filter=f); pq.write_table(T,'data/'+p.split('=')[-1]+'.parquet'); print(p,T.num_rows,T.schema.names)
