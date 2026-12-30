import json,hashlib
from collections import Counter
from ortools.sat.python import cp_model
def road(o):
    E=[tuple(sorted(e)) for e in o['edges']];idx={e:i for i,e in enumerate(E)}
    m=cp_model.CpModel();t=[m.NewIntVar(2,41,'') for _ in E];ok=[]
    for path,tot in o['itineraries']:
        cnt=Counter(idx[tuple(sorted(p))] for p in zip(path,path[1:]));b=m.NewBoolVar('');ok.append(b)
        m.Add(sum(c*t[i] for i,c in cnt.items())==tot).OnlyEnforceIf(b)
    m.Add(sum(ok)==len(ok)-22);s=cp_model.CpSolver();s.parameters.num_workers=8;s.Solve(m)
    return ','.join(str(s.Value(v)) for v in t)
def subset(o):
    w=o['weights'];n=len(w);m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in w];m.Add(sum(x)==15);m.Add(sum(a*v for a,v in zip(w,x))==o['sum']);m.Add(sum((i+1)**3*v for i,v in enumerate(x))==o['check'])
    s=cp_model.CpSolver();s.parameters.num_workers=8;s.Solve(m);return ','.join(str(i) for i in range(n) if s.Value(x[i]))
chk=lambda a,o:hashlib.sha256(a.encode()).hexdigest()==o.get('answer_sha256')
import numpy as np,zlib
def parities(o):
    W=o['width'];N=W*W;kn={int(k):v for k,v in o['known'].items()};unk=[i for i in range(N) if i not in kn];col={u:k for k,u in enumerate(unk)}
    rows=[]
    for pq in o['parities']:
        r=np.zeros(len(unk)+1,dtype=np.uint8);par=pq['parity']
        for c in pq['cells']:
            if c in kn: par^=kn[c]
            else: r[col[c]]^=1
        r[-1]=par;rows.append(r)
    A=np.array(rows);rk=0;piv=[]
    for cc in range(len(unk)):
        pr=[i for i in range(rk,len(A)) if A[i,cc]]
        if not pr: continue
        A[[rk,pr[0]]]=A[[pr[0],rk]]
        for i in range(len(A)):
            if i!=rk and A[i,cc]: A[i]^=A[rk]
        piv.append(cc);rk+=1
    assert rk==len(unk)
    val=dict(kn)
    for i,cc in enumerate(piv): val[unk[cc]]=int(A[i,-1])
    a=''.join(str(val[i]) for i in range(N));assert zlib.crc32(a.encode())==o['checksum'];return a
def projection(o):
    W,H=o['width'],o['height'];m=cp_model.CpModel();g=[m.NewIntVar(0,o['max_cell'],'') for _ in range(W*H)]
    for r in range(H): m.Add(sum(g[r*W:(r+1)*W])==o['row_totals'][r])
    for c in range(W): m.Add(sum(g[r*W+c] for r in range(H))==o['column_totals'][c])
    bad=[]
    for ms in o['measurements']:
        b=m.NewBoolVar('');bad.append(b);m.Add(sum(k*v for k,v in zip(ms['mask'],g))==ms['reading']).OnlyEnforceIf(b.Not())
    m.Add(sum(bad)==o['faults']);s=cp_model.CpSolver();s.Solve(m)
    return ''.join(str(s.Value(v)) for v in g)+'|'+','.join(sorted(ms['id'] for ms,b in zip(o['measurements'],bad) if s.Value(b)))
import itertools
def cages(o):
    N=o['size'];m=cp_model.CpModel();X=[m.NewIntVar(1,N,'') for _ in range(N*N)]
    for r in range(N): m.AddAllDifferent(X[r*N:(r+1)*N]);m.AddAllDifferent(X[r::N])
    for cg in o['cages']: m.Add(sum(X[i] for i in cg['cells'])==cg['sum'])
    for i,v in o['givens']: m.Add(X[i]==v)
    s=cp_model.CpSolver();s.Solve(m);return ''.join(str(s.Value(v)) for v in X)
def feedcell(o):
    p=o['p'];P=o['probes'];cn=Counter()
    for (s1,i1,t1),(s2,i2,t2) in itertools.combinations(P,2):
        det=(s1*i2-s2*i1)%p
        if det==0: continue
        a=(t1*i2-t2*i1)*pow(det,-1,p)%p;b=(s1*t2-s2*t1)*pow(det,-1,p)%p;cn[(a,b)]+=1
    (a,b),_=cn.most_common(1)[0];S=o['terminal']
    for x in reversed(o['inputs']): S=(S-b*x)*pow(a,-1,p)%p
    return str(S)
