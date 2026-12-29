"""Mark edges lying on a road in FDOT's inventory (public road evidence): 5 sample points all within 22 m."""
import json,pickle,numpy as np,shapely
from shapely.geometry import shape
from pyproj import Transformer
T=Transformer.from_crs(4326,26917,always_xy=True).transform
E=pickle.load(open('data/edges2.pkl','rb')); S=[]
for n in('local_roads','county_roads','trucks_2025'):
    for f in json.load(open(f'fdot/{n}.geojson'))['features']:
        if f['geometry']:
            g=shape(f['geometry'])
            for p in getattr(g,'geoms',[g]):
                c=np.column_stack(T(*np.array(p.coords)[:,:2].T)); S.append(np.stack([c[:-1],c[1:]],1))
t=shapely.STRtree(shapely.linestrings(np.concatenate(S)))
C=[e for e in E if e['cls'] in('residential','unclassified','tertiary','secondary','primary','service') and e['aadt'] is None and e['m']>45]
P=np.array([[e['p'].interpolate(q,normalized=True) for q in(.05,.3,.5,.7,.95)] for e in C])
hit=np.zeros(P.size,bool); hit[np.unique(t.query(P.ravel(),predicate='dwithin',distance=22)[0])]=1
hit=hit.reshape(P.shape).all(1)
for e in E: e['inv']=e['aadt'] is not None
for e,h in zip(C,hit): e['inv']=bool(h)
pickle.dump(E,open('data/edges2.pkl','wb')); print('extra confirmed',hit.sum(),'of',len(C))
