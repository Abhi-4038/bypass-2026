import json
from ortools.sat.python import cp_model
d=json.load(open('r13.json'));o=d['cases'][0]['observations'][0]['json'];W,H=o['width'],o['height']
m=cp_model.CpModel();g=[m.NewIntVar(0,o['max_cell'],'') for _ in range(W*H)]
for r in range(H): m.Add(sum(g[r*W:(r+1)*W])==o['row_totals'][r])
for cc in range(W): m.Add(sum(g[r*W+cc] for r in range(H))==o['column_totals'][cc])
bad=[]
for ms in o['measurements']:
    b=m.NewBoolVar('');bad.append(b);m.Add(sum(k*v for k,v in zip(ms['mask'],g))==ms['reading']).OnlyEnforceIf(b.Not())
m.Add(sum(bad)==o['faults']);s=cp_model.CpSolver();print(s.Solve(m))
G=[s.Value(v) for v in g];B=[ms['id'] for ms,b in zip(o['measurements'],bad) if s.Value(b)]
a1=''.join(map(str,G))+'|'+','.join(sorted(B))
cs=[m.NewBoolVar('') for _ in g]
for v,b,val in zip(g,cs,G): m.Add(v!=val).OnlyEnforceIf(b)
m.AddBoolOr(cs);print('alt',cp_model.CpSolver().Solve(m))
o=d['cases'][1]['observations'][0]['json'];A,Bs=o['first'],o['second'];n,mm=len(A),len(Bs)
S,De,In=o['substitution'],o['deletion'],o['insertion']
INF=10**9;C=[[INF]*(mm+1) for _ in range(n+1)];C[n][mm]=0
for i in range(n,-1,-1):
    for j in range(mm,-1,-1):
        if i==n and j==mm: continue
        v=INF
        if i<n: v=min(v,De[A[i]]+C[i+1][j])
        if j<mm: v=min(v,In[Bs[j]]+C[i][j+1])
        if i<n and j<mm: v=min(v,S[A[i]][Bs[j]]+C[i+1][j+1])
        C[i][j]=v
i=j=0;ops=''
while (i,j)!=(n,mm):
    if i<n and De[A[i]]+C[i+1][j]==C[i][j]: ops+='D';i+=1
    elif j<mm and In[Bs[j]]+C[i][j+1]==C[i][j]: ops+='I';j+=1
    else: ops+='M';i+=1;j+=1
a2=f'{C[0][0]}|{ops}';print(a1,a2[:80])
open('ans13.txt','w').write(a1+'\n'+a2)
