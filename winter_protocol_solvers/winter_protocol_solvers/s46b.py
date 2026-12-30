import json
from collections import Counter,defaultdict
d=json.load(open('r46.json'));c=d['cases'][1];ob={x['name']:x['json'] for x in c['observations']}
bal=ob['balances.json'];cl=ob['clearing.json'];me=ob['merchant.json']
off={}
for t in {x['terminal'] for x in cl['clock_calibration']}:
    off[t]=Counter(x['raw']-x['trusted'] for x in cl['clock_calibration'] if x['terminal']==t).most_common(1)[0][0]
def dedup(L):
    seen={};
    for x in L:
        k=x['id']
        if k in seen: assert seen[k]==x,(seen[k],x)
        else: seen[k]=x
    return list(seen.values())
P=dedup(me['events']);Cc=dedup(cl['credits']);R=dedup(me['refunds']);print(len(P),len(Cc),len(R))
rates=cl['rates']
conv=lambda r,a:(2*rates[r][0]*a+rates[r][1])//(2*rates[r][1])
gp=defaultdict(list);gc=defaultdict(list)
for p in P: gp[(p['terminal'],p['auth'],p['rate'],conv(p['rate'],p['minor']))].append(p)
for x in Cc: x['ct']=x['raw_time']-off[x['terminal']];gc[(x['terminal'],x['auth'],x['rate'],x['settled_minor'])].append(x)
dest={};bad=0
for k,ps in gp.items():
    cs=gc.get(k,[]);ps.sort(key=lambda p:(p['time'],p['id']));cs.sort(key=lambda x:(x['ct'],x['id']))
    assert len(ps)==len(cs),k
    for p,x in zip(ps,cs):
        if x['ct']-p['time'] not in (0,1): bad+=1
        dest[p['id']]=x['destination']
print('timebad',bad,sum(len(v)>1 for v in gp.values()))
B=dict(bal['opening']);pid={p['id']:p for p in P}
for p in P:
    B[p['source']]-=p['minor'];B[dest[p['id']]]+=conv(p['rate'],p['minor'])
for r in R:
    p=pid[r['payment']];B[p['source']]+=r['minor'];B[dest[p['id']]]-=conv(p['rate'],r['minor'])
diff={k:bal['reported_close'][k]-B[k] for k in B if bal['reported_close'][k]!=B[k]};print(len(diff))
a=','.join(f'{k}:{v}' for k,v in sorted(diff.items()));print(a)
open('ans46.txt','w').write(open('a46a.txt').read()+'\n'+a)
