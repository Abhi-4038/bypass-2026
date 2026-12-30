import json,base64,hashlib
from collections import Counter
from ortools.sat.python import cp_model
d=json.load(open('r28.json'));o=d['cases'][0]['observations'][0]['json'];N=o['size']
m=cp_model.CpModel();X=[m.NewIntVar(1,N,'') for _ in range(N*N)]
for r in range(N): m.AddAllDifferent(X[r*N:(r+1)*N]);m.AddAllDifferent(X[r::N])
for cg in o['cages']: m.Add(sum(X[i] for i in cg['cells'])==cg['sum'])
for i,v in o['givens']: m.Add(X[i]==v)
s=cp_model.CpSolver();print(s.Solve(m));sol=[s.Value(v) for v in X]
bs=[]
for v,val in zip(X,sol):
    b=m.NewBoolVar('');m.Add(v!=val).OnlyEnforceIf(b);bs.append(b)
m.AddBoolOr(bs);print('alt',cp_model.CpSolver().Solve(m));a1=''.join(map(str,sol))
c=d['cases'][1];ob={x['name']:x for x in c['observations']};card=ob['card.json']['json'];W=card['width']
cal=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in card['calibration']]
pos=[];mask=[]
for j in range(W):
    cn=Counter((i,a[i]^b[j]) for a,b in cal for i in range(W));(i,mk),_=cn.most_common(1)[0];pos.append(i);mask.append(mk)
print(pos,mask)
lanes=[base64.b64decode(ob[f'lanes/{j}.bin']['base64']) for j in range(W)];n=len(lanes[0])
out=bytearray()
for k in range(n):
    w=[0]*W
    for j in range(W): w[pos[j]]=lanes[j][k]^mask[j]
    out+=bytes(w)
out=bytes(out[:card['size']]);print(hashlib.sha256(out).hexdigest()==card['archive_sha256'])
open('ans28.txt','w').write(a1+'\n'+out[256:304].decode())
