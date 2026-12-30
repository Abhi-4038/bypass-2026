import json,hashlib,base64,sys
import numpy as np
def ppm(b):
    parts=b.split(maxsplit=4); w,h=int(parts[1]),int(parts[2])
    return np.frombuffer(parts[4][:w*h*3],dtype=np.uint8).reshape(h,w,3).astype(int)
def edges(im):
    n=im.shape[0]
    T=im[0,1:n-1];R=im[1:n-1,n-1];B=im[n-1,1:n-1][::-1];L=im[1:n-1,0][::-1]
    return [T,R,B,L]
def solve(case,maxsol=2):
    obs=case['observations'];card=[o['json'] for o in obs if o['name'].endswith('card.json')][0]
    N=card['size'];th=card['threshold'];anchor=card['anchor']
    tiles={o['name'].split('/')[-1].rsplit('.',1)[0]:edges(ppm(base64.b64decode(o['base64']))) for o in obs if 'base64' in o}
    ids=list(tiles)
    dark={t:[bool((e<=6).all()) for e in tiles[t]] for t in ids}
    def rot(t,k): e=tiles[t]; return [e[(i-k)%4] for i in range(4)]
    def rd(t,k): d=dark[t]; return [d[(i-k)%4] for i in range(4)]
    E={(t,k):rot(t,k) for t in ids for k in range(4)}
    D={(t,k):rd(t,k) for t in ids for k in range(4)}
    def dist(e1,e2): return int(np.abs(e1-e2[::-1]).sum())
    sols=[];grid=[None]*(N*N);used=set()
    def ok(pos,tk):
        r,c=divmod(pos,N);d=D[tk];e=E[tk]
        need=[r==0,c==N-1,r==N-1,c==0]
        if d!=need: return False
        if c>0:
            l=grid[pos-1]
            if dist(E[l][1],e[3])>th: return False
        if r>0:
            u=grid[pos-N]
            if dist(E[u][2],e[0])>th: return False
        return True
    def bt(pos):
        if len(sols)>=maxsol: return
        if pos==N*N: sols.append(list(grid));return
        cands=[anchor] if pos==0 else [t for t in ids if t not in used]
        for t in cands:
            for k in range(4):
                if ok(pos,(t,k)):
                    grid[pos]=(t,k);used.add(t);bt(pos+1);used.discard(t)
        grid[pos]=None
    bt(0)
    return [','.join(f'{t}:{k}' for t,k in s) for s in sols]
if __name__=='__main__':
    d=json.load(open(sys.argv[1]));c=d['cases'][int(sys.argv[2])]
    h=c['observations'][0].get('json',{}).get('answer_sha256') or c.get('answer_sha256')
    for s in solve(c): print(s[:200], hashlib.sha256(s.encode()).hexdigest())
    print(json.dumps({k:v for k,v in c.items() if k not in('observations','specification')}))
