import json,hashlib,itertools
from collections import Counter,defaultdict
d=json.load(open('r47.json'));o=d['cases'][0]['observations'][0]['json'];P=o['probes'];B=7
pi=[]
for j in range(B):
    good=[]
    for i in range(B):
        mp={};ok=True
        for a,b in P:
            for k in range(0,len(a),B):
                x,y=a[k+i],b[k+j]
                if mp.setdefault(x,y)!=y: ok=False;break
            if not ok: break
        if ok and len(set(mp.values()))==len(mp): good.append(i)
    pi.append(good)
print(pi)
pi=[g[0] for g in pi];S={}
for a,b in P:
    for k in range(0,len(a),B):
        for j in range(B): S[a[k+pi[j]]]=b[k+j]
inv={v:k for k,v in S.items()};print(len(S))
t=o['target'];msg=''
for k in range(0,len(t),B):
    blk=[None]*B
    for j in range(B): blk[pi[j]]=inv.get(t[k+j],'?')
    msg+=''.join(blk)
msg=msg[:o['length']];print(msg,hashlib.sha256(msg.encode()).hexdigest()==o['answer_sha256'])
c=d['cases'][1];ob={x['name']:x['json'] for x in c['observations']};H=ob['headers.json']
off={m:Counter(x['raw']-x['trusted'] for x in H['clock_calibration'] if x['medium']==m).most_common(1)[0] for m in ('amber','obsidian')};print(off)
AM=[(f['raw_time']-off['amber'][0],f['fragment']) for f in ob['amber.json']['fragments']];OB=[(f['raw_time']-off['obsidian'][0],f['fragment']) for f in ob['obsidian.json']['fragments']]
valid=[]
for h in H['headers']:
    for ta,fa in AM:
        if abs(ta-h['time'])>2: continue
        for tb,fb in OB:
            if abs(tb-h['time'])>2: continue
            pl=fa+fb;dg=hashlib.sha256(f"{h['id']}|{h['sequence']}|{h['time']}|{pl}|{h['parent']}".encode()).hexdigest()
            if dg==h['digest']: valid.append((h['sequence'],h['parent'],h['digest'],h['id'],pl))
valid=list(set(valid));print(len(valid),len(H['headers']))
by=defaultdict(list)
for v in valid: by[(v[0],v[1])].append(v)
sols=[]
def dfs(seq,par,ch):
    if seq==H['records']:
        if par==H['terminal']: sols.append(list(ch))
        return
    for v in by.get((seq,par),[]): dfs(seq+1,v[2],ch+[v])
dfs(0,H['genesis'],[]);print(len(sols))
ch=sols[0];a2=','.join(v[3] for v in ch)+'|'+hashlib.sha256(''.join(v[4] for v in ch).encode()).hexdigest()
open('ans47.txt','w').write(msg+'\n'+a2)
