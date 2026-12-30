import json,heapq
d=json.load(open('r26.json'));o=d['cases'][0]['observations'][0]['json'];G=o['rows'];TL=o['time_limit']
H,W=len(G),len(G[0])
for r in range(H):
    for c in range(W):
        if G[r][c]=='S': S=(r,c)
mv={'D':(1,0),'L':(0,-1),'R':(0,1),'U':(-1,0)}
# state: r,c,keysPicked(3 bits),doorsOpen(3),bits(4)
st0=(S[0],S[1],0,0,0)
pq=[(0,'',st0)];seen=set();res=None
while pq:
    t,s,st=heapq.heappop(pq)
    if (st,t) in seen: continue
    seen.add((st,t))
    r,c,kp,do,bt=st
    if G[r][c]=='X': res=(t,s);break
    for m in 'DLRUW':
        if m=='W':
            nt=t+1
            if nt<=TL: heapq.heappush(pq,(nt,s+'W',st))
            continue
        nr,nc=r+mv[m][0],c+mv[m][1];ch=G[nr][nc]
        if ch=='#': continue
        nt=t+(3 if ch=='~' else 1)
        if nt>TL: continue
        nkp,ndo,nbt=kp,do,bt
        if ch in 'abc': nkp|=1<<'abc'.index(ch)
        if ch in 'ABC':
            i='ABC'.index(ch)
            if not do>>i&1:
                if not kp>>i&1: continue
                ndo|=1<<i
        if ch in '1234': nbt^=1<<(int(ch)-1)
        if ch=='!' and bt!=15: continue
        if ch=='%' and (bt&5)!=5: continue
        if ch=='?' and nt%5 not in (0,1): continue
        if ch=='X' and not (kp==7 and do==7 and bt==15): continue
        heapq.heappush(pq,(nt,s+m,(nr,nc,nkp,ndo,nbt)))
print(res);open('a26a.txt','w').write(f'{res[0]}|{res[1]}')
