import json,hashlib,zlib
from ortools.sat.python import cp_model
d=json.load(open('r16.json'));o=d['cases'][0]['observations'][0]['json'];P=o['probes'];print(len(P))
bit=lambda v,i:(v>>i)&1
pi=[None]*32;mask=0
for j in range(32):
    best=None
    for i in range(32):
        for mb in (0,1):
            bad=sum((bit(a,i)^mb)!=bit(b,j) for a,b in P)
            if best is None or bad<best[0]: best=(bad,i,mb)
    pi[j]=best[1];mask|=best[2]<<j
assert len(set(pi))==32
out=b''
for t in o['target']:
    v=t^mask;x=0
    for j in range(32): x|=bit(v,j)<<pi[j]
    out+=x.to_bytes(4,'little')
print(out,hashlib.sha256(out).hexdigest()==o['answer_sha256']);a1=out.decode()
o=d['cases'][1]['observations'][0]['json'];E=o['events'];idx={e:i for i,e in enumerate(E)}
m=cp_model.CpModel();p=[m.NewIntVar(0,23,'') for _ in E];m.AddAllDifferent(p)
for a,b in o['precedence']: m.Add(p[idx[a]]<p[idx[b]])
for g in o['groups']:
    mem=g['members'];m.Add(sum(p[idx[e]] for e in mem)==g['slot_sum'])
    srt=sorted(mem);m.Add(sum((srt.index(e)+1)*p[idx[e]] for e in mem)==g['weighted'])
class CB(cp_model.CpSolverSolutionCallback):
    def __init__(s): super().__init__();s.sols=[]
    def on_solution_callback(s):
        order=sorted(E,key=lambda e:s.Value(p[idx[e]]));st=','.join(order)
        if zlib.crc32(st.encode())==o['order_crc32']: s.sols.append(st)
cb=CB();sv=cp_model.CpSolver();sv.parameters.enumerate_all_solutions=True;sv.Solve(m,cb);print(len(cb.sols))
open('ans16.txt','w').write(a1+'\n'+cb.sols[0])
