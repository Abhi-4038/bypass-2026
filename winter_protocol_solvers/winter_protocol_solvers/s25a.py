import json,sys
from collections import Counter
sys.setrecursionlimit(100000)
d=json.load(open('r25.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']};sr=ob['short-reads.json'];br=ob['paired-reads.json']['bridges']
print(len(sr['reads']),len(br),{k:v for k,v in sr.items() if k!='reads'})
tr=str.maketrans('ACGT','TGCA');rc=lambda s:s.translate(tr)[::-1];can=lambda s:min(s,rc(s))
cn=Counter(can(r) for r in sr['reads']);mult={k:round(v/sr['nominal_depth']) for k,v in cn.items()};mult={k:v for k,v in mult.items() if v>0}
print(sum(mult.values()),sr['length'],Counter(mult.values()))
L=sr['length'];K=sr['k']
anc=sr['anchor']
# count branching
def nexts(s,rem):
    return [s[1:]+ch for ch in 'ACGT' if rem.get(can(s[1:]+ch),0)>0]
pairs=[(b['left'],b['right'],b['start_distance']) for b in br]
def check_pairs(seq):
    S=seq+seq[:200]
    for l,r,dd in pairs:
        ok=False
        for a,b in ((l,r),(rc(r),rc(l))):
            p=S.find(a)
            while p!=-1 and p<L:
                if S[p+dd:p+dd+K]==b: ok=True;break
                p=S.find(a,p+1)
            if ok: break
        if not ok: return False
    return True
sols=[];cnt=[0]
def dfs(seq,cur,rem,n):
    if len(sols)>3: return
    if n==L:
        # closure: last windows wrap: check that wrap windows equal anchor start
        if seq[-(K-1):]+seq[0]==seq[-(K-1):]+anc[0] and seq[:K]==anc:
            s=seq[:L]
            # verify all windows circular
            S=s+s[:K];cc=Counter(can(S[i:i+K]) for i in range(L))
            if cc==Counter(mult) and check_pairs(s): sols.append(s)
        return
    nx=nexts(cur,rem)
    for w in nx:
        cw=can(w);rem[cw]-=1
        dfs(seq+w[-1],w,rem,n+1)
        rem[cw]+=1
rem=dict(mult);rem[can(anc)]-=1
dfs(anc,anc,rem,1)
print(len(sols))
open('ans25.txt','w').write(sols[0]+'\n'+open('a25b.txt').read())
