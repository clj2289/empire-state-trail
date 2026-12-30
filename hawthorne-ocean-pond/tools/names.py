# Road number (US/SR/CR) and local name for every edge on a route, matched to FDOT's own road layers.
import json,pickle,re,sys,shapely,collections
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
sys.argv=['x']; sys.path.insert(0,'scripts'); import route
E=route.E; R=pickle.load(open('data/final.pkl','rb'))
ns=sorted({n for P in R.values() for n,_ in P if E[n]['k'] in('road','forest','sidepath','side')})
T=Transformer.from_crs(4326,3086,always_xy=True).transform
L=[]
for i,k in((20,'US'),(15,'SR'),(2,'CR'),(13,'NAME')):
    for f in json.load(open(f'fdotnames/{i}.json')):
        if f['geometry']: L.append((k,(f['properties'].get('ROUTENUM') or f['properties'].get('NAME') or '').strip(),transform(T,shape(f['geometry']))))
tr=shapely.STRtree([x[2] for x in L]); out={}
for n in ns:
    g=transform(T,E[n]['g']); b=g.buffer(22); h=collections.defaultdict(list)
    for j in tr.query(b):
        if g.intersection(L[j][2].buffer(22)).length>.7*g.length and L[j][2].intersection(b).length>.5*min(g.length,L[j][2].length): h[L[j][0]].append(L[j][1])
    out[n]={k:sorted(set(v)) for k,v in h.items()}
pickle.dump(out,open('data/fdotnames.pkl','wb'))
d=collections.defaultdict(float); fos={n for n,_ in R['foster']}
for n in ns: d[(E[n]['name'] or '-','/'.join(E[n]['refs']) or '-',json.dumps(out[n]),n in fos)]+=E[n]['m']/1609.344
for k,v in sorted(d.items(),key=str):
    if v>.04 and(k[1]!='-' or k[0]=='-' or 'US' in k[2] or 'SR' in k[2] or 'CR' in k[2]): print(*k,round(v,2),sep=' | ')
