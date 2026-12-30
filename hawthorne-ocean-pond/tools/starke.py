# Last step after export.py and stays.py: adds the route that starts at the Best Western in Starke, first in the list.
import json,math,sys
O=sys.argv[1]; R=json.load(open(O+'/data/routes.json')); S=json.load(open(O+'/data/stays.json'))
R=[r for r in R if r['id']!='starke']; F=next(r for r in R if r['id']=='bw229'); h=S['bw229'][0]['p'][0]
D=lambda a,b:math.hypot((a[0]-b[0])*68.9,(a[1]-b[1])*69.17*math.cos(math.radians(a[0])))
L=lambda c:sum(D(a,b) for a,b in zip(c,c[1:]))
d=0;best=None
for i,l in enumerate(F['legs']):
    if abs(d-h['mi'])<2:
        for j,p in enumerate(l['c']):
            q=D(p,(h['y'],h['x']))
            if best is None or q<best[0]: best=(q,i,j)
    d+=l['m']
_,i,j=best; l=F['legs'][i]; legs=F['legs'][i+1:]
if j<len(l['c'])-1: legs=[dict(l,c=l['c'][j:],m=round(l['m']*L(l['c'][j:])/L(l['c']),3))]+legs
off=sum(x['m'] for x in F['legs'])-sum(x['m'] for x in legs)
S['starke']=[dict(g,mi=g['mi']-off,p=[dict(p,mi=p['mi']-off) for p in g['p']]) for g in S['bw229'][1:]]
# Tonight is at the Suwannee Bicycle Association on Bridge Street, so skip the out-and-back into Stephen Foster.
a=next(i for i,x in enumerate(legs) if x['n']=='Foster Barnes Drive')
i,j=a,next(j for j in range(a+1,a+6) if legs[j]['c'][0]==legs[a]['c'][0])
gone=sum(x['m'] for x in legs[i:j]); at=sum(x['m'] for x in legs[:i]); print('spur',[(x['n'],x['m']) for x in legs[i:j]],legs[i-1]['c'][-1],legs[j]['c'][0])
assert legs[i-1]['c'][-1]==legs[j]['c'][0]; legs=legs[:i]+legs[j:]
HQ=(30.3312,-82.75903); d=0   # block estimated from the street number
for x in legs:
    if x['n']=='Bridge Street' and x['m']>.1: hq=d+x['m']*L([x['c'][0],HQ])/L(x['c']); break
    d+=x['m']
G=S['starke']
for g in G[1:]:
    g['mi']-=gone
    for p in g['p']: p['mi']-=gone
for p in G[0]['p']:
    if 'Foster' in p['n']: p['mi']=at; p['off']=.4
G[0]['mi']=hq; G[0]['p'].insert(0,dict(n='Suwannee Bicycle Association HQ',y=HQ[0],x=HQ[1],p='386-243-0115',t='Tonight',s='Bridge Street. Listings give the number as 10561 or 10570, so the pin is approximate.',mi=hq,off=0))
P=[q for k,x in enumerate(legs) for q in (x['c'] if not k else x['c'][1:])]
k=min((k for k,q in enumerate(P) if abs(q[1]-HQ[1])<.0003 and 30.3300<q[0]<30.3355),key=lambda k:D(P[k],HQ)); Q=[list(HQ)]+[q for q in P[k:] if 1]
if D(P[k+1],HQ)<D(P[k],P[k+1]): Q=[list(HQ)]+P[k+1:]
from xml.sax.saxutils import escape
def gpx(f,n,Q,W): open(O+'/'+f,'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="route planner" xmlns="http://www.topografix.com/GPX/1/1">\n'+''.join(f'<wpt lat="{p["y"]}" lon="{p["x"]}"><name>{escape(p["n"])}</name></wpt>\n' for p in W)+f'<trk><name>{n}</name><trkseg>\n'+'\n'.join(f'<trkpt lat="{a}" lon="{b}"/>' for a,b in Q)+'\n</trkseg></trk></gpx>\n')
gpx('starke.gpx','Starke to Southwood',P,[h]+[p for g in G for p in g['p']]); gpx('white-springs.gpx','SBA HQ, White Springs to Southwood',Q,[G[0]['p'][0]]+G[1]['p'])
print('HQ mile',round(hq,2),'tomorrow file',round(L(Q),1),Q[:3])
T=lambda q:round(sum(x['m'] for x in legs if q(x)),1)
R=[r for r in R if r['id']!='bw229']; S.pop('bw229')
print('hotel gap ft',round(best[0]*5280),'cut at',round(off,2),'total',T(lambda x:1),'dirt',T(lambda x:x['s']=='unpaved'),'1k+',T(lambda x:(x['a'] or 0)>=1000),[(g['g'],round(g['mi'],1)) for g in S['starke']],[(x['n'],x['m']) for x in legs[:5]])
json.dump(S,open(O+'/data/stays.json','w'),separators=(',',':'))
open(O+'/data/routes.json','w').write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in [dict(id='starke',legs=legs)]+R)+'\n]\n')
