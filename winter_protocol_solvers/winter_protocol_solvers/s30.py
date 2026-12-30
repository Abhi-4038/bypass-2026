import json,hashlib,itertools,random
from ortools.sat.python import cp_model
from sympy import Matrix
from sympy.ntheory.modular import crt
d=json.load(open('r30.json'));o=d['cases'][0]['observations'][0]['json'];R=o['rows'];Bd=o['bound']
sols=[]
for i,j in itertools.combinations(range(6),2):
    m=cp_model.CpModel();c=[m.NewIntVar(-Bd,Bd,'') for _ in range(8)];m.Add(c[7]!=0);bad=[]
    for r in R:
        f=r['features'];b=m.NewBoolVar('');bad.append(b)
        m.Add(c[0]+sum(c[k+1]*f[k] for k in range(6))+c[7]*f[i]*f[j]==r['output']).OnlyEnforceIf(b.Not())
    m.Add(sum(bad)==o['corrupt_rows']);s=cp_model.CpSolver();s.parameters.num_workers=8
    if s.Solve(m) in(2,4):
        sols.append(f'{i},{j}|'+','.join(str(s.Value(v)) for v in c)+'|'+','.join(sorted(r['id'] for r,b in zip(R,bad) if s.Value(b))))
print(sols);a1=sols[0]
o=d['cases'][1]['observations'][0]['json'];res=[];mods=[]
random.seed(0)
for t in o['tables']:
    p=t['p'];rows=t['rows']
    while True:
        S=random.sample(rows,5)
        try: x=list((Matrix([r[:5] for r in S]).inv_mod(p)*Matrix([r[5] for r in S])).applyfunc(lambda v:v%p))
        except Exception: continue
        if sum(sum(a*b for a,b in zip(r[:5],x))%p==r[5]%p for r in rows)>=len(rows)-3: break
    res.append(x);mods.append(p)
vals=[int(crt(mods,[r[k] for r in res])[0]) for k in range(5)]
a2=','.join(map(str,vals));print(a2,hashlib.sha256(a2.encode()).hexdigest()==o['answer_sha256'])
open('ans30.txt','w').write(a1+'\n'+a2)
