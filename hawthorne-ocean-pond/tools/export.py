import collections,json,pickle,shapely,numpy as np,pyarrow.parquet as pq,sys
from shapely.geometry import shape,box
from pyproj import Transformer
O=sys.argv[1]
E=pickle.load(open('data/edges2.pkl','rb'))
for e in E:   # same Tram Road name fix as route.py
    if e['name']=='Rose Road' and '259' in e['refs'] and e['g'].coords[0][0]<-84.14: e['name']='Tram Road'
# 
import importlib.util
sys.argv=['x']; sys.path.insert(0,'scripts'); import route
for a,b in zip(E,route.E): a['k']=b['k']
R=pickle.load(open('data/final.pkl','rb'))
rnd=lambda c:[[round(y,5),round(x,5)] for x,y in c]
B=box(-84.4,29.42,-81.62,30.66); DIRT=pickle.load(open('data/dirt.pkl','rb'))
def dump(n,rows):
    with open(f'{O}/data/{n}.json','w') as f: f.write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rows)+'\n]\n')
    import os; print(n,len(rows),os.path.getsize(f'{O}/data/{n}.json')//1024,'KB')
# FDOT flags these as rail projects (RAIL_PROJ=Y); Waldo Road Greenway is also on an old rail bed.
RAIL={'Gainesville-Hawthorne State Trail':'Gainesville–Hawthorne State Trail','Downtown Connector Rail-Trail':'Downtown Connector','6th Street Rail-Trail':'6th Street Rail Trail','Depot Avenue Rails-to-Trails Bike Path':'Depot Avenue Trail','Waldo Road Greenway':'Waldo Road Greenway','Palatka-Lake Butler State Trail':'Palatka–Lake Butler State Trail','Tallahassee-Saint Marks Historic Railroad State Trail':'Tallahassee–St. Marks Trail','Jacksonville-Baldwin Trail':'Jacksonville–Baldwin Rail Trail','Suwannee River Greenway at Branford':'Suwannee River Greenway'}
SR20=lambda e:e['cls']=='cycleway' and not e['name'] and e['g'].coords[0][0]<-81.86 and e['g'].coords[0][0]>-82.06 and e['g'].coords[0][1]<29.64
# routes -> legs
EST=dict(residential=100,living_street=50,unclassified=150,tertiary=400,secondary=1000,primary=8000,trunk=15000)   # same guesses as final.py
import roadname,re; RN=roadname.build(E,sorted({n for P in R.values() for n,_ in P if E[n]['k'] in('road','forest')}))
SUR=dict(paved='paved',unpaved='unpaved',dirt='unpaved',gravel='unpaved')
out=[]
for rid,P in R.items():
    legs=[]
    for n,d in P:
        e=E[n]; c=rnd(e['g'].coords)[::d]
        nm=('Sidewalk beside '+e['side'] if e['k']=='side' and e['side'] else 'Palatka to Hawthorne path (SR 20)' if SR20(e) else RN[n][0] if n in RN else e['name']) or ({'trail':'Bike path','sidepath':'Roadside bike path','crossing':'Crossing','forest':'Unnamed forest road'}.get(e['k'],'Unnamed road'))
        pub='trail' if e['k'] in('trail','sidepath','crossing') else 'fdot' if e['inv'] else 'forest' if e['k']=='forest' or 'National Forest' in nm else 'tagged' if e['acc'] in('public','bike') else 'check'
        s='paved' if e['k'] in('trail','sidepath') else 'unpaved' if n in DIRT else SUR.get(e['surf'],'unknown')
        k=dict(n=nm,d=RN[n][1] if n in RN else '',k=e['k'],r=int(e['name'] in RAIL and e['k']=='trail'),a=e['aadt'],t=e.get('truck'),e=0 if e['k'] in('trail','crossing') else 20 if e['k']!='road' else EST.get(e['cls'],100),pub=pub,s=s)
        if legs and all(legs[-1][x]==k[x] for x in k): legs[-1]['m']+=e['m']; legs[-1]['c']+=c[1:]
        else: legs.append(dict(k,m=e['m'],c=c))
    for l in legs: l['m']=round(l['m']/1609.344,3)
    out.append(dict(id=rid,legs=legs))
    f=lambda q:round(sum(l['m'] for l in legs if q(l)),1)
    print(rid,'rail',f(lambda l:l['r']))
    # gap check
    gap=max(abs(a['c'][-1][0]-b['c'][0][0])+abs(a['c'][-1][1]-b['c'][0][1]) for a,b in zip(legs,legs[1:]))
    print(rid,'total',f(lambda l:1),'trail',f(lambda l:l['k'] in('trail','sidepath')),'uncounted road',f(lambda l:l['k'] in('road','forest') and l['a'] is None),'<1000',f(lambda l:l['a'] is not None and l['a']<1000),'1000-2000',f(lambda l:l['a'] and 1000<=l['a']<2000),'500-999',f(lambda l:l['a'] and 500<=l['a']<1000),'>=1000',f(lambda l:l['a'] and l['a']>=1000),'>=2000',f(lambda l:l['a'] and l['a']>=2000),'>=5000',f(lambda l:l['a'] and l['a']>=5000),'check-private',f(lambda l:l['pub']=='check'),'surf?',f(lambda l:l['s']=='unknown'),'unpaved',f(lambda l:l['s']=='unpaved'),'gap',gap,'private-tagged',sum(E[n]['acc']=='private' for n,_ in P))
    pts=[(q[1],q[0]) for l in legs for q in l['c']]
    names={'bw229':'Starke by CR 229','foster':'Rodman to Southwood, Holiday Inn Express in Starke','fosterbw':'Rodman to Southwood, Best Western in Starke','low':'Rodman to Southwood, lowest traffic','paved':'Rodman to Southwood, mostly paved','pond':'Rodman to Southwood by Ocean Pond, lowest traffic','pondpaved':'Rodman to Southwood by Ocean Pond, mostly paved'}
    open(f'{O}/{rid}.gpx','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="route planner" xmlns="http://www.topografix.com/GPX/1/1"><trk><name>%s</name><trkseg>\n'%names[rid]+'\n'.join(f'<trkpt lat="{y}" lon="{x}"/>' for x,y in pts)+'\n</trkseg></trk></gpx>\n')
dump('routes',out)
# aadt
wide=shapely.union_all([shapely.LineString([(q[1],q[0]) for l in r['legs'] for q in l['c']]).simplify(.003).buffer(.17) for r in out]); shapely.prepare(wide)
A=[]
W2=collections.defaultdict(list)   # FDOT roadway id -> (start, end, number or name), numbers first
for i,pre in((20,'US'),(15,'SR'),(2,'CR'),(13,'')):
    for f in json.load(open(f'fdotnames/{i}.json')):
        p=f['properties']; W2[p['ROADWAY']].append((p['BEGIN_POST'],p['END_POST'],f"{pre} {p['ROUTENUM']}" if pre else re.sub(r'\b(US|SR|CR)-',r'\1 ',p['NAME'].strip())))
def tidy(n):   # FDOT writes local names in capitals and lists ramps as roads
    if re.search(r' TO | FRM | FROM |RAMP',n): return ''
    return re.sub(r"[A-Z][A-Z']+",lambda m:m[0] if m[0] in('US','SR','CR','NW','NE','SW','SE') else m[0].capitalize(),n)
def rdname(p):
    b=[(min(e,p['END_POST'])-max(s,p['BEGIN_POST']),n) for s,e,n in W2[p['ROADWAY']]]
    for d,n in b:
        if d>.5*(p['END_POST']-p['BEGIN_POST']): return {'SR 8':'I-10','SR 93':'I-75'}.get(n) or tidy(n)
    return ''
for f in json.load(open('fdot/aadt_2025_florida.geojson'))['features']:
    if not f['geometry']: continue
    g=shape(f['geometry'])
    if not wide.intersects(g): continue
    p=f['properties']; g=g.simplify(.00006)
    for q in getattr(g,'geoms',[g]): A.append(dict(a=p['AADT'],n=rdname(p),t=p['TFCTR'],r=p['ROADWAY'],s=p['COSITE'],f=(p['DESC_FRM'] or '').strip(),o=(p['DESC_TO'] or '').strip(),c=rnd(q.coords)))
dump('aadt',A)
near=shapely.union_all([shapely.LineString([(q[1],q[0]) for l in r['legs'] for q in l['c']]).simplify(.0005).buffer(.018) for r in out]); shapely.prepare(near)
def grp(q,tol=.00006):
    L=np.array([e['g'] for e in E if q(e)]); L=L[shapely.intersects(near,L)]
    m=shapely.line_merge(shapely.union_all(L)); return [rnd(x.simplify(tol).coords) for x in getattr(m,'geoms',[m])]
dump('uncounted',grp(lambda e:e['k']=='road' and e['aadt'] is None))
dump('private',grp(lambda e:e['acc']=='private' and e['cls'] in('residential','service','track','unclassified','tertiary','secondary') and e['sub'] not in('driveway','parking_aisle') and e['m']>60))
def merged(L,tol=.00005):
    m=shapely.line_merge(shapely.union_all(L)); return [rnd(x.simplify(tol).coords) for x in getattr(m,'geoms',[m])]
dump('trails',merged([e['g'] for e in E if e['k']=='trail' and e['name'] and e['name'] not in RAIL and wide.intersects(e['g'])]))
RT=[]
for raw,nice in RAIL.items():
    L=[e for e in E if e['name']==raw and e['k']=='trail']; print(nice,round(sum(e['m'] for e in L)/1609,1),'mi')
    RT+=[dict(n=nice,r=1,c=c) for c in merged([e['g'] for e in L])]
RT+=[dict(n='Palatka to Hawthorne path (SR 20)',r=0,c=c) for c in merged([e['g'] for e in E if SR20(e)])]
dump('named-trails',RT)
def poly(g,tol): 
    g=g.simplify(tol); return [rnd(p.exterior.coords) for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>4e-6]
W=[]
for r in pq.read_table('data/water.parquet',columns=['names','geometry']).to_pylist():
    g=shapely.from_wkb(r['geometry'])
    if g.geom_type in('Polygon','MultiPolygon') and g.area>1.2e-4 and wide.intersects(g): W.append(dict(n=(r['names'] or {}).get('primary'),c=poly(g,.0004)))
dump('water',W); dump('forest',poly(route.NF.intersection(box(-82.75,30.0,-82.2,30.42)),.0008))
P=[]
for r in pq.read_table('data/division.parquet').to_pylist():
    g=shapely.from_wkb(r['geometry'])
    if r['subtype'] in('locality',) and B.contains(g): P.append((r['population'] or 0,r['names']['primary'],r['class'],round(g.y,4),round(g.x,4)))
print(sorted(P,reverse=True))
