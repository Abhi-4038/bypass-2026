import json,hashlib
d=json.load(open('r52.json'))
o=d['cases'][0]['observations'][0]['json'];T=o['terminals'];n=len(T);S=o['symbols'];B={}
for i in range(n):
    for X in S: B[(i,i+1,X)]=(o['leaf_costs'][X][T[i]],f'{X}({T[i]})')
for L in range(2,n+1):
    for i in range(n-L+1):
        j=i+L
        for X,l,r,cst in o['rules']:
            for k in range(i+1,j):
                if (i,k,l) in B and (k,j,r) in B:
                    cand=(cst+B[(i,k,l)][0]+B[(k,j,r)][0],f'{X}({B[(i,k,l)][1]},{B[(k,j,r)][1]})')
                    if (i,j,X) not in B or cand<B[(i,j,X)]: B[(i,j,X)]=cand
r=B[(0,n,o['root'])];a1=f'{r[0]}|{r[1]}'
o=d['cases'][1]['observations'][0]['json'];Tt={(s,i):(out,nx) for s,i,out,nx in o['probes']};st=0;inp=''
for out in o['target']:
    i=[i for (s,i),(oo,nx) in Tt.items() if s==st and oo==out][0];inp+=str(i);st=Tt[(st,i)][1]
print(hashlib.sha256(inp.encode()).hexdigest()==o['answer_sha256'])
open('ans52.txt','w').write(a1+'\n'+inp)
