import json,hashlib
from collections import Counter
from ortools.sat.python import cp_model
d=json.load(open('r43.json'));o=d['cases'][0]['observations'][0]['json'];B=o['base'];U=o['unlabelled'];Us=set(map(tuple,U))
best=None
for sw in (0,1):
    for sx in [s for s in range(-6,7) if abs(s)>=2]:
        for sy in [s for s in range(-6,7) if abs(s)>=2]:
            cn=Counter()
            for _,bx,by in B:
                if sw: bx,by=by,bx
                for u,v in U: cn[(u-sx*bx,v-sy*by)]+=1
            (ox,oy),k=cn.most_common(1)[0]
            if best is None or k>best[0]: best=(k,sw,sx,sy,ox,oy)
k,sw,sx,sy,ox,oy=best;print(best)
lab=[]
for l,bx,by in B:
    if sw: bx,by=by,bx
    if (sx*bx+ox,sy*by+oy) in Us: lab.append(l)
a1=','.join(sorted(lab));print(len(lab),hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json'];Dm=o['distance'];Pm=o['placement'];I=o['interaction'];n=len(Pm)
m=cp_model.CpModel();s=[m.NewIntVar(0,n-1,'') for _ in range(n)];m.AddAllDifferent(s);flat=[Dm[a][b] for a in range(n) for b in range(n)]
cost=[]
for i in range(n):
    allowed=[[j] for j in range(n) if Pm[i][j] is not None];m.AddAllowedAssignments([s[i]],allowed)
    c=m.NewIntVar(0,10**6,'');m.AddElement(s[i],[Pm[i][j] if Pm[i][j] is not None else 10**6 for j in range(n)],c);cost.append(c)
for i in range(n):
    for j in range(i+1,n):
        if I[i][j]:
            ix=m.NewIntVar(0,n*n-1,'');m.Add(ix==s[i]*n+s[j]);dd=m.NewIntVar(0,1000,'');m.AddElement(ix,flat,dd);cost.append(I[i][j]*dd)
m.Minimize(sum(cost));sv=cp_model.CpSolver();sv.parameters.num_workers=8;sv.parameters.max_time_in_seconds=300;print(sv.Solve(m))
a2=','.join(str(sv.Value(v)) for v in s)+f'|{int(sv.ObjectiveValue())}';print(a2)
open('ans43.txt','w').write(a1+'\n'+a2)
