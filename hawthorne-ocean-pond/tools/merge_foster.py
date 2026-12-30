import pickle,sys
sys.path.insert(0,'scripts'); src=open('scripts/whole.py').read(); exec(src[:src.index("if __name__=='__main__':")])
G=pickle.load(open('data/foster.pkl','rb')); R=pickle.load(open('data/final.pkl','rb')); R.pop('foster',None)
L=lambda f:pickle.load(open(f'data/{f}.pkl','rb'))
F=[]   # Holiday Inn Express Starke, Stephen Foster, Best Western Plus Madison, Tram Road
for nm,Q in(('day1',L('mac')['rodman','hie',15.,4.]),('day2',L('mac')['hie','sf',40.,4.]),('day3',L('mbw')['sf','mbw',15.,4.]),('day4',L('mbw')['mbw','tram',15.,12.]+L('tram')['tram','southwood',15.,30.])): print(nm,expo(Q)); F+=Q
n1=len(L('mac')['rodman','hie',15.,4.]+L('mac')['hie','sf',40.,4.]); W=L('foster')['rodman','starke',15.,4.]+L('foster')['starke','sf',40.,4.]
print('BW day1',expo(L('foster')['rodman','starke',15.,4.])); print('BW day2',expo(L('foster')['starke','sf',40.,4.]))
R.pop('fosterbw',None); R.pop('bw229',None); R={'foster':F,'fosterbw':W+F[n1:],**R}; n0=len(L('foster')['rodman','starke',15.,4.]); R['bw229']=W[:n0]+L('cr229')['starke','sf',40.,4.]+F[n1:]; print('229 all',expo(R['bw229']))   # rider's request: CR 229 out of Starke, used only by starke.py
print('BW all',expo(R['fosterbw'])); print(expo(F))
pickle.dump(R,open('data/final.pkl','wb')); pickle.dump({n for P in R.values() for n,_ in P if dirt(E[n])},open('data/dirt.pkl','wb'))
o=collections.Counter()
for n,_ in F:
    if (E[n]['aadt'] or 0)>=1000:o[key(E[n]),E[n]['aadt']]+=E[n]['m']/1609
print([(a,round(b,1)) for a,b in o.most_common(10)],'private',sum(E[n]['acc'] in('private','nobike') for n,_ in F))
