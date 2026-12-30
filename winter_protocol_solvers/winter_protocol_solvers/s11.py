import json,hashlib,random,zlib
from collections import Counter
from sympy import Matrix
d=json.load(open('r11.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']}
cal=ob['calibration.json'];cap=ob['capture.json'];q=cal['modulus']
perms=Counter()
for lab in cal['channel_labels']:
    pos={v:i for i,v in enumerate(lab['canonical'])};perms[tuple(pos.get(v,-1) for v in lab['exported'])]+=1
perm=perms.most_common(1)[0][0];print(perms.most_common(2))  # exported[j]=canon[perm[j]]
def unp(e):
    c=[0]*6
    for j in range(6): c[perm[j]]=e[j]
    return c
S=[(s['id'],s['stimulus'],unp(s['exported'])) for s in cal['samples']];print(len(S))
def solve(sub):
    X=Matrix([s[1]+[1] for s in sub]);Y=Matrix([s[2] for s in sub])
    try: M=(X.inv_mod(q)*Y).applyfunc(lambda v:v%q)
    except Exception: return None
    return M # 7x6: y=[x,1]M
random.seed(0)
while True:
    M=solve(random.sample(S,7))
    if M is None: continue
    bad=[s[0] for s in S if list((Matrix([s[1]+[1]])*M).applyfunc(lambda v:v%q))!=s[2]]
    if len(bad)==cal['sample_faults']: break
A=M[:6,:];b=M[6,:];Ai=A.inv_mod(q)
prev=Matrix([cap['initial_feedback']]);pt=[]
for blk in cap['blocks']:
    y=Matrix([unp(blk)]);x=((y-b)*Ai-prev).applyfunc(lambda v:v%q);pt+=list(x);prev=y
msg=''.join(cap['alphabet'][v] for v in pt);print(msg,zlib.crc32(msg.encode())==cap['crc32'])
a1=msg+'|'+','.join(sorted(bad))
o=d['cases'][1]['observations'][0]['json'];p=257
cs=Counter()
for s in o['probes']:
    rows=[s[i:i+9] for i in range(len(s)-9)];rhs=[s[i+9] for i in range(len(s)-9)]
    try:
        co=(Matrix(rows[:9]).inv_mod(p)*Matrix(rhs[:9])).applyfunc(lambda v:v%p)
        co=tuple(co)
        if all(sum(a*b for a,b in zip(co,r))%p==y for r,y in zip(rows,rhs)): cs[co]+=1
    except Exception as e: pass
print(cs.most_common(2));co=cs.most_common(1)[0][0]
t=list(o['terminal'])
c1=','.join(map(str,t[:9]))
# backward to start of length-120
seq=list(t)
inv0=pow(co[0],-1,p)
while len(seq)<120:
    # s[n+9]=sum co[i]*s[n+i] -> s[n]=(s[n+9]-sum_{i>=1}co[i]s[n+i])/co[0]
    v=(seq[8]-sum(co[i]*seq[i-1] for i in range(1,9)))*inv0%p;seq.insert(0,v)
c2=','.join(map(str,seq[:9]))
for cc in (c1,c2): print(cc,hashlib.sha256(cc.encode()).hexdigest()==o['answer_sha256'])
a2=[cc for cc in (c1,c2) if hashlib.sha256(cc.encode()).hexdigest()==o['answer_sha256']][0]
print(a1);open('ans11.txt','w').write(a1+'\n'+a2)
