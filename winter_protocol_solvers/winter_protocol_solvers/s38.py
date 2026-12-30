import json,hashlib,random
from collections import Counter,defaultdict
from sympy import Matrix
d=json.load(open('r38.json'));o=d['cases'][0]['observations'][0]['json'];p=o['p'];Ob=o['observations']
random.seed(1)
while True:
    S=random.sample(Ob,9)
    try: c=list((Matrix([[pow(x,i,p) for i in range(9)] for x,_ in S]).inv_mod(p)*Matrix([(y-pow(x,9,p))%p for x,y in S])).applyfunc(lambda v:v%p))
    except Exception: continue
    f=lambda x:(pow(x,9,p)+sum(ci*pow(x,i,p) for i,ci in enumerate(c)))%p
    if sum(f(x)==y for x,y in Ob)>=len(Ob)-5: break
roots=[x for x in range(p) if f(x)==0];a1=','.join(map(str,roots));print(a1,hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json'];rep=defaultdict(Counter)
for a,b,h in o['replicates']: rep[tuple(sorted((a,b)))][h]+=1
D={k:v.most_common(1)[0][0] for k,v in rep.items()}
cl={l:frozenset([l]) for l in o['leaves']};merges=[]
for h in sorted(set(D.values())):
    pairs=[k for k,v in D.items() if v==h]
    # all pairs at this height must join exactly two clusters
    roots={cl[a] for a,b in pairs}|{cl[b] for a,b in pairs}
    assert len(roots)==2,(h,len(roots))
    new=frozenset().union(*roots)
    for l in new: cl[l]=new
    merges.append(f'{h}:'+','.join(sorted(new)))
print(len(merges));a2=';'.join(merges)
open('ans38.txt','w').write(a1+'\n'+a2)
