import json,hashlib,itertools
from ortools.sat.python import cp_model
from sympy.ntheory.modular import crt
d=json.load(open('r8.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']}
cal={}
for ch in ob['channel-calibration.json']['channels']:
    p=ch['modulus'];tv=ch['test_vectors'];best=None
    for (x1,y1),(x2,y2) in itertools.combinations(tv,2):
        if (x1-x2)%p==0: continue
        g=(y1-y2)*pow(x1-x2,-1,p)%p;b=(y1-g*x1)%p
        if g==0 or b==0: continue
        cnt=sum((g*x+b)%p==y for x,y in tv)
        if cnt>=len(tv)-2: best=(g,b);break
    cal[ch['channel']]=(p,)+best
cp=ob['captures.json'];recs=cp['records'];print(len(recs))
res=[]
for r in recs:
    p,g,b=cal[r['channel']];res.append((r['channel'],p,(r['captured']-b)*pow(g,-1,p)%p))
sols=set()
for bad in itertools.combinations(range(len(res)),5):
    keep=[res[i] for i in range(len(res)) if i not in bad]
    v,M=crt([k[1] for k in keep],[k[2] for k in keep])
    if v<2**150 and hashlib.sha256(int(v).to_bytes(19,'big')).hexdigest()==cp['sha256']:
        sols.add((int(v),','.join(sorted(res[i][0] for i in bad))))
print(sols)
a1='%d|%s'%next(iter(sols))
o=d['cases'][1]['observations'][0]['json'];E=o['edges'];Cs=o['costs'];n=len(Cs)
def model(fix):
    m=cp_model.CpModel();x=[[m.NewBoolVar('') for _ in range(4)] for _ in range(n)]
    for i in range(n): m.AddExactlyOne(x[i])
    for a,b in E:
        for k in range(4): m.AddBoolOr([x[a][k].Not(),x[b][k].Not()])
    for i,k in fix.items(): m.Add(x[i][k]==1)
    obj=sum(Cs[i][k]*x[i][k] for i in range(n) for k in range(4));return m,x,obj
m,x,obj=model({});m.Minimize(obj);s=cp_model.CpSolver();s.Solve(m);opt=int(s.ObjectiveValue())
fix={}
for i in range(n):
    for k in range(4):
        m,x,obj=model({**fix,i:k});m.Add(obj==opt);s=cp_model.CpSolver()
        if s.Solve(m) in(2,4): fix[i]=k;break
a2=f'{opt}|'+''.join(str(fix[i]) for i in range(n));print(a1,a2)
open('ans8.txt','w').write(a1+'\n'+a2)
