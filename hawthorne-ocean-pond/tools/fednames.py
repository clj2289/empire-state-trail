# Names for route edges that OpenStreetMap and FDOT leave unnamed. A name counts only if it is within 25 m at all of 5 points along the edge.
import time,json,pickle,subprocess,sys,urllib.parse as u
from concurrent.futures import ThreadPoolExecutor
sys.argv=['x']; sys.path.insert(0,'scripts'); import route
E=route.E; R=pickle.load(open('data/final.pkl','rb')); WHO={n:k for k in reversed(R) for n,_ in R[k]}
T='https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/8/query'; F='https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_RoadBasic_01/MapServer/0/query'
def get(url,x,y):
    q=dict(geometry=f'{x},{y}',geometryType='esriGeometryPoint',inSR=4326,spatialRel='esriSpatialRelIntersects',distance=25,units='esriSRUnit_Meter',returnGeometry='false',outFields='*',f='json')
    for i in range(5):
        r=subprocess.run(['curl','-sS','-m','15',url+'?'+u.urlencode(q)],capture_output=True,text=True).stdout
        try: return [{k.split('.')[-1].upper():v for k,v in a['attributes'].items()} for a in json.loads(r)['features']]
        except (ValueError,KeyError): time.sleep(1+i)
    raise SystemExit('lookup failed')
def job(n):
    P=[E[n]['g'].interpolate(t,normalized=True) for t in(.1,.3,.5,.7,.9)]
    fs=set.intersection(*[{a['ID'] for a in get(F,p.x,p.y)} for p in P])
    ce=set.intersection(*[{a['NAME'] for a in get(T,p.x,p.y) if a.get('NAME')} for p in P])
    return n,sorted(fs),sorted(ce)
ns=[n for n in WHO if E[n]['k'] in('road','forest') and not E[n]['name'] and not E[n]['refs']]
with ThreadPoolExecutor(8) as x: res=list(x.map(job,ns))
json.dump({str(n):[f,c] for n,f,c in res},open('data/fednames.json','w'))
for n,f,c in res: print(WHO[n],round(E[n]['m']/1609.344,2),[round(v,4) for v in E[n]['g'].coords[0]],f,c)
