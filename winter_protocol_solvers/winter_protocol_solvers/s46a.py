import json
from ortools.sat.python import cp_model
d=json.load(open('r46.json'));o=d['cases'][0]['observations'][0]['json']
J=o['jobs'];Cr=o['crews'];Fe=o['fees'];IT=o['initial_travel'];TT=o['transfer_time'];TF=o['transfer_fee'];tc=o['travel_charge'];nj=len(J)
opts=[]
for ci,c in enumerate(Cr):
    for a in range(nj):
        for b in range(nj):
            if a==b or Fe[ci][a] is None or Fe[ci][b] is None: continue
            s1=max(J[a]['earliest'],c['ready']+IT[ci][a]);f1=s1+J[a]['duration']
            if f1>J[a]['latest_finish']: continue
            s2=max(J[b]['earliest'],f1+TT[a][b]);f2=s2+J[b]['duration']
            if f2>J[b]['latest_finish']: continue
            rig=set()
            if J[a]['equipment']: rig|=set(range(s1,f1))
            if J[b]['equipment']: rig|=set(range(s2,f2))
            cost=Fe[ci][a]+Fe[ci][b]+TF[a][b]+IT[ci][a]*tc
            opts.append((ci,a,b,cost,rig))
print(len(opts))
def model(fix):
    m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in opts]
    for ci in range(len(Cr)): m.AddExactlyOne([x[i] for i,op in enumerate(opts) if op[0]==ci])
    for j in range(nj): m.AddExactlyOne([x[i] for i,op in enumerate(opts) if j in (op[1],op[2])])
    tmax=max([max(op[4]) for op in opts if op[4]]+[0])+1
    for t in range(tmax):
        L=[x[i] for i,op in enumerate(opts) if t in op[4]]
        if len(L)>1: m.AddAtMostOne(L)
    for ci,(a,b) in fix.items():
        m.Add(sum(x[i] for i,op in enumerate(opts) if op[0]==ci and op[1]==a and op[2]==b)==1)
    return m,x,sum(op[3]*v for op,v in zip(opts,x))
m,x,obj=model({});m.Minimize(obj);s=cp_model.CpSolver();s.parameters.num_workers=8;print(s.Solve(m));opt=int(s.ObjectiveValue())
fix={}
for ci in range(len(Cr)):
    for a,b in sorted({(op[1],op[2]) for op in opts if op[0]==ci}):
        m,x,obj=model({**fix,ci:(a,b)});m.Add(obj==opt);s=cp_model.CpSolver();s.parameters.num_workers=8
        if s.Solve(m) in(2,4): fix[ci]=(a,b);break
a1='|'.join(f"{Cr[ci]['id']}:{J[a]['id']}>{J[b]['id']}" for ci,(a,b) in sorted(fix.items()))+f'|{opt}';print(a1)
open('a46a.txt','w').write(a1)
