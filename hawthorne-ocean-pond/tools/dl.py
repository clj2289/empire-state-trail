import json,urllib.request,urllib.parse,sys,time
from concurrent.futures import ThreadPoolExecutor
M='https://gis.fdot.gov/arcgis/rest/services/FTO/fto_PROD/MapServer/'; A='https://services1.arcgis.com/O1JpcwDW8sjYuddV/arcgis/rest/services/'
BB=dict(geometry='-84.42,29.35,-81.55,30.70',geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects')
def q(u,p):
    for k in range(4):
        try:
            d=json.load(urllib.request.urlopen(u+'/query?'+urllib.parse.urlencode(p),timeout=60))
            if 'error' in d: raise Exception(d['error'])
            return d
        except Exception as e: err=e; time.sleep(2*(k+1))
    raise err
def get(name,u,where,bb,oid='OBJECTID'):
    base=dict(where=where,**(BB if bb else {}))
    n=q(u,dict(base,returnCountOnly='true',f='json'))['count']
    out=[]; page=1000
    def one(o): return q(u,dict(base,outFields='*',outSR=4326,orderByFields=oid,resultOffset=o,resultRecordCount=page,geometryPrecision=6,f='geojson'))['features']
    with ThreadPoolExecutor(3) as ex:
        for f in ex.map(one,range(0,n,page)): out+=f
    json.dump(dict(type='FeatureCollection',features=out),open(f'fdot/{name}.geojson','w')); print(name,'expected',n,'got',len(out),'unique',len({json.dumps(x['properties'].get(oid) or x.get('id')) for x in out}),flush=True)
J=[('aadt_2025_florida',M+'7','YEAR_=2025',0),('trucks_2025',M+'8','YEAR_=2025',1),('local_roads',M+'9','1=1',1),('count_sites',M+'5','1=1',1),
 ('trails_existing',A+'EXISTING_TRAILS/FeatureServer/0','1=1',1),('trails_multiuse',A+'ExistingTrails_BicycleMultiUse/FeatureServer/0','1=1',1),('county_roads',A+'County_Roads_TDA/FeatureServer/0','1=1',1,'FID'),('d2_trails',A+'D2_Trail_Alignment/FeatureServer/0','1=1',1,'FID')]
for j in J:
    if len(sys.argv)>1 and j[0] not in sys.argv[1:]: continue
    try: get(*j)
    except Exception as e: print(j[0],'FAIL',e)
