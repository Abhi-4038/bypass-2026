import json,hashlib
from collections import Counter
from ortools.sat.python import cp_model
d=json.load(open('r18.json'));o=d['cases'][0]['observations'][0]['json'];C=o['constraints']
S=sorted({x for c in C for x in c[:2]});ix={s:i for i,s in enumerate(S)}
for sg in (1,-1):
    m=cp_model.CpModel();p=[m.NewIntVar(0,100000,'') for _ in S];bad=[]
    for a,b,off in C:
        bb=m.NewBoolVar('');bad.append(bb);m.Add(p[ix[b]]-p[ix[a]]==sg*off).OnlyEnforceIf(bb.Not())
    m.Add(sum(bad)==6);m.AddMinEquality(m.NewConstant(0),p)
    s=cp_model.CpSolver()
    if s.Solve(m) in(2,4):
        order=sorted(S,key=lambda x:(s.Value(p[ix[x]]),x));a1=','.join(order)
        print(sg,len(set(s.Value(v) for v in p)),hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
        if hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256']: A1=a1
o=d['cases'][1]['observations'][0]['json'];q=o['modulus'];N=o['nodes'];R=o['readings']
D={}
for r in R: D[(r['a'],r['b'])]=r['delta'];D[(r['b'],r['a'])]=(-r['delta'])%q
an,av=o['anchor'];ph={an:av}
for v in N:
    if v==an: continue
    cn=Counter((av+D[(an,w)]+D[(w,v)])%q for w in N if w not in(an,v));cn[(av+D[(an,v)])%q]+=1
    ph[v]=cn.most_common(1)[0][0]
for it in range(3):
    for v in N:
        if v==an: continue
        ph[v]=Counter((ph[w]+D[(w,v)])%q for w in N if w!=v).most_common(1)[0][0]
bad=sorted(r['id'] for r in R if (ph[r['b']]-ph[r['a']])%q!=r['delta']);print(len(bad),o['faults'])
a2=','.join(str(ph[v]) for v in N)+'|'+','.join(bad)
open('ans18.txt','w').write(A1+'\n'+a2)
