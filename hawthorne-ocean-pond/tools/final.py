import sys; sys.path.insert(0,'scripts')
import route
from route import E,adj,pos,near,START,END,GUESS
import heapq,pickle,collections
H=5.
def traffic(a):   # quieter is better below 1,000; above it, a steep penalty that grows gently with traffic
    for lim,k in((300,1.0),(600,1.15),(1000,1.35)):
        if a<lim: return k
    return 1.35+H*(a/1000)**.6
route.traffic=traffic; base=route.cost
isPL=lambda e:bool(e['name'] and 'Palatka-Lake Butler' in e['name'])
SR20=lambda e:e['cls']=='cycleway' and not e['name'] and e['g'].coords[0][0]>-82.06 and e['g'].coords[0][1]<29.64
KEEP_LB=True
ALLOW20=True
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
GH=lambda e:e['name']=='Gainesville-Hawthorne State Trail'
def stat(k,P):
    f=lambda q:round(sum(E[n]['m'] for n,_ in P if q(E[n]))/1609.344,1); a=lambda e:e['aadt'] or 0; n=[x for x,_ in P]
    print(k,'H',H,'tot',f(lambda e:1),'trail',f(lambda e:e['k']=='trail'),'1000+',f(lambda e:a(e)>=1000),'2k+',f(lambda e:a(e)>=2000),'5k+',f(lambda e:a(e)>=5000),'uncounted',f(lambda e:e['k']!='trail' and not a(e)),'check',f(lambda e:e['k']=='road' and not e['inv'] and e['acc'] not in('public','bike') and 'National Forest' not in (e['name'] or '')),'side',f(lambda e:e['k']=='side'),'REPEAT',round(sum(E[x]['m'] for x in set(n) if n.count(x)>1)/1609,1),flush=True)
def main():
    s=near(START,('road',));t=near(END)
    at=lambda q,x,y:min({v for e in E if q(e) for v in(e['u'],e['v'])},key=lambda i:((pos[i][0]-x)*.866)**2+(pos[i][1]-y)**2)
    ex=at(GH,-82.22,29.597); ky=at(isPL,-82.0004,29.7645); ham=at(isPL,-82.1375,29.8643)
    R={'trailstart':via(.5,s,ex,t),'direct':via(.5,s,t)}
    for k,P in R.items():
        print('\n#####',k); stat(k,P); route.show(P)
        print('unnamed or roadside paths used:',[(E[n]['k'],E[n]['cls'],round(E[n]['m'])) for n,_ in P if E[n]['k'] in('side','sidepath') or (E[n]['k']=='trail' and not E[n]['name'])])
    pickle.dump(R,open('data/final.pkl','wb'))
main()
