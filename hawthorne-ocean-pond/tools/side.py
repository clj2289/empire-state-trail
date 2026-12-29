"""Unnamed paths and sidewalks beside a road take that road's traffic: they are not trail."""
import pickle,sys,collections,numpy as np,shapely
sys.argv=['x']; sys.path.insert(0,'scripts'); import route
E=pickle.load(open('data/edges2.pkl','rb'))
for a,b in zip(E,route.E): a['k0']=b['k']
for e in E:
    if e.get('side'): e['aadt']=None
    e['side']=False
roads=[e for e in E if e['cls'] in('residential','unclassified','tertiary','secondary','primary','trunk') and e['aadt'] is not None]
t=shapely.STRtree([e['p'] for e in roads])
C=[e for e in E if e['k0'] in('trail','sidepath','crossing') and not e['name'] and e['sub']!='crosswalk']
P=np.array([[e['p'].interpolate(q,normalized=True) for q in(.1,.3,.5,.7,.9)] for e in C])
a,b=t.query(P.ravel(),predicate='dwithin',distance=35); hit=collections.defaultdict(lambda:collections.defaultdict(set))
for i,j in zip(a,b): hit[i//5][j].add(i%5)
n=0
for i,e in enumerate(C):
    pts=set().union(*hit[i].values()) if i in hit else set()
    if len(pts)>=3:
        r=roads[max(hit[i],key=lambda j:(len(hit[i][j]),roads[j]['aadt']))]
        e['aadt']=max(roads[j]['aadt'] for j in hit[i] if len(hit[i][j])>=2) if any(len(v)>=2 for v in hit[i].values()) else r['aadt']
        e['truck']=r.get('truck'); e['side']=r['name'] or 'road '+'/'.join(r['refs']); n+=1
pickle.dump(E,open('data/edges2.pkl','wb')); print('beside a counted road',n,'of',len(C))
