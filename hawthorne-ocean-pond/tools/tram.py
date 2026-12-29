import sys; sys.path.insert(0,'scripts')
import route
from route import E,adj,pos,near,START,END,GUESS
import heapq,pickle,collections
H=5.; NOHWY=False   # NOHWY: treat 5,000+ roads as nearly off limits
def traffic(a):   # quieter is better below 1,000; above it, a steep penalty that grows gently with traffic
    for lim,k in((300,1.0),(600,1.15),(1000,1.35)):
        if a<lim: return k
    return 1.35+H*(a/1000)**.6 if a<5000 or not NOHWY else 2*H*a/1000
route.traffic=traffic; base=route.cost
isPL=lambda e:bool(e['name'] and 'Palatka-Lake Butler' in e['name'])
SR20=lambda e:e['cls']=='cycleway' and not e['name'] and e['g'].coords[0][0]>-82.06 and e['g'].coords[0][1]<29.64
KEEP_LB=True
ALLOW20=True
import shapely,pyarrow.parquet as pq
ONF=shapely.union_all([shapely.from_wkb(q['geometry']) for q in pq.read_table('data/land_use.parquet',columns=['names','geometry']).to_pylist() if ((q['names'] or {}).get('primary') or '')=='Ocala National Forest']); shapely.prepare(ONF)
RODMAN=(-81.8003,29.5204); INTER=(-81.8925,29.6240)
def ocala(e):   # rider's request: Ocala National Forest dirt roads are wet, so only paved or counted roads there
    return e['aadt'] is None and e['surf']!='paved' and ONF.intersects(e['g'])
def avoid(e):   # rider's request: no County Road 229 south of Raiford
    return ('229' in e['refs'] or 'County Road 229' in (e['name'] or '')) and e['g'].centroid.y<30.0635
def cost(e,x):
    if avoid(e) or ocala(e): return None
    if e['k']=='unverified' or (SR20(e) and not ALLOW20): return None
    c=base(e,'any')
    if e['k']=='road' and not e['inv'] and e['acc']!='bike' and not e['name']: c*=1.8   # unnamed, uncounted: least sure it's public
    return c+x*e['m']
def key(e): return e['name'] or ('r:'+','.join(e['refs']) if e['refs'] else e['cls'])
def dij(s,t,x,turn=130):
    C={};D={};B={};Q=[(0,0,s,None)];c=0;done=set()
    while Q:
        d,_,u,k=heapq.heappop(Q); st=(u,k)
        if st in done: continue
        done.add(st)
        if u==t: break
        for v,n,dr in adj[u]:
            if n not in C: C[n]=cost(E[n],x)
            if C[n] is None: continue
            k2=key(E[n]); y=d+C[n]+(turn if k is not None and k2!=k else 0); s2=(v,k2)
            if y<D.get(s2,1e18): D[s2]=y;B[s2]=(st,n,dr);c+=1;heapq.heappush(Q,(y,c,v,k2))
    P=[]
    while st in B: st,n,dr=B[st]; P.append((n,dr))
    return P[::-1]
def via(x,*pts):
    out=[]
    for a,b in zip(pts,pts[1:]): out+=dij(a,b,x)
    return out
GH=lambda e:e['name']=='Gainesville-Hawthorne State Trail'
def stat(k,P):
    f=lambda q:round(sum(E[n]['m'] for n,_ in P if q(E[n]))/1609.344,1); a=lambda e:e['aadt'] or 0; n=[x for x,_ in P]
    print(k,'H',H,'tot',f(lambda e:1),'trail',f(lambda e:e['k']=='trail'),'1000+',f(lambda e:a(e)>=1000),'2k+',f(lambda e:a(e)>=2000),'5k+',f(lambda e:a(e)>=5000),'uncounted',f(lambda e:e['k']!='trail' and not a(e)),'check',f(lambda e:e['k']=='road' and not e['inv'] and e['acc'] not in('public','bike') and 'National Forest' not in (e['name'] or '')),'side',f(lambda e:e['k']=='side'),'REPEAT',round(sum(E[x]['m'] for x in set(n) if n.count(x)>1)/1609,1),flush=True)

STOPS=dict(rodman=RODMAN,inter=INTER,starke=(-82.1221,29.9276),alachua=(-82.5105,29.8005),highsprings=(-82.599,29.8355),highsprcg=(-82.549,29.875),lakecity=(-82.6373,30.191),ftwhite=(-82.7985,29.9533),mayo=(-83.1816,30.0536),liveoak=(-82.9797,30.3044),dowling=(-83.2412,30.2478),madison=(-83.4135,30.4667),greenville=(-83.6301,30.469),perry=(-83.5869,30.1013),lamont=(-83.8901,30.4735),whitesprings=(-82.758,30.328),suwsp=(-83.1689,30.3785),southwood=(-84.2185,30.3895))
_b=base; DM=4.   # wet season: keep off dirt, including forest roads with no surface listed
_OS={id(e) for e in E if e['k'] and e['aadt'] is None and e['surf'] is None and (e['k']=='forest' or route.NF.contains(e['g'].interpolate(.5,normalized=True)))}
def dirt(e): return e['k'] in('road','forest') and (e['surf'] in('unpaved','dirt','gravel') or id(e) in _OS)
def base(e,m):
    c=_b(e,m)
    if dirt(e): c*=DM   # wet season: a bit less keen on dirt
    return c
def many(s,T,x=.5,turn=130):
    C={};D={};B={};Q=[(0,0,s,None)];c=0;done=set();T=set(T);got={}
    while Q and T:
        d,_,u,k=heapq.heappop(Q); st=(u,k)
        if st in done: continue
        done.add(st)
        if u in T: T.discard(u); got[u]=st
        for v,n,dr in adj[u]:
            if n not in C: C[n]=cost(E[n],x)
            if C[n] is None: continue
            k2=key(E[n]); y=d+C[n]+(turn if k is not None and k2!=k else 0); s2=(v,k2)
            if y<D.get(s2,1e18): D[s2]=y;B[s2]=(st,n,dr);c+=1;heapq.heappush(Q,(y,c,v,k2))
    R={}
    for t,st in got.items():
        P=[];z=D.get(st,0)
        while st in B: st,n,dr=B[st]; P.append((n,dr))
        R[t]=(z,P[::-1])
    return R
def summ(P):
    f=lambda q:round(sum(E[n]['m'] for n,_ in P if q(E[n]))/1609.344,1); a=lambda e:e['aadt'] or 0
    return dict(mi=f(lambda e:1),trail=f(lambda e:e['k']=='trail'),k1=f(lambda e:a(e)>=1000),k2=f(lambda e:a(e)>=2000),k5=f(lambda e:a(e)>=5000),unc=f(lambda e:e['k']!='trail' and not a(e)),chk=f(lambda e:e['k']=='road' and not e['inv'] and e['acc'] not in('public','bike')),dirt=f(dirt))

K=300.; LEGS=[('rodman','southwood')]; KS=(1500.,600.,250.,100.)
# Uncounted roads: assumed cars a day by class. FDOT counts the busier ones, so its own numbers run far too high for these.
import numpy as np
_q=collections.defaultdict(list)
for e in E:
    if e['aadt'] is not None and e['k']=='road': _q[e['cls']].append(e['aadt'])
EST=dict(residential=100.,living_street=50.,unclassified=150.,tertiary=400.,secondary=1000.,primary=8000.,trunk=15000.)
def cars(e): return 0. if e['k'] in('trail','crossing') else e['aadt'] if e['aadt'] is not None else EST.get(e['cls'],0) if e['k']=='road' else 20.
route.GUESS.clear(); route.GUESS.update(EST)
def traffic(a): return 1+a/K     # cost grows in proportion to cars passed
route.traffic=traffic
def expo(P):
    q=summ(P); t=sum(cars(E[n])*E[n]['m'] for n,_ in P)/1609.344; mx=collections.Counter()
    for n,_ in P: mx[E[n]['aadt'] or 0]+=E[n]['m']/1609.344
    return dict(avg=round(t/q['mi']),total=round(t),top=max(a for a,m in mx.items() if m>.1),counted=round(sum((E[n]['aadt'] or 0)*E[n]['m'] for n,_ in P if E[n]['k']!='trail')/1609.344),**q)
WANT=('pond','pondpaved'); OUT='data/pond.pkl'
if __name__=='__main__':
    import multiprocessing as mp
    ST=dict(STOPS,starke=(-82.1062,29.9575),koa=(-82.1197,29.9321),blanche=(-82.6373,30.191),lc75=(-82.6864,30.1818),monti=(-83.8746,30.5453),mad10=(-83.3572,30.3983))
    ok={x for e in E if e['k']=='road' for x in(e['u'],e['v'])}
    N={k:min(ok,key=lambda i:((pos[i][0]-p[0])*.866)**2+(pos[i][1]-p[1])**2) for k,p in ST.items()}
    N['op']=near(END); N['sf']=near((-82.7731,30.3330))   # Stephen Foster campground
    # K: cars that cost as much as riding a mile again; DM: dirt penalty
    K0,D0=15.,4.
    X=dict(starke=(-82.1062,29.9575),koa=(-82.1197,29.9321),waldo=(-82.1685,29.8133),sf=(-82.7731,30.3330),unity=(-83.4135,30.4667),newport=(-84.1763,30.1977),monti=(-83.8746,30.5453),ella=(-83.1714,30.3803),cabins=(-83.2202,30.4453),sos=(-82.9444,30.3941),hie=(-82.9639,30.3274))
    for k,c in X.items(): N[k]=near(c)
    TR={n for n,e in enumerate(E) if e['name']=='Tram Road' and e['k']=='road' and -84.6<e['g'].coords[0][0]<-83.9}
    for u in list(adj): 
        if pos[u][0]>-83.33: adj[u]=[]   # nothing east of Madison is needed here
    te=max((x for n in TR for x in(E[n]['u'],E[n]['v'])),key=lambda q:pos[q][0]); N['tram']=te; print('tram east end',pos[te],flush=True)
    A=[('unity',('tram',),15.,12.),('tram',('southwood',),15.,30.)]
    PT={}
    def go(t):
        global K,DM
        a,bs,K,DM=t
        if a=='tram':
            for n in TR: E[n]=dict(E[n],aadt=1)   # discount, so it stays on Tram Road
        r=many(N[a],[N[b] for b in bs]); return {(a,b,K,DM):r[N[b]][1] for b in bs}
    with mp.get_context('fork').Pool(4) as p:
        for q in p.imap_unordered(go,A):
            for k,P in q.items(): PT[k]=P; v=expo(P); print(k,{x:v[x] for x in('mi','avg','total','trail','k1','k2','k5','dirt')},flush=True)
    pickle.dump(PT,open('data/tram.pkl','wb')); 
    for k,P in PT.items():
        o=collections.Counter();u=collections.Counter()
        for n,_ in P:
            e=E[n];m=e['m']/1609.344
            if (e['aadt'] or 0)>=1000:o[key(e),e['aadt']]+=m
            if dirt(e):u[key(e)]+=m
        print(k,'BUSY',[(a,round(b,1)) for a,b in o.most_common(7)],'DIRT',[(a,round(b,1)) for a,b in u.most_common(6)],'unk surf',round(sum(E[n]['m'] for n,_ in P if E[n]['surf'] is None and not dirt(E[n]))/1609,1))
    print('DONE')
