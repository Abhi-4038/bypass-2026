import json,itertools
from ortools.sat.python import cp_model
d=json.load(open('r20.json'));o=d['cases'][0]['observations'][0]['json'];N=o['names'];ix={n:i for i,n in enumerate(N)}
print(set(c['kind'] for c in o['constraints']))
m=cp_model.CpModel();p=[m.NewIntVar(0,9,'') for _ in N];m.AddAllDifferent(p)
for c in o['constraints']:
    a,b=p[ix[c['a']]],p[ix[c['b']]];df=m.NewIntVar(-9,9,'');m.Add(df==a-b);ad=m.NewIntVar(0,9,'');m.AddAbsEquality(ad,df);k=c['kind'];v=c['value']
    if k=='distance': m.Add(ad==v)
    elif k=='before': m.Add(a<b) if v in (1,True) else m.Add(a>b)
    elif k=='parity': h=m.NewIntVar(0,5,'');m.Add(ad==2*h+v)
    elif k=='gap': m.Add(ad>=v)
    else: raise Exception(k)
class CB(cp_model.CpSolverSolutionCallback):
    def __init__(s): super().__init__();s.s=[]
    def on_solution_callback(s): s.s.append(sorted(N,key=lambda n:s.Value(p[ix[n]])))
cb=CB();sv=cp_model.CpSolver();sv.parameters.enumerate_all_solutions=True;sv.Solve(m,cb);print(len(cb.s),[c for c in o['constraints'] if c['kind']=='before'][:2])
a1=','.join(cb.s[0])
o=d['cases'][1]['observations'][0]['json'];L,R,C=o['left_preferences'],o['right_preferences'],o['costs'];n=len(L)
lr=[{v:k for k,v in enumerate(x)} for x in L];rr=[{v:k for k,v in enumerate(x)} for x in R]
best=None
for pm in itertools.permutations(range(n)):
    inv=[0]*n
    for i,j in enumerate(pm): inv[j]=i
    st=True
    for i in range(n):
        for j in L[i]:
            if j==pm[i]: break
            if rr[j][i]<rr[j][inv[j]]: st=False;break
        if not st: break
    if st:
        cost=sum(C[i][pm[i]] for i in range(n));k=(cost,pm)
        if best is None or k<best: best=k
a2=f'{best[0]}|'+','.join(map(str,best[1]));print(a1,a2)
open('ans20.txt','w').write(a1+'\n'+a2)
