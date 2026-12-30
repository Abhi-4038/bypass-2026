import json,hashlib
from ortools.sat.python import cp_model
d=json.load(open('r44.json'));o=d['cases'][0]['observations'][0]['json'];w=o['weights'];n=len(w)
m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in w];m.Add(sum(x)==15);m.Add(sum(a*v for a,v in zip(w,x))==o['sum']);m.Add(sum((i+1)**3*v for i,v in enumerate(x))==o['check'])
s=cp_model.CpSolver();s.parameters.num_workers=8;print(s.Solve(m));a1=','.join(str(i) for i in range(n) if s.Value(x[i]))
print(hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json'];S=o['states'];T=o['transition_cost'];E=o['emission_cost'];Ob=o['observations'];k=len(S);L=len(Ob)
INF=10**9;C=[[INF]*k for _ in range(L)]
for j in range(k): C[L-1][j]=E[j][Ob[L-1]] if j==o['terminal'] else INF
for t in range(L-2,-1,-1):
    for j in range(k): C[t][j]=E[j][Ob[t]]+min(T[j][q]+C[t+1][q] for q in range(k))
prev=o['start'];opt=min(T[prev][j]+C[0][j] for j in range(k));path=[];tot=0
for t in range(L):
    tgt=min(T[prev][j]+C[t][j] for j in range(k));j=min(j for j in range(k) if T[prev][j]+C[t][j]==tgt);path.append(j);prev=j
a2=f'{opt}|'+''.join(S[j] for j in path);print(a2[:60])
open('ans44.txt','w').write(a1+'\n'+a2)
