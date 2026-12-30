# Places to stay, grouped by town, with the mile on each route and the straight-line distance off it.
import json,re,sys,numpy as np
O=sys.argv[1]
P={'Starke':[
 ['Best Western Starke',29.9575,-82.1062,'904-964-6744','Hotel','Cleanliness about 8.6 of 10.'],
 ['Holiday Inn Express Starke',29.9276,-82.1222,'904-263-5430','Hotel','Cleanest reviews in Starke: 9.2 to 9.8 of 10, including early 2026.'],
 ['Starke/Gainesville NE KOA',29.9321,-82.1197,'904-964-8484','Tents and cabins','Good reviews. Has laundry.'],
 ['Hampton Lake B&B',29.85,-82.1642,'352-468-2703','B&B','Couldn’t confirm it’s open. Call first.']],
'Branford':[
 ['3 Rivers Run RV Park',29.9532,-82.799,'386-935-6553','Tents and cabins','Right by the trail. Mixed reviews.'],
 ['Ichetucknee Springs Campground',29.9826,-82.7506,'386-497-2285','Tents','Reviewed in April 2026 at $65 a night. Book by phone.']],
'Ocean Pond':[['Ocean Pond Campground',30.23875,-82.43292,'386-752-2577','Tents','The Forest Service page says open.']],
'White Springs':[
 ['Stephen Foster State Park',30.333,-82.7731,'386-397-4331','Tents and cabins','Use the Foster Barnes Drive entrance; the main ranger station is closed. One site said the campground was closing for upgrades from June 2025, so call first.'],
 ['White Springs B&B',30.33,-82.7551,'386-397-4252','B&B','3.9 of 5. Couldn’t confirm it’s open. Call first.']],
'Madison':[
 ['Unity House B&B',30.4667,-83.4135,'850-973-4556','B&B','4.9 of 5. Newest review I found is May 2025, so call first.'],
 ['Best Western Plus Madison',30.3983,-83.3572,'850-973-2020','Hotel','By I-10. Cleanliness 8 to 8.6 of 10. Two reviews mention mold or water damage, so look at the room first.'],
 ['Ragans Family Campground',30.3965,-83.369,'850-973-8269','Tents and cabins','By I-10. No recent reviews found.']],
'Newport and St. Marks':[
 ['Newport Campground',30.1977,-84.1763,'850-745-7780','Tents','County campground. Some sites flood, so ask which are dry.'],
 ['Sweet Magnolia Inn',30.157,-84.2042,'850-925-7670','B&B','In St. Marks. 9.0 of 10, but couldn’t confirm it’s open in 2026. Call first.']],
'Monticello':[
 ['Daffodale House B&B',30.5453,-83.8746,'850-997-1111','B&B','4.9 of 5, with 2026 reviews.'],
 ['1872 Denham Inn',30.5437,-83.8738,'850-933-0456','B&B','4.6 of 5, with 2026 reviews.'],
 ['Super 8 Monticello',30.4744,-83.8914,'850-347-1541','Motel','By I-10. Cleanliness 7.2 of 10, mixed.']]}
G=dict(bw229=['Starke','White Springs','Madison'],foster=['Starke','White Springs','Madison'],fosterbw=['Starke','White Springs','Madison'],low=['Starke','Branford','Madison','Newport and St. Marks'],paved=['Starke','Branford','Madison','Monticello'],pond=['Starke','Ocean Pond','White Springs','Madison','Newport and St. Marks'],pondpaved=['Starke','Ocean Pond','White Springs','Madison','Monticello'])
FIRST=dict(bw229=['Best Western Starke','Best Western Plus Madison'],fosterbw=['Best Western Starke','Best Western Plus Madison'],foster=['Holiday Inn Express Starke','Best Western Plus Madison'])   # the rider's picks lead their town
def where(r,la,lo):
    best=(9e9,0);d=0
    for l in r['legs']:
        c=np.array(l['c'])*[69.,59.8]; a,b=c[:-1],c[1:]; v=b-a; q=(v**2).sum(1); s=np.sqrt(q); T=s.sum() or 1
        t=np.clip((([la*69.,lo*59.8]-a)*v).sum(1)/np.where(q==0,1,q),0,1); k=np.hypot(*((a+v*t[:,None])-[la*69.,lo*59.8]).T); i=k.argmin()
        if k[i]<best[0]-1e-9: best=(k[i],d+(s[:i].sum()+t[i]*s[i])/T*l['m'])
        d+=l['m']
    return round(float(best[1]),1),round(float(best[0]),1)
out={}
for r in json.load(open(f'{O}/data/routes.json')):
    out[r['id']]=[]
    for g in G[r['id']]:
        L=[dict(zip(('n','y','x','p','t','s'),p),**dict(zip(('mi','off'),where(r,p[1],p[2])))) for p in sorted(P[g],key=lambda p:p[0] not in FIRST.get(r['id'],[]))]
        out[r['id']].append(dict(g=g,mi=L[0]['mi'],p=L))
    print(r['id'],[(g['g'],g['mi'],[(p['n'][:14],p['mi'],p['off']) for p in g['p']]) for g in out[r['id']]])
json.dump(out,open(f'{O}/data/stays.json','w'),ensure_ascii=False,separators=(',',':'))
from xml.sax.saxutils import escape
for k,L in out.items():
    f=f'{O}/{k}.gpx'; s=open(f).read(); w=''.join(f'<wpt lat="{p["y"]}" lon="{p["x"]}"><name>{escape(p["n"])}</name><desc>{escape(p["t"]+", "+p["p"])}</desc></wpt>\n' for g in L for p in g['p'])
    s=re.sub(r'<wpt.*?</wpt>\n','',s); open(f,'w').write(s.replace('<trk>',w+'<trk>',1))
