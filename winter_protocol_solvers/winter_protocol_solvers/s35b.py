import json,sys
d=json.load(open('r35.json'));o=d['cases'][1]['observations'][0]['json'];W,H=o['width'],o['height']
holes={tuple(h) for h in o['holes']};cells={(x,y) for x in range(W) for y in range(H)}-holes
P=o['pieces'];A={k:tuple(v) for k,v in o['anchors'].items()}
print(len(cells),sum(len(v) for v in P.values()),len(P))
def orients(sh):
    res=set()
    for r in range(4):
        for f in (0,1):
            pts=[]
            for x,y in sh:
                if f: x=-x
                for _ in range(r): x,y=-y,x
                pts.append((x,y))
            mx=min(p[0] for p in pts);my=min(p[1] for p in pts)
            res.add(tuple(sorted((x-mx,y-my) for x,y in pts)))
    return res
pl={}
for k,sh in P.items():
    L=[]
    for o_ in orients(sh):
        for dx in range(W):
            for dy in range(H):
                c=frozenset((x+dx,y+dy) for x,y in o_)
                if c<=cells and A[k] in c: L.append(c)
    pl[k]=list(set(L))
print({k:len(v) for k,v in pl.items()})
sols=[]
order=sorted(P,key=lambda k:len(pl[k]))
def dfs(i,used,asg):
    if len(sols)>1: return
    if i==len(order):
        if used==cells: sols.append(dict(asg))
        return
    k=order[i]
    for c in pl[k]:
        if not (c&used):
            asg[k]=c;dfs(i+1,used|c,asg)
    asg.pop(k,None)
dfs(0,frozenset(),{})
print(len(sols))
s=sols[0]
a2='|'.join(f'{k}:'+','.join(f'{x}.{y}' for x,y in sorted(s[k],key=lambda p:(p[1],p[0]))) for k in sorted(P))
open('a35b.txt','w').write(a2);print(a2[:200])
