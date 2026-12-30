import json,hashlib,random,zlib
from collections import Counter
from sympy import Matrix
d=json.load(open('r51.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']}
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
open('a51a.txt','w').write(msg+'|'+','.join(sorted(bad)))
