import json,zlib
import numpy as np
from ortools.sat.python import cp_model
d=json.load(open('r32.json'));o=d['cases'][0]['observations'][0]['json'];It=o['items'];Bg=o['budgets'];n=len(It)
def model(fix):
    m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in It]
    for k in range(3): m.Add(sum(i['costs'][k]*v for i,v in zip(It,x))<=Bg[k])
    for i,v in fix.items(): m.Add(x[i]==v)
    return m,x,sum(i['value']*v for i,v in zip(It,x))
m,x,obj=model({});m.Maximize(obj);s=cp_model.CpSolver();s.Solve(m);opt=int(s.ObjectiveValue())
ids=sorted(range(n),key=lambda i:It[i]['id'])
def feas(fix):
    m,x,obj=model(fix);m.Add(obj==opt);return cp_model.CpSolver().Solve(m) in(2,4)
fix={};pos=0;chosen=[]
while True:
    if feas({**fix,**{ids[j]:0 for j in range(pos,n)}}): break
    for j in range(pos,n):
        f2={**fix,**{ids[k]:0 for k in range(pos,j)},ids[j]:1}
        if feas(f2): fix=f2;chosen.append(It[ids[j]]['id']);pos=j+1;break
a1=f'{opt}|'+','.join(chosen);print(a1)
o=d['cases'][1]['observations'][0]['json'];W=o['width'];N=W*W;kn={int(k):v for k,v in o['known'].items()}
unk=[i for i in range(N) if i not in kn];col={u:k for k,u in enumerate(unk)}
rows=[]
for pq in o['parities']:
    r=np.zeros(len(unk)+1,dtype=np.uint8);par=pq['parity']
    for cidx in pq['cells']:
        if cidx in kn: par^=kn[cidx]
        else: r[col[cidx]]^=1
    r[-1]=par;rows.append(r)
A=np.array(rows);rk=0;piv=[]
for cc in range(len(unk)):
    pr=[i for i in range(rk,len(A)) if A[i,cc]]
    if not pr: continue
    A[[rk,pr[0]]]=A[[pr[0],rk]]
    for i in range(len(A)):
        if i!=rk and A[i,cc]: A[i]^=A[rk]
    piv.append(cc);rk+=1
print(rk,len(unk))
val=dict(kn)
for i,cc in enumerate(piv): val[unk[cc]]=int(A[i,-1])
a2=''.join(str(val[i]) for i in range(N));print(zlib.crc32(a2.encode())==o['checksum'])
open('ans32.txt','w').write(a1+'\n'+a2)
