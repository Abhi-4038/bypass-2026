import json,heapq,itertools
d=json.load(open('r51.json'))
# cargo
# transit
o=d['cases'][1]['observations'][0]['json']
N=o['nodes'];start,goal=N[0],N[-1];cp1,cp2=o['checkpoints']
out={}
for e in o['edges']: out.setdefault(e[1],[]).append(e)
colors=sorted({e[7] for e in o['edges']});full=0
for c in colors: full|=1<<c
def dep(t,per,ph,sp):
    while (t-ph)%per>=sp: t+=1
    return t
st0=1 if start==cp1 else 0
pq=[(0,0,(start,),'',start,0,0,0,-1,0,st0,0)]
seen=set();res=None
while pq:
    cost,t,path,vid,u,e_,r_,_,lc,mask,stg,vu=heapq.heappop(pq)
    if u==goal and stg==2 and vu and mask==full: res=(cost,t,path,vid);break
    key=(u,t,e_,r_,lc,mask,stg,vu)
    if key in seen: continue
    seen.add(key)
    for e in out.get(u,[]):
        eid,_,v,toll,dur,en,rk,col,per,ph,sp=e
        if e_+en>o['energy'] or r_+rk>o['risk']: continue
        td=dep(t,per,ph,sp);ta=td+dur
        if ta>o['deadline']: continue
        fee=o['change_fee'] if lc!=-1 and lc!=col else 0
        ns=stg
        if ns==0 and v==cp1: ns=1
        elif ns==1 and v==cp2: ns=2
        opts=[(toll,vu,vid)]
        if not vu and stg>=1 and col==o['permit_color']: opts.append((max(0,toll-o['permit_discount']),1,eid))
        for tl,nvu,nvid in opts:
            heapq.heappush(pq,(cost+tl+fee,ta,path+(v,),nvid,v,e_+en,r_+rk,0,col,mask|(1<<col),ns,nvu))
print(res)
a2='>'.join(res[2])+f'|{res[3]}|{res[0]}|{res[1]}';print(a2)
open('ans51.txt','w').write(open('a51a.txt').read()+'\n'+a2)
