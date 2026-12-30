import json,zlib
from ortools.sat.python import cp_model
d=json.load(open('r23.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']};cal=ob['impulse-calibration.json'];ring=ob['shuffled-ring.json']
m=cp_model.CpModel();K=[m.NewConstant(1)]+[m.NewIntVar(-3,3,'') for _ in range(8)];b=m.NewIntVar(-50,50,'');bad=[]
for x,y in cal['trials']:
    f=m.NewBoolVar('');bad.append(f);m.Add(sum(k*v for k,v in zip(K,x))+b==y).OnlyEnforceIf(f.Not())
m.Add(sum(bad)<=9);s=cp_model.CpSolver();s.Solve(m);k=[s.Value(v) for v in K];bb=s.Value(b);print(k,bb)
S=ring['samples'];n=len(S);res=[]
for r in range(n):
    y=S[r:]+S[:r];hist=list(ring['history_oldest_first']);xs=[];ok=True
    for yt in y:
        prev=hist[::-1]  # newest first
        x=yt-bb-sum(k[i]*prev[i-1] for i in range(1,9))
        if not 0<=x<128: ok=False;break
        xs.append(x);hist=hist[1:]+[x]
    if ok:
        msg=bytes(xs)
        if zlib.crc32(msg)==ring['message_crc32']: res.append(msg)
print(res);a1=res[0].decode()+'|'+','.join(map(str,k+[bb]))
o=d['cases'][1]['observations'][0]['json'];n=o['vertices']
def model(pref):
    m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in range(n)];m.Add(x[0]==1);m.Add(sum(x)==o['left_size'])
    for q in o['quotas']: m.Add(sum(x[v] for v in q['vertices'])==q['left_count'])
    cut=[]
    for a,bq,w in o['edges']:
        e=m.NewBoolVar('');m.Add(x[a]!=x[bq]).OnlyEnforceIf(e);m.Add(x[a]==x[bq]).OnlyEnforceIf(e.Not());cut.append(w*e)
    for v,val in pref.items(): m.Add(x[v]==val)
    return m,x,sum(cut)
m,x,obj=model({});m.Minimize(obj);s=cp_model.CpSolver();s.Solve(m);opt=int(s.ObjectiveValue())
pref={}
for v in range(n):
    m,x,obj=model({**pref,v:1});m.Add(obj==opt)
    pref[v]=1 if cp_model.CpSolver().Solve(m) in(2,4) else 0
L=[v for v in range(n) if pref[v]];a2=f'{opt}|'+','.join(map(str,L));print(a1,a2)
open('ans23.txt','w').write(a1+'\n'+a2)
