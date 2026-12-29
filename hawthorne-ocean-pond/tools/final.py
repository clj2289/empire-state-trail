import sys; sys.path.insert(0,'scripts')
import route
from route import E,adj,pos,near,START,END,GUESS
import heapq,pickle,collections
def traffic(a):
    for lim,k in((300,1.0),(600,1.15),(1000,1.5),(2000,2.4),(3500,4.5),(6000,9),(10000,18)):
        if a<lim: return k
    return 45
route.traffic=traffic; base=route.cost
isPL=lambda e:bool(e['name'] and 'Palatka-Lake Butler' in e['name'])
SR20=lambda e:e['cls']=='cycleway' and not e['name'] and e['g'].coords[0][0]>-82.06 and e['g'].coords[0][1]<29.64
KEEP_LB=True
ALLOW20=False
def cost(e,x):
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
def main():
    global ALLOW20
    s=near(START,('road',));t=near(END)
    pl={v for e in E if isPL(e) for v in(e['u'],e['v'])}
    key_=min(pl,key=lambda i:(pos[i][0]+82.031)**2+(pos[i][1]-29.786)**2); print('Keystone join',pos[key_])
    dep=min({e['u'] for e in E if e['name']=='Depot Avenue Rails-to-Trails Bike Path'},key=lambda i:pos[i][0]*-1)
    six=min({e['u'] for e in E if e['name']=='6th Street Rail-Trail'},key=lambda i:-pos[i][1])
    R={'keystone':via(.6,s,key_,t),'gainesville':via(.6,s,six,t),'direct':via(.6,s,t)}
    ALLOW20=True   # the most-trail route: SR 20 path, then both open pieces of the Palatka-Lake Butler trail
    at=lambda q,x,y:min({v for e in E if q(e) for v in(e['u'],e['v'])},key=lambda i:((pos[i][0]-x)*.866)**2+(pos[i][1]-y)**2)
    e20=at(SR20,-81.8952,29.6262); ham=at(isPL,-82.1375,29.8643); lb=at(isPL,-82.292,29.985); lbw=at(isPL,-82.3444,30.0228)
    A=via(.6,s,e20,ham); R['mosttrail']=A+via(.6,ham,lb,lbw,t); alt=A+via(.6,ham,t)
    print('\n##### ALT without Lake Butler piece'); R['alt']=alt
    for k in R:
        f=lambda q:round(sum(E[n]['m'] for n,_ in R[k] if q(E[n]))/1609.344,1); n=[a for a,_ in R[k]]
        print('STAT',k,'total',f(lambda e:1),'trail',f(lambda e:e['k'] in('trail','sidepath')),'2k+',f(lambda e:(e['aadt'] or 0)>=2000),'5k+',f(lambda e:(e['aadt'] or 0)>=5000),'check',f(lambda e:e['k']=='road' and not e['inv'] and e['acc'] not in('public','bike') and 'National Forest' not in (e['name'] or '')),'repeat',round(sum(E[a]['m'] for a in set(n) if n.count(a)>1)/1609,2))
    R.pop('alt') if KEEP_LB else R.update(mosttrail=R.pop('alt'))
    for k,P in R.items(): print('\n#####',k); route.show(P)
    pickle.dump(R,open('data/final.pkl','wb'))
    print('\nUS90 near Olustee',{(e['name'],e['aadt']) for e in E if 'Highway 90' in (e['name'] or '') and -82.435<e['g'].coords[0][0]<-82.405})
main()
