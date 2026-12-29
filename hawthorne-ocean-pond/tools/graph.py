"""Build bike graph from Overture segments, split at connectors, with access evaluated per sub-edge."""
import pyarrow.parquet as pq, shapely, pickle, collections
from shapely.ops import substring
from pyproj import Transformer
P=Transformer.from_crs(4326,26917,always_xy=True).transform
PI=Transformer.from_crs(26917,4326,always_xy=True).transform
import numpy as np
def status(rules,a,b):
    """public / private / no-bikes / customers for the stretch a..b (fractions)"""
    st=None; bike=None; back=True
    for r in rules or []:
        bt=r['between']
        if bt and (min(b,bt[1])-max(a,bt[0]))<=1e-6: continue
        w={k:v for k,v in (r['when'] or {}).items() if v}; t=r['access_type']; m=w.get('mode'); rec=w.get('recognized') or []; us=w.get('using') or []
        if m and 'bicycle' not in m:
            continue
        if w.get('heading'):
            if t=='denied' and w['heading']=='backward' and not (m): back=False
            continue
        if m:
            if t=='denied': bike='no'
            elif not rec and not us: bike='yes'
            elif rec: bike='private'
            continue
        if t=='denied': st='private'
        elif 'as_private' in rec: st='private'
        elif rec or 'as_customer' in us: st='restricted'
        elif 'at_destination' in us: st='destination'
        elif st is None and not w: st='public'
    if bike=='no': return 'nobike',back
    if bike=='yes': return 'bike',back
    if bike=='private': return 'private',back
    return st or 'untagged',back
rows=pq.read_table('data/segment.parquet',columns=['id','names','subtype','class','subclass','access_restrictions','road_surface','connectors','routes','sources','geometry']).to_pylist()
E=[]
for r in rows:
    if r['subtype']!='road' or r['subclass'] in('driveway','parking_aisle','drive_through','sidewalk') or r['class']=='steps': continue
    g=shapely.from_wkb(r['geometry']); cs=sorted({(c['at'],c['connector_id']) for c in r['connectors']})
    gp=shapely.transform(g,lambda x:__import__('numpy').column_stack(P(x[:,0],x[:,1])))
    for (a,i),(b,j) in zip(cs,cs[1:]):
        if b-a<1e-9: continue
        s,back=status(r['access_restrictions'],a,b)
        surf=None
        for x in r['road_surface'] or []:
            bt=x['between']
            if not bt or bt[0]<=(a+b)/2<=bt[1]: surf=x['value']
        E.append(dict(u=i,v=j,seg=r['id'],osm=(r['sources'] or [{}])[0].get('record_id'),name=(r['names'] or {}).get('primary'),cls=r['class'],sub=r['subclass'],acc=s,back=back,surf=surf,
          refs=sorted({q['ref'] for q in r['routes'] or [] if q.get('ref')}),p=substring(gp,a,b,normalized=True)))
GG=shapely.transform(np.array([e['p'] for e in E]),lambda x:np.column_stack(PI(x[:,0],x[:,1])))
for e,g in zip(E,GG): e['m']=e['p'].length; e['g']=g
pickle.dump(E,open('data/edges.pkl','wb'))
print(len(E)); 
for k in('acc','surf'): print(collections.Counter((e['cls'],e[k]) for e in E if e['cls'] not in('footway','steps')).most_common(40))
