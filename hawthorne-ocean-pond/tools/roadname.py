# Names as they read on signs: "Tram Road (CR 259)", "SR 16", "NW Falling Creek Road (CR 131)".
import json,pickle,re,collections
F=pickle.load(open('data/fdotnames.pkl','rb'))
DIR={'Northwest':'NW','Northeast':'NE','Southwest':'SW','Southeast':'SE'}
NUM=re.compile(r'^(?:(?:North|South|East|West|NW|NE|SW|SE) )?(?:County Road|C R|CR|State Road|State Highway|US Highway|Highway) (\d+[A-Z]?)$')
JUNK={'Backwoods Trail','Florida Georgia Parkway','National Forest Road'}   # not what FDOT or the signs call these numbered roads
FED={int(k):v for k,v in json.load(open('data/fednames.json')).items()}   # Forest Service numbers, Census names
def fed(n):
    f,c=FED.get(n,([],[]))
    if f: return 'Forest Road '+f[0]
    if 'NE Rutherford Rd' in c: return 'NE Rutherford Road'   # Census also lists it as county road 415
    if len(c)==1:
        for a,b in((' Rd',' Road'),(' Trl',' Trail'),(' Ave E',' Avenue East')): c=[re.sub(a+'$',b,c[0])]
        return c[0]
    return ''
def kind(n,num):
    d=F.get(n,{})
    for k in('US','SR','CR'):
        if num in d.get(k,[]): return k
    for s in d.get('NAME',[]):
        m=re.search(r'\b(US|SR|CR)[- ]%s\b'%num,s)
        if m: return m[1]
def build(E,ns):
    vote=collections.defaultdict(collections.Counter)
    for n in ns:
        for r in E[n]['refs']:
            k=kind(n,r)
            if k: vote[E[n]['name'],r][k]+=1; vote[r][k]+=1
    out={}
    for n in ns:
        e=E[n]; nm=e['name'] or ('' if e['refs'] else fed(n))
        for a,b in DIR.items(): nm=re.sub(rf'^{a} |\b {a}$',lambda m:m[0].replace(a,b),nm)
        nm=re.sub(r'^((?:NW|NE|SW|SE) )(\d+)(?= )',lambda m:m[1]+m[2]+('th' if m[2][-2:-1]=='1' else {'1':'st','2':'nd','3':'rd'}.get(m[2][-1],'th')) if m[2]!='1' else m[0],nm)
        nm=nm.replace('Chruch','Church').replace('16Oth','160th').replace('Drifton-Aucilla','Aucilla Highway')
        m=re.search(r'(?:National Forest Road |NFR ?|^)(\d{3})$',nm)
        if m: nm='Forest Road '+m[1]
        # Forest Service numbers this one 215; other maps say 216. The road OSM calls just "Forest Road" is FR 209.
        nm={'Forest Road 216':'Forest Road 215/216','Forest Road':'Forest Road 209'}.get(nm,nm)
        m=NUM.match(nm); refs=list(e['refs']) or ([m[1]] if m else [])
        if len(refs)>1: refs=[r for r in refs if kind(n,r)][-1:] or refs[:1]
        des=''
        if refs:
            r=refs[0]; k=kind(n,r) or (vote[e['name'],r].most_common(1) or vote[r].most_common(1) or [('CR',0)])[0][0]; des=f'{k} {r}'
        if m or nm in JUNK: nm='' if des else nm
        out[n]=(f'{nm} ({des})' if nm and des else des or nm,des)
    return out
