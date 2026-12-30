import json,base64,zlib,hashlib
from ortools.graph.python import min_cost_flow
d=json.load(open('r17.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']};card=ob['card.json']
mp={}
for e in card['examples']:
    std=base64.b32encode(bytes.fromhex(e['raw'])).decode().rstrip('=')
    for a,b in zip(e['encoded'],std): assert mp.get(a,b)==b;mp[a]=b
print(len(mp))
recs={}
for r in ob['records.json']:
    if zlib.crc32(r['content'].encode())==r['crc32']: recs.setdefault(r['order'],set()).add(r['content'])
print(sorted(recs),[len(v) for v in recs.values()])
s=''.join(next(iter(recs[k])) for k in sorted(recs));t=''.join(mp[ch] for ch in s);t+='='*(-len(t)%8)
raw=base64.b32decode(t);print(len(raw),hashlib.sha256(raw).hexdigest()==card['archive_sha256'])
a1=raw[256:304].decode()
o=d['cases'][1]['observations'][0]['json'];f=min_cost_flow.SimpleMinCostFlow()
arcs=[f.add_arc_with_capacity_and_unit_cost(e[1],e[2],e[3],e[4]) for e in o['edges']]
f.set_node_supply(0,o['demand']);f.set_node_supply(o['nodes']-1,-o['demand']);print(f.solve()==f.OPTIMAL)
a2=f'{f.optimal_cost()}|'+','.join(f'{e[0]}:{f.flow(a)}' for e,a in sorted(zip(o['edges'],arcs)) if f.flow(a)>0)
print(a1,a2);open('ans17.txt','w').write(a1+'\n'+a2)
