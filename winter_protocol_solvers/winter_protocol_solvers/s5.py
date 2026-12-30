import json,hashlib,numpy as np,zlib
from ortools.sat.python import cp_model
d=json.load(open('r5.json'))
o=d['cases'][0]['observations'][0]['json'];I=np.array(o['impulses'],dtype=np.int64)
X0,V0,D=np.meshgrid(np.arange(-150,151),np.arange(-50,51),np.arange(o['divisors'][0],o['divisors'][1]+1),indexing='ij')
x=X0.ravel().copy();v=V0.ravel().copy();dd=D.ravel();hist=[]
for imp in I:
    v=v+imp-np.floor_divide(x,dd);x=x+v;hist.append(x.copy())
H=np.array(hist);m=(x==o['final_position'])&(v>=-460)&(v<=460);print(m.sum())
idx=np.nonzero(m)[0];R=o['readings'];T=len(I)
for i in idx:
  for k in range(-3,4):
    ts=[r['tick']+k for r in R]
    if min(ts)<0 or max(ts)>=T: continue
    xs=np.array([H[t,i] for t in ts]);ss=np.array([r['sensor'] for r in R])
    for g in o['gain_options']:
      bs=ss-g*xs;vals,cn=np.unique(bs,return_counts=True);j=cn.argmax()
      if cn[j]>=len(R)-6 and -600<=vals[j]<=600:
        bad=sorted(r['tick'] for r,b in zip(R,bs) if b!=vals[j])
        a1=f'{X0.ravel()[i]},{V0.ravel()[i]},{dd[i]},{v[i]},{k},{g},{vals[j]}|'+','.join(map(str,bad));print(a1,cn[j])
# state echo
c=d['cases'][1];tr=c['observations'][0]['json'];rec=c['observations'][1]['json']
S=tr['states'];A=tr['input_symbols'];si={s:i for i,s in enumerate(S)};n=len(S)
lam={}
for t in tr['traces']:
    lam.setdefault((si[t['start']],A.index(t['inputs'][0])),set()).add(t['outputs'][0])
print(len(lam),all(len(v)==1 for v in lam.values()))
lam={k:next(iter(v)) for k,v in lam.items()}
m=cp_model.CpModel();dl={(s,a):m.NewIntVar(0,n-1,'') for s in range(n) for a in range(4)}
flat=[dl[(s,a)] for s in range(n) for a in range(4)]
for t in tr['traces']:
    st=m.NewConstant(si[t['start']])
    for pos,(ch,out) in enumerate(zip(t['inputs'],t['outputs'])):
        a=A.index(ch)
        if pos>=2 or pos==0:
            # lam(st,a)==out : st in allowed
            allowed=[s for s in range(n) if lam[(s,a)]==out]
            if pos>0: m.AddAllowedAssignments([st],[[s] for s in allowed])
        nx=m.NewIntVar(0,n-1,'');idxv=m.NewIntVar(0,4*n-1,'');m.Add(idxv==st*4+a);m.AddElement(idxv,flat,nx);st=nx
    m.Add(st==si[t['end']])
s=cp_model.CpSolver();s.parameters.num_workers=8;print(s.Solve(m))
delta={k:s.Value(v) for k,v in dl.items()}
st=si[rec['initial']];inp=''
for out in rec['encoded']:
    a=[a for a in range(4) if lam[(st,a)]==out];assert len(a)==1;a=a[0];inp+=A[a];st=delta[(st,a)]
print(inp,S[st],zlib.crc32(inp.encode())==rec['crc32'])
tab='\n'.join(f'{S[s]},{A[a]},{lam[(s,a)]},{S[delta[(s,a)]]}' for s in range(n) for a in range(4))
a2=inp+'|'+hashlib.sha256(tab.encode()).hexdigest();print(a2)
open('a5b.txt','w').write(a2)
bs=[]
for k,v in dl.items():
    b=m.NewBoolVar('');m.Add(v!=delta[k]).OnlyEnforceIf(b);bs.append(b)
m.AddBoolOr(bs);s2=cp_model.CpSolver();print('alt',s2.Solve(m))
