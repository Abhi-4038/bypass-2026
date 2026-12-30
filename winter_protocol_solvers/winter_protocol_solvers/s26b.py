import json
from ortools.sat.python import cp_model
d=json.load(open('r26.json'));o=d['cases'][1]['observations'][0]['json'];N=o['size']
m=cp_model.CpModel();X=[[m.NewBoolVar('') for _ in range(N)] for _ in range(N)]
def line(cells,clue):
    runs=clue['runs'];m.Add(sum(cells)==clue['total'])
    R=len(runs);s=[m.NewIntVar(0,N-1,'') for _ in range(R)];l=[m.NewIntVar(1,N,'') if v is None else m.NewConstant(v) for v in runs]
    for i in range(R-1): m.Add(s[i+1]>=s[i]+l[i]+1)
    if R: m.Add(s[-1]+l[-1]<=N)
    m.Add(sum(l)==clue['total'])
    cov=[[m.NewBoolVar('') for _ in range(N)] for _ in range(R)]
    for r in range(R):
        for i in range(N):
            b=cov[r][i];a1=m.NewBoolVar('');a2=m.NewBoolVar('')
            m.Add(s[r]<=i).OnlyEnforceIf(a1);m.Add(s[r]>i).OnlyEnforceIf(a1.Not())
            m.Add(s[r]+l[r]>i).OnlyEnforceIf(a2);m.Add(s[r]+l[r]<=i).OnlyEnforceIf(a2.Not())
            m.AddBoolAnd([a1,a2]).OnlyEnforceIf(b);m.AddBoolOr([a1.Not(),a2.Not()]).OnlyEnforceIf(b.Not())
    for i in range(N): m.Add(cells[i]==sum(cov[r][i] for r in range(R)))
for r in range(N): line(X[r],o['rows'][r])
for c in range(N): line([X[r][c] for r in range(N)],o['columns'][c])
h=N//2;q=o['quadrants']
m.Add(sum(X[r][c] for r in range(h) for c in range(h))==q[0]);m.Add(sum(X[r][c] for r in range(h) for c in range(h,N))==q[1])
m.Add(sum(X[r][c] for r in range(h,N) for c in range(h))==q[2]);m.Add(sum(X[r][c] for r in range(h,N) for c in range(h,N))==q[3])
m.Add(sum(X[i][i] for i in range(N))==o['diagonals'][0]);m.Add(sum(X[i][N-1-i] for i in range(N))==o['diagonals'][1])
s=cp_model.CpSolver();s.parameters.num_workers=8;print(s.Solve(m))
sol=[[s.Value(X[r][c]) for c in range(N)] for r in range(N)]
bs=[X[r][c] if sol[r][c]==0 else X[r][c].Not() for r in range(N) for c in range(N)];m.AddBoolOr(bs)
s2=cp_model.CpSolver();s2.parameters.num_workers=8;print('alt',s2.Solve(m))
a=''.join(str(v) for row in sol for v in row)
open('ans26.txt','w').write(open('a26a.txt').read()+'\n'+a)
