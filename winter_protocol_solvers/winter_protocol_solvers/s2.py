import json,hashlib
from ortools.sat.python import cp_model
from collections import Counter
d=json.load(open('r2.json'))
o=d['cases'][0]['observations'][0]['json']
E=[tuple(sorted(e)) for e in o['edges']];idx={e:i for i,e in enumerate(E)}
m=cp_model.CpModel();t=[m.NewIntVar(2,41,'') for _ in E];ok=[]
for path,tot in o['itineraries']:
    cnt=Counter(idx[tuple(sorted(p))] for p in zip(path,path[1:]))
    b=m.NewBoolVar('');ok.append(b)
    m.Add(sum(c*t[i] for i,c in cnt.items())==tot).OnlyEnforceIf(b)
m.Add(sum(ok)==len(ok)-22)
s=cp_model.CpSolver();s.parameters.num_workers=8;print(s.Solve(m))
a1=','.join(str(s.Value(v)) for v in t);print(a1,hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
# network
o=d['cases'][1]['observations'][0]['json'];n=25
perms=[]
for inp,out in o['label_calibration']:
    pos={v:i for i,v in enumerate(inp)}
    perms.append(tuple(pos.get(v,-1) for v in out))
pc=Counter(perms);print(pc.most_common(3)[0][1],len(perms))
perm=pc.most_common(1)[0][0]  # slot j -> canonical perm[j]
adj=[[0]*n for _ in range(n)]
for j in range(n):
    v=perm[j];m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in range(n)];m.Add(x[v]==0);bad=[]
    for pt in o['probe_tests']:
        b=m.NewBoolVar('');bad.append(b)
        m.Add(sum(p*xi for p,xi in zip(pt['probe'],x))==pt['measured'][j]).OnlyEnforceIf(b.Not())
    m.Add(sum(bad)<=o['max_corrupt_per_channel']);s=cp_model.CpSolver();assert s.Solve(m) in(2,4)
    for u in range(n): adj[v][u]=s.Value(x[u])
assert all(adj[i][j]==adj[j][i] for i in range(n) for j in range(n))
ed=sorted(f'{o["nodes"][i]}>{o["nodes"][j]}' for i in range(n) for j in range(i+1,n) if adj[i][j])
a2=','.join(ed)+'|'+','.join(map(str,perm));print(a2[:200],len(ed))
print(o.get('answer_sha256'),hashlib.sha256(a2.encode()).hexdigest())
open('ans2.txt','w').write(a1+'\n'+a2)
