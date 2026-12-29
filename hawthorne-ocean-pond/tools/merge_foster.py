import pickle,sys
sys.path.insert(0,'scripts'); src=open('scripts/whole.py').read(); exec(src[:src.index("if __name__=='__main__':")])
G=pickle.load(open('data/foster.pkl','rb')); R=pickle.load(open('data/final.pkl','rb')); R.pop('foster',None)
F=[]
for a,b,k in(('rodman','starke',15.),('starke','sf',40.),('sf','unity',15.),('unity','newport',15.),('newport','southwood',15.)): F+=G[a,b,k,4.]
R={'foster':F,**R}; print(expo(F))
pickle.dump(R,open('data/final.pkl','wb')); pickle.dump({n for P in R.values() for n,_ in P if dirt(E[n])},open('data/dirt.pkl','wb'))
o=collections.Counter()
for n,_ in F:
    if (E[n]['aadt'] or 0)>=1000:o[key(E[n]),E[n]['aadt']]+=E[n]['m']/1609
print([(a,round(b,1)) for a,b in o.most_common(10)],'private',sum(E[n]['acc'] in('private','nobike') for n,_ in F))
