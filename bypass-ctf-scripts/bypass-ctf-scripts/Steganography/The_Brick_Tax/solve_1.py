import numpy as np, json, hashlib, hmac, zlib
from PIL import Image
from collections import Counter
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from ortools.sat.python import cp_model
IMG = 'The_Brick_Tax.png'
P = 353
# Step 1: Extract hidden layers
img = np.array(Image.open(IMG)).astype(int)
a = img[::6, ::6]
U = (a[..., 0] - a[..., 1]) // 2 + 3
8 / 13

V = (a[..., 2] - a[..., 1]) // 2 + 3
# Step 2: Affine alignment (pre-computed winner)
Y, X = np.mgrid[:P, :P]
W = V[(303*(Y-68) + 266*(X-5) + 301) % P,
      (19*(Y-68) + 238*(X-5) + 73) % P]
# Step 3: XOR combine
Z = (U ^ W) & 3
# Step 4: Normalise stones
def dih(s):
    for k in range(4):
        t = np.rot90(s, k)
        yield t; yield t[:, ::-1]
stones = []
for r in range(10):
    for c in range(10):
        s = Z[72+24*r:96+24*r, 56+24*c:80+24*c]
        for t in dih(s):
            co = [t[1,1], t[1,22], t[22,22], t[22,1]]
            if len(set(map(int, co))) < 4: continue
            p = np.zeros(4, int)
            for q, v in zip(co, (3,2,1,0)): p[q] = v
            t = p[t]
            if t[2,2] != 0: continue
            E = [t[0], t[:,0], t[23], t[:,23]]
            if set(int(x) for e in E for x in e) - {0} != {1}: continue
            q = t[4:20,4:20].ravel().reshape(-1,4)
            b = bytes((q @ [64,16,4,1]).tolist())
            stones.append(dict(
                ser=int.from_bytes(b[:2],'big'),
                cost=[int.from_bytes(b[2+2*i:4+2*i],'big') for i in
range(4)],
                rec=b[10:],
                E=[sum(int(e[4+i])<<i for i in range(15)) for e in E]))
            break
# Step 5: Hamming decode
CB = [0,3,5,6,8,11,13,14,17]
def ham(m):
    dp = [i for i in range(1,16) if i&(i-1)]
9 / 13

    w = [0]*16
    for i, pos in enumerate(dp): w[pos] = (m>>i)&1
    for pos in (1,2,4,8):
        w[pos] = sum(w[j] for j in range(1,16) if j&pos and j!=pos)&1
    return sum(w[i+1]<<i for i in range(15))
codewords = [ham(m) for m in CB]
for s in stones:
    s['cand'] = [[(i, bin(e^c).count('1'))
                  for i,c in enumerate(codewords)
                  if bin(e^c).count('1') <= 2]
                 for e in s['E']]
# Step 6: SAT jigsaw
top = [0]
def nv(): top[0] += 1; return top[0]
x = [[nv() for _ in range(100)] for _ in range(100)]
sat = Cadical153()
h_s = [[nv() for _ in range(9)] for _ in range(110)]
v_s = [[nv() for _ in range(9)] for _ in range(110)]
H = lambda r,c: h_s[r*10+c]; Vv = lambda r,c: v_s[r*11+c]
def eo(l):
    sat.add_clause(l)
    if len(l)<=9:
        for i in range(len(l)):
            for j in range(i): sat.add_clause([-l[i],-l[j]])
    else:
        e=CardEnc.atmost(l,1,top_id=top[0],encoding=EncType.seqcounter)
        top[0]=max(top[0],e.nv)
        for c in e.clauses: sat.add_clause(c)
for a in h_s+v_s: eo(a)
for c in range(10):
    for q in (H(0,c),H(10,c),Vv(c,0),Vv(c,10)): sat.add_clause([q[0]])
for i in range(100):
    eo(x[i]); eo([x[j][i] for j in range(100)])
    for p in range(100):
        r,c = divmod(p,10)
        for q,cand in zip((H(r,c),Vv(r,c),H(r+1,c),Vv(r,c+1)),stones[i]
['cand']):
            sat.add_clause([-x[i][p]]+[q[k] for k,_ in cand])
sols = []
while len(sols)<20 and sat.solve():
    m=set(l for l in sat.get_model() if l>0)
10 / 13

    g=[next(i for i in range(100) if x[i][p] in m) for p in range(100)]
    sols.append(g); sat.add_clause([-x[g[p]][p] for p in range(100)])
# Find correct solution
for g in sols:
    b = b''.join(stones[g[p]]['rec'] for p in range(100))
    try: j = json.loads(b[2:2+int.from_bytes(b[:2],'big')].decode('utf-8'))
    except: continue
    serials = [stones[g[p]]['ser'] for p in range(100)]
    if hashlib.sha256(json.dumps(serials,separators=
(',',':')).encode()).hexdigest() == j['wall_sha256']:
        break
# Step 7: Broken-profile DP
T = [[stones[g[r*10+c]] for c in range(10)] for r in range(10)]
def seam(r,c,d):
    a,b = ((T[r][c],2),(T[r+1][c],0)) if d else ((T[r][c],3),(T[r][c+1],1))
    q = set(i for i,_ in a[0]['cand'][a[1]]) & set(i for i,_ in b[0]['cand']
[b[1]])
    return q.pop()
INF=10**9; dp=np.full((1024,25,11,7),INF,np.int64); dp[0,0,0,0]=0; ch=[]
for p in range(100):
    r,c=divmod(p,10); nd=np.full_like(dp,INF);
cc=np.zeros(dp.shape,np.uint8); tr={}
    for d in (0,1):
        if (d==0 and c==9) or (d==1 and r==9): continue
        a,b = (T[r][c],T[r+1][c]) if d else (T[r][c],T[r][c+1])
        sid=seam(r,c,d); cost=a['cost'][2]+b['cost'][0] if d else a['cost']
[3]+b['cost'][1]
        tr[d]=(cost,(sid*(r+1)+3*(c+1)+(7 if d else 1))%11,
((a['ser']^b['ser'])+sid*(c+1)+7*r)%7)
    for m in range(1024):
        src=dp[m]
        if src.min()>=INF: continue
        if m>>c&1: opts=[(m^(1<<c),1,None)]
        else:
            opts=[]
            if 1 in tr: opts.append((m|1<<c,3,1))
            if 0 in tr and not m>>(c+1)&1: opts.append((m|1<<(c+1),2,0))
        for nm,code,d in opts:
            arr=src
            if d is not None:
11 / 13

                w,dx,dy=tr[d]; arr=np.roll(np.roll(src,dx,1),dy,2)+w
                if d==1: arr=np.concatenate([np.full((1,11,7),INF),arr[:-1]])
            better=arr<nd[nm]; nd[nm][better]=arr[better]; cc[nm]
[better]=code
    nd[nd>INF]=INF; dp=nd; ch.append((cc,tr))
m,v,x,y=0,24,7,3; out=[]
for p in range(99,-1,-1):
    r,c=divmod(p,10); cc_arr,tr=ch[p]; k=cc_arr[m,v,x,y]
    if k==1: m|=1<<c
    else:
        d=int(k==3); w,dx,dy=tr[d]; m^=1<<(c if d else c+1); v-=d; x=(x-
dx)%11; y=(y-dy)%7
        o=T[r+d][c+1-d]; out.append([r,c,'RD'[d],T[r][c]
['ser'],o['ser'],seam(r,c,d)])
material=out[::-1]
# Decrypt
key=hashlib.sha256(json.dumps(material,separators=
(',',':')).encode()).digest()
ct=bytes.fromhex(j['sealed']['ciphertext'])
ks=b''.join(hmac.new(key,i.to_bytes(4,'big'),hashlib.sha256).digest() for i
in range(len(ct)//32+1))
pt=bytes(a^b for a,b in zip(ct,ks))
payload=json.loads(zlib.decompress(pt))
# Step 8: CP-SAT optimisation
ct2=bytes.fromhex(payload['sealed']['ciphertext'])
mod=cp_model.CpModel(); bits=[mod.NewBoolVar(f'b{i}') for i in range(50)]
mod.Add(sum(bits)==payload['ones']); k=mod.NewIntVar(0,80,'k')
mod.Add(sum((i+1)*v for i,v in enumerate(bits))==17*k+payload['residue'])
costs=[]
for u,v,p,w in payload['observations']:
    d=mod.NewBoolVar(''); costs.append(w*d)
    for x in (0,1):
        for y in (0,1):
            mod.Add(d==(x^y^p)).OnlyEnforceIf(
                [bits[u] if x else bits[u].Not(), bits[v] if y else
bits[v].Not()])
mod.Minimize(sum(costs))
slv=cp_model.CpSolver(); slv.parameters.max_time_in_seconds=400;
slv.Solve(mod)
sol=[slv.Value(v) for v in bits]
12 / 13

# Final decrypt
key=hashlib.sha256(json.dumps(sol,separators=(',',':')).encode()).digest()
ks=b''.join(hmac.new(key,i.to_bytes(4,'big'),hashlib.sha256).digest() for i
in range(len(ct2)//32+1))
flag=bytes(a^b for a,b in zip(ct2,ks)).decode()
print(f'FLAG: {flag}')
13 / 13
