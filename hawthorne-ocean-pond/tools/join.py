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
    if b[0]>-81.75 or b[2]<-82.85 or b[1]>30.5 or b[3]<29.35: continue
    g=shapely.transform(g,lambda x:np.column_stack(T(x[:,0],x[:,1])))
    for part in getattr(g,'geoms',[g]):
        c=np.array(part.coords)
        for p,q in zip(c[:-1],c[1:]):
            if np.hypot(*(q-p))>0.01: segs.append((p,q)); val.append(f['properties'])
L=shapely.linestrings(np.array(segs)); d=np.array(segs); br=np.degrees(np.arctan2(d[:,1,1]-d[:,0,1],d[:,1,0]-d[:,0,0]))%180
tree=shapely.STRtree(L); n=0
for e in E:
    e['aadt']=None
    if e['cls'] in('footway','cycleway','path','steps','track','bridleway','pedestrian') or e['sub'] or e['m']<1: continue
    k=max(1,int(e['m']//40)); hit={}
    for i in range(k):
        t=(i+.5)/k; a=e['p'].interpolate(max(0,t*e['m']-3)); b=e['p'].interpolate(min(e['m'],t*e['m']+3)); m=e['p'].interpolate(t,normalized=True)
        h=math.degrees(math.atan2(b.y-a.y,b.x-a.x))%180; best=None
        for j in tree.query(m,predicate='dwithin',distance=22):
            x=abs(h-br[j]); x=min(x,180-x)
            if x<=25:
                D=L[j].distance(m)
                if best is None or D<best[0]: best=(D,j)
        if best: v=val[best[1]]; hit.setdefault((v['ROADWAY'],v['COSITE']),[0,v]); hit[(v['ROADWAY'],v['COSITE'])][0]+=1
    if hit and sum(h[0] for h in hit.values())>k/2:
        v=max(hit.values(),key=lambda h:h[0])[1]; e['aadt']=v['AADT']; e['truck']=v['TFCTR']; e['site']=v['COSITE']; e['est']=v['AADTFLG']; n+=1
pickle.dump(E,open('data/edges2.pkl','wb'))
import collections
c=collections.defaultdict(lambda:[0,0])
for e in E: c[e['cls']][0]+=e['m']/1e3; c[e['cls']][1]+=e['m']/1e3*(e['aadt'] is not None)
for k,(a,b) in c.items(): print(k,round(a),'km, with AADT',round(b),f'{b/a:.0%}')
