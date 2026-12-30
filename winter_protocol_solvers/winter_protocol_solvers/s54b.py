import json,heapq
d=json.load(open('r54.json'));c=d['cases'][1];ob={x['name']:x['json'] for x in c['observations']}
ge=ob['gate-experiments.json'];o=ob['network.json'];lo,hi=ge['period_range']
sched={}
for g in ge['gates']:
    S=[]
    for p in range(lo,hi+1):
        for a in range(p):
            for s in range(1,p):
                bad=sum(((t-a)%p<s)!=bool(v) for t,v in g['observations'])
                if bad==g['faults']: S.append((p,a,s))
    if len(S)!=1: print(g['gate'],S)
    sched[g['gate']]=S[0]
gs=';'.join(f'{k}:{p},{a},{s}' for k,(p,a,s) in sorted(sched.items()))
N=o['nodes'];start,goal=N[0],N[-1];cp1,cp2=o['checkpoints']
out={}
for e in o['edges']: out.setdefault(e[1],[]).append(e)
colors=sorted({e[7] for e in o['edges']});full=0
for cc in colors: full|=1<<cc
print(colors)
def dep(t,g):
    p,a,s=sched[g]
    while (t-a)%p>=s: t+=1
    return t
def run(ordered):
    pq=[(0,0,(start,),'',start,0,0,-1,0,0,0)];seen=set()
    while pq:
        cost,t,path,vid,u,e_,r_,lc,mask,stg,vu=heapq.heappop(pq)
        done=(stg==2) if ordered else (stg==3)
        if u==goal and done and vu and mask==full: return (cost,t,path,vid)
        key=(u,t,e_,r_,lc,mask,stg,vu)
        if key in seen: continue
        seen.add(key)
        for e in out.get(u,[]):
            eid,_,v,toll,dur,en,rk,col,g=e
            if e_+en>o['energy'] or r_+rk>o['risk']: continue
            td=dep(t,g);ta=td+dur
            if ta>o['deadline']: continue
            fee=o['change_fee'] if lc!=-1 and lc!=col else 0
            if ordered:
                ns=stg
                if ns==0 and v==cp1: ns=1
                elif ns==1 and v==cp2: ns=2
                hv=stg>=1
            else:
                ns=stg|(1 if v==cp1 else 0)|(2 if v==cp2 else 0);hv=stg&1
            opts=[(toll,vu,vid)]
            if not vu and hv and col==o['permit_color']: opts.append((max(0,toll-o['permit_discount']),1,eid))
            for tl,nvu,nvid in opts:
                heapq.heappush(pq,(cost+tl+fee,ta,path+(v,),nvid,v,e_+en,r_+rk,col,mask|(1<<col),ns,nvu))
for ordered in (True,False):
    res=run(ordered);print(ordered,res)
res=run(True)
a2=gs+'|'+'>'.join(res[2])+f'|{res[3]}|{res[0]}|{res[1]}';print(a2)
open('ans54.txt','w').write(open('a54a.txt').read()+'\n'+a2)
