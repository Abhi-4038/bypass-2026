import json,itertools,zlib
import numpy as np
from collections import Counter
d=json.load(open('r39.json'));o=d['cases'][0]['observations'][0]['json'];G=np.array(o['global'])
out=[]
for sc in sorted(o['scans'],key=lambda s:s['id']):
    L=np.array(sc['points']);best=None
    for perm in itertools.permutations(range(3)):
        for sg in itertools.product((1,-1),repeat=3):
            R=L[:,list(perm)]*np.array(sg)
            diff=(G[:,None,:]-R[None,:,:]).reshape(-1,3);cn=Counter(map(tuple,diff));t,k=cn.most_common(1)[0]
            if best is None or k>best[0]: best=(k,perm,sg,t)
    k,perm,sg,t=best;print(sc['id'],k)
    out.append(f"{sc['id']}:"+','.join(map(str,list(perm)+list(sg)+[int(v) for v in t])))
a1=';'.join(out)
o=d['cases'][1]['observations'][0]['json'];AL=o['alphabet'];n=o['original_length']
def ed(a,b):
    D=list(range(len(b)+1))
    for i in range(1,len(a)+1):
        prev=D[0];D[0]=i
        for j in range(1,len(b)+1):
            cur=D[j];D[j]=min(D[j]+1,D[j-1]+1,prev+(a[i-1]!=b[j-1]));prev=cur
    return D[-1]
def solve(cp,crc):
    # candidates: from each 24-length copy delete one char; 22-length copy insert? use 24-length + vote
    cands=Counter()
    for c in cp:
        if len(c)==n+1:
            for i in range(len(c)): cands[c[:i]+c[i+1:]]+=1
    # refine: for top candidates, try single substitutions to satisfy all
    seen=set()
    for base,_ in cands.most_common(60):
        for s in [base]+[base[:i]+ch+base[i+1:] for i in range(n) for ch in AL]:
            if s in seen: continue
            seen.add(s)
            if zlib.crc32(s.encode())==crc and all(ed(s,c)<=2 for c in cp): return s
    # also 22-length copies: insert
    for c in cp:
        if len(c)==n-1:
            for i in range(n):
                for ch in AL:
                    s=c[:i]+ch+c[i:]
                    for t in [s]+[s[:k]+ch2+s[k+1:] for k in range(n) for ch2 in AL]:
                        if zlib.crc32(t.encode())==crc and all(ed(t,x)<=2 for x in cp): return t
    return None
res={}
for r in o['records']:
    s=solve(r['copies'],r['crc32']);print(r['index'],s);res[r['index']]=s
a2=''.join(res[k] for k in sorted(res))
open('ans39.txt','w').write(a1+'\n'+a2)
