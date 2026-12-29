"""Attach FDOT 2025 AADT to graph edges: same place (<=22 m) and same direction (<=25 deg) for over half the edge."""
import json,pickle,math,numpy as np,shapely
from shapely.geometry import shape
from pyproj import Transformer
T=Transformer.from_crs(4326,26917,always_xy=True).transform
E=pickle.load(open('data/edges.pkl','rb'))
segs=[];val=[]
for f in json.load(open('fdot/aadt_2025_florida.geojson'))['features']:
    if not f['geometry']: continue
    g=shape(f['geometry']); b=g.bounds
    if b[0]>-81.50 or b[2]<-84.5 or b[1]>30.75 or b[3]<29.3: continue
    g=shapely.transform(g,lambda x:np.column_stack(T(x[:,0],x[:,1])))
    for part in getattr(g,'geoms',[g]):
        c=np.array(part.coords)
        for p,q in zip(c[:-1],c[1:]):
            if np.hypot(*(q-p))>0.01: segs.append((p,q)); val.append(f['properties'])
L=shapely.linestrings(np.array(segs)); d=np.array(segs); br=np.degrees(np.arctan2(d[:,1,1]-d[:,0,1],d[:,1,0]-d[:,0,0]))%180
tree=shapely.STRtree(L); n=0; W=[];K=[];own=[]
for q,e in enumerate(E):
    e['aadt']=None
    if e['cls'] in('footway','cycleway','path','steps','track','bridleway','pedestrian') or e['sub'] or e['m']<1: continue
    k=max(1,int(e['m']//40)); W.append(q); K.append(k); own.append(np.repeat(len(W)-1,k))
own=np.concatenate(own); K=np.array(K); first=np.r_[0,np.cumsum(K)[:-1]]; t=(np.arange(len(own))-first[own]+.5)/K[own]
P=np.array([E[q]['p'] for q in W])[own]; M=np.array([E[q]['m'] for q in W])[own]
ip=shapely.line_interpolate_point; mid=ip(P,t*M); a=shapely.get_coordinates(ip(P,np.maximum(0,t*M-3))); b=shapely.get_coordinates(ip(P,np.minimum(M,t*M+3)))
h=np.degrees(np.arctan2(b[:,1]-a[:,1],b[:,0]-a[:,0]))%180
A,J=tree.query(mid,predicate='dwithin',distance=22); x=np.abs(h[A]-br[J]); x=np.minimum(x,180-x); ok=x<=25; A,J=A[ok],J[ok]
D=shapely.distance(L[J],mid[A]); o=np.lexsort((D,A)); A,J=A[o],J[o]; f=np.r_[True,A[1:]!=A[:-1]]; A,J=A[f],J[f]
hits={}
for q,j in zip(own[A],J): v=val[j]; hits.setdefault(q,{}).setdefault((v['ROADWAY'],v['COSITE']),[0,v])[0]+=1
for q,hit in hits.items():
    if sum(z[0] for z in hit.values())>K[q]/2:
        v=max(hit.values(),key=lambda z:z[0])[1]; e=E[W[q]]; e['aadt']=v['AADT']; e['truck']=v['TFCTR']; e['site']=v['COSITE']; e['est']=v['AADTFLG']; n+=1
pickle.dump(E,open('data/edges2.pkl','wb'))
import collections
c=collections.defaultdict(lambda:[0,0])
for e in E: c[e['cls']][0]+=e['m']/1e3; c[e['cls']][1]+=e['m']/1e3*(e['aadt'] is not None)
for k,(a,b) in c.items(): print(k,round(a),'km, with AADT',round(b),f'{b/a:.0%}')
