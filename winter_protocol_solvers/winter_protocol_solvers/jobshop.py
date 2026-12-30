import json,sys
def solve(jobs,M):
    J=len(jobs);nops=sum(map(len,jobs))
    best=[10**9,None]
    def lb(nxt,jr,mr):
        b=max(max(jr),max(mr))
        for j in range(J):
            b=max(b,jr[j]+sum(d for m,d in jobs[j][nxt[j]:]))
        rem=[0]*M
        for j in range(J):
            for m,d in jobs[j][nxt[j]:]: rem[m]+=d
        for m in range(M): b=max(b,mr[m]+rem[m])
        return b
    def dfs(nxt,jr,mr,seq,strict):
        l=lb(nxt,jr,mr)
        if l>best[0] or (strict and l>=best[0]): return
        if len(seq)==nops:
            ms=max(jr)
            if ms<best[0] or (ms==best[0] and (best[1] is None or seq<best[1])): best[0]=ms;best[1]=list(seq)
            return
        for j in range(J):
            if nxt[j]<len(jobs[j]):
                m,dd=jobs[j][nxt[j]];st=max(jr[j],mr[m]);e=st+dd
                o1,o2=jr[j],mr[m];jr[j]=e;mr[m]=e;nxt[j]+=1;seq.append(j)
                dfs(nxt,jr,mr,seq,strict and best[1] is not None and False)
                seq.pop();nxt[j]-=1;jr[j]=o1;mr[m]=o2
    # pass1: minimal makespan via strict pruning
    import functools
    def dfs1(nxt,jr,mr,cnt):
        if lb(nxt,jr,mr)>=best[0]: return
        if cnt==nops: best[0]=max(jr);return
        for j in range(J):
            if nxt[j]<len(jobs[j]):
                m,dd=jobs[j][nxt[j]];e=max(jr[j],mr[m])+dd
                o1,o2=jr[j],mr[m];jr[j]=e;mr[m]=e;nxt[j]+=1
                dfs1(nxt,jr,mr,cnt+1);nxt[j]-=1;jr[j]=o1;mr[m]=o2
    dfs1([0]*J,[0]*J,[0]*M,0)
    opt=best[0]
    # pass2: lexicographically first sequence reaching opt
    res=[None]
    def dfs2(nxt,jr,mr,seq):
        if res[0] or lb(nxt,jr,mr)>opt: return
        if len(seq)==nops: res[0]=list(seq);return
        for j in range(J):
            if nxt[j]<len(jobs[j]):
                m,dd=jobs[j][nxt[j]];e=max(jr[j],mr[m])+dd
                o1,o2=jr[j],mr[m];jr[j]=e;mr[m]=e;nxt[j]+=1;seq.append(j)
                dfs2(nxt,jr,mr,seq);seq.pop();nxt[j]-=1;jr[j]=o1;mr[m]=o2
                if res[0]: return
    dfs2([0]*J,[0]*J,[0]*M,[])
    return opt,res[0]
if __name__=='__main__':
    d=json.load(open('r3.json'));o=d['cases'][1]['observations'][0]['json']
    opt,seq=solve(o['jobs'],o['machines']);print(f'{opt}|'+','.join(map(str,seq)))
