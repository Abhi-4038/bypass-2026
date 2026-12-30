import sys,json
from base import *
n=int(sys.argv[1]);prev=open(f'ans{n-1}.txt').read()
d=json.loads(dec(n,prev));json.dump(d,open(f'r{n}.json','w'))
for i,c in enumerate(d['cases']):
    print('###',i,c['record']);print(c['specification'])
    for o in c['observations']:
        if 'json' in o:
            j=o['json']
            if isinstance(j,dict):
                for k,v in j.items(): print('  ',o['name'],k,str(v)[:250])
            else: print('  ',o['name'],str(j)[:300])
        else: print('  ',o['name'],{k:str(v)[:200] for k,v in o.items() if k!='name'})
