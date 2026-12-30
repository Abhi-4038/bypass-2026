import json
from ortools.sat.python import cp_model
d=json.load(open('r15.json'));o=d['cases'][1]['observations'][0]['json'];It=o['items']
m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in It]
m.Add(sum(i['mass']*v for i,v in zip(It,x))==o['total_mass']);m.Add(sum(i['flux']*v for i,v in zip(It,x))==o['total_flux'])
for k,cn in enumerate(o['class_counts']): m.Add(sum(v for i,v in zip(It,x) if i['class']==k)==cn)
s=cp_model.CpSolver();s.parameters.num_workers=8;print(s.Solve(m))
a=','.join(sorted(i['id'] for i,v in zip(It,x) if s.Value(v)));print(a)
open('ans15.txt','w').write(open('a15a.txt').read()+'\n'+a)
