import json,zlib,hashlib
from sympy import Matrix
d=json.load(open('r40.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']};cap=ob['capture.json'];kn=ob['known-experiments.json']
par=lambda v:bin(v).count('1')&1
def enc_ch(bits,m,pol):
    h=0;out=[]
    for b in bits:
        x=(h<<1)|b;out.append(par(x&m)^pol);h=x&15
    return out
tr=[([int(ch) for ch in t['input']],[int(ch) for ch in t['output']]) for t in kn['training']]
M=[];Pl=[]
for chn in range(3):
    best=None
    for m in range(1,32):
        for pol in (0,1):
            e=sum(sum(a!=b for a,b in zip(enc_ch(i,m,pol),o[chn::3])) for i,o in tr)
            if best is None or e<best[0]: best=(e,m,pol)
    print(chn,best);M.append(best[1]);Pl.append(best[2])
r=[int(ch) for ch in cap['encoded']];T=len(r)//3
INF=10**9;cost=[0]+[INF]*15;bp=[]
for t in range(T):
    nc=[INF]*16;b_=[None]*16
    for h in range(16):
        if cost[h]>=INF: continue
        for b in (0,1):
            x=(h<<1)|b;o=[par(x&M[k])^Pl[k] for k in range(3)];e=sum(a!=bb for a,bb in zip(o,r[3*t:3*t+3]));nh=x&15
            if cost[h]+e<nc[nh]: nc[nh]=cost[h]+e;b_[nh]=(h,b)
    cost=nc;bp.append(b_)
h=0;bits=[]
for t in reversed(range(T)):
    ph,b=bp[t][h];bits.append(b);h=ph
bits=bits[::-1][:-4];by=bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))
print(len(by),cost[0],zlib.crc32(by[:-4])==int.from_bytes(by[-4:],'big'))
a1=by[:-4].decode()+'|'+','.join(map(str,M))+'|'+''.join(map(str,Pl))
o=d['cases'][1]['observations'][0]['json'];p=o['p'];n=17
x,y=o['probes'][0]
A=Matrix([[x[(i-j)%n] for j in range(n)] for i in range(n)]);k=list((A.inv_mod(p)*Matrix(y)).applyfunc(lambda v:v%p))
ok=[all(sum(k[j]*xx[(i-j)%n] for j in range(n))%p==yy[i] for i in range(n)) for xx,yy in o['probes']];print(ok)
K=Matrix([[k[(i-j)%n] for j in range(n)] for i in range(n)]).inv_mod(p)
msg=b''.join(bytes(list((K*Matrix(t)).applyfunc(lambda v:v%p))) for t in o['target']).rstrip(b'\0')
print(msg,hashlib.sha256(msg).hexdigest()==o['answer_sha256'])
open('ans40.txt','w').write(a1+'\n'+msg.decode())
