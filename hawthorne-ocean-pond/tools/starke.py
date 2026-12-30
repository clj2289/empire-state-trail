# Last step after export.py and stays.py: adds the route that starts at the Best Western in Starke, first in the list.
import json,math,sys
O=sys.argv[1]; R=json.load(open(O+'/data/routes.json')); S=json.load(open(O+'/data/stays.json'))
R=[r for r in R if r['id']!='starke']; F=next(r for r in R if r['id']=='fosterbw'); h=S['fosterbw'][0]['p'][0]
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
S['starke']=[dict(g,mi=g['mi']-off,p=[dict(p,mi=p['mi']-off) for p in g['p']]) for g in S['fosterbw'][1:]]
T=lambda q:round(sum(x['m'] for x in legs if q(x)),1)
print('hotel gap ft',round(best[0]*5280),'cut at',round(off,2),'total',T(lambda x:1),'dirt',T(lambda x:x['s']=='unpaved'),'1k+',T(lambda x:(x['a'] or 0)>=1000),[(g['g'],round(g['mi'],1)) for g in S['starke']],[(x['n'],x['m']) for x in legs[:5]])
json.dump(S,open(O+'/data/stays.json','w'),separators=(',',':'))
open(O+'/data/routes.json','w').write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in [dict(id='starke',legs=legs)]+R)+'\n]\n')
