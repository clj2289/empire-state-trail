import pickle,heapq,json,sys,collections,shapely,pyarrow.parquet as pq
E=pickle.load(open('data/edges2.pkl','rb'))
for e in E:   # OpenStreetMap calls 5 miles of Tram Road (County Road 259) near Southwood "Rose Road"
    if e['name']=='Rose Road' and '259' in e['refs'] and e['g'].coords[0][0]<-84.14: e['name']='Tram Road'

START=(-82.087,29.5919); END=(-82.43292,30.23875)
NF=[shapely.from_wkb(r['geometry']) for r in pq.read_table('data/land_use.parquet',columns=['names','geometry']).to_pylist() if ((r['names'] or {}).get('primary') or '') in('Osceola National Forest','Olustee Experimental Forest')]
NF=shapely.union_all(NF); shapely.prepare(NF)
def traffic(a):
    for lim,k in((500,1.05),(1000,1.2),(2000,1.6),(3500,2.4),(6000,4.2),(10000,7),(18000,11)):
        if a<lim: return k
    return 16
GUESS=dict(tertiary=900,secondary=3000,primary=8000,trunk=15000,unclassified=150,residential=100,living_street=50,service=50,track=10)
def kind(e):
    if e.get('side') and e['acc'] not in('private','nobike','restricted') and e['cls'] not in('steps','bridleway'): return 'side' if (e['cls'] in('cycleway','path') or e['acc']=='bike') else ('crossing' if e['m']<15 else None)
    if not e['name'] and e['cls']=='footway' and e['sub']=='sidewalk' and e['acc']=='bike': return 'side'
    c,a=e['cls'],e['acc']
    if a in('private','nobike','restricted') or c in('motorway','steps','bridleway','unknown'): return None
    if e['sub'] in('driveway','parking_aisle','drive_through','alley'): return None
    if c=='cycleway': return 'trail'
    if c in('footway','path','pedestrian'):
        if a=='bike': return 'trail' if c=='path' else 'sidepath'
        return 'crossing' if e['sub']=='crosswalk' or (c=='footway' and e['m']<40) else None
    if c=='track' or c=='service':
        nf=NF.contains(e['g'].interpolate(.5,normalized=True))
        return 'forest' if nf else 'unverified'
    return 'road'
def cost(e,mode):
    k=e['k']; m=e['m']; un=e['surf'] in('unpaved','dirt','gravel'); rough=1
    if k=='trail': base=.6
    elif k=='sidepath': base=1.3
    elif k=='crossing': base=2
    elif k=='forest': base=1.6; un=e['surf']!='paved' 
    elif k=='unverified': base=12
    else:
        a=e['aadt'] if e['aadt'] is not None else GUESS.get(e['cls'],100); base=traffic(a)
        if e['aadt'] is None and e['cls'] in('residential','unclassified') and e['surf'] is None: rough=1.6 if mode=='paved' else 1.05
    if un: rough=3.5 if mode=='paved' else 1.15
    return m*base*rough
for e in E: e['k']=kind(e)
adj=collections.defaultdict(list)
for n,e in enumerate(E):
    if e['k']:
        adj[e['u']].append((e['v'],n,1))
        if e['back'] or e['k'] in('trail','sidepath','crossing','side'): adj[e['v']].append((e['u'],n,-1))
pos={}
for e in E:
    if e['k']: c=e['g'].coords; pos[e['u']]=c[0]; pos[e['v']]=c[-1]
def near(p,ok=('trail','road','forest')):
    s={x for e in E if e['k'] in ok for x in(e['u'],e['v'])}
    return min(s,key=lambda i:((pos[i][0]-p[0])*.866)**2+(pos[i][1]-p[1])**2)
def dij(s,t,mode,mult={}):
    D={s:0};B={};Q=[(0,s)];done=set()
    while Q:
        d,u=heapq.heappop(Q)
        if u in done: continue
        done.add(u)
        if u==t: break
        for v,n,dr in adj[u]:
            x=d+cost(E[n],mode)*mult.get(n,1)
            if x<D.get(v,1e18): D[v]=x;B[v]=(u,n,dr);heapq.heappush(Q,(x,v))
    P=[];u=t
    while u!=s:
        if u not in B: return None
        p,n,dr=B[u];P.append((n,dr));u=p
    return P[::-1]
def show(P):
    out=[]
    for n,d in P:
        e=E[n]; key=(e['name'] or '(unnamed)',e['cls'],e['aadt'],e['acc'],e['surf'],e['k'])
        if out and out[-1][0]==key: out[-1][1]+=e['m']
        else: out.append([key,e['m'],pos[e['u'] if d>0 else e['v']]])
    T=sum(e[1] for e in out); print('TOTAL mi',round(T/1609,1), {k:round(sum(E[n]['m'] for n,_ in P if E[n]['k']==k)/1609,1) for k in('trail','sidepath','road','forest','unverified','crossing')})
    for k,m,p in out:
        if m>60: print(f'{m/1609:5.2f}',*k,[round(x,4) for x in p])
if __name__=='__main__':
    s=near(START,('trail',));t=near(END); print('start',pos[s],'end',pos[t])
    R={}
    for mode in sys.argv[1:] or('paved','any'):
        P=dij(s,t,mode); print('=====',mode); R[mode]=P; show(P)
    pickle.dump(R,open('data/routes.pkl','wb'))
