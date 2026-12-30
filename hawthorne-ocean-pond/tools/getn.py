import json,subprocess,urllib.parse as u
from concurrent.futures import ThreadPoolExecutor
def q(i,o,**k):
    p=dict(where='1=1',geometry='-84.4,29.42,-81.62,30.66',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',f='geojson',resultOffset=o,resultRecordCount=1000,**k)
    r=subprocess.run(['curl','-sS','-m','40','https://gis.fdot.gov/arcgis/rest/services/RCI_Layers/FeatureServer/%d/query?'%i+u.urlencode(p)],capture_output=True,text=True).stdout
    return json.loads(r)
def lay(i):
    F=[];o=0
    while 1:
        d=q(i,o); f=d.get('features'); 
        if f is None: print(i,d); break
        F+=f; o+=len(f)
        if len(f)==0 or not(d.get('exceededTransferLimit') or d.get('properties',{}).get('exceededTransferLimit') or len(f)>=1000): break
    json.dump(F,open(f'fdotnames/{i}.json','w')); return i,len(F),F[0]['properties'] if F else None
with ThreadPoolExecutor(4) as x:
    for r in x.map(lay,(2,13,15,20)): print(r)
