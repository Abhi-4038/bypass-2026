import json,zlib,itertools
d=json.load(open('r14.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']}
lex=ob['compound-lexicon.json'];ex=lex['examples'];syms=lex['symbols'];print(len(ex))
splits=[]
for e in ex:
    s=e['encoded'];g=e['gloss'];opts=[]
    for l1 in range(2,5):
        for l2 in range(2,5):
            l3=len(s)-l1-l2
            if 2<=l3<=4: opts.append((s[:l1],s[l1:l1+l2],s[l1+l2:]))
    splits.append((g,opts))
cand={}
for g,opts in splits:
    for k in range(3):
        cs={o[k] for o in opts}
        cand[g[k]]=cand[g[k]]&cs if g[k] in cand else cs
# propagate
changed=True
while changed:
    changed=False
    for g,opts in splits:
        for k in range(3):
            pass
    newsplits=[]
    for g,opts in splits:
        o2=[o for o in opts if all(o[k] in cand[g[k]] for k in range(3))]
        newsplits.append((g,o2))
        for k in range(3):
            cs={o[k] for o in o2}
            if cand[g[k]]-cs: cand[g[k]]&=cs;changed=True
    splits=newsplits
print({k:len(v) for k,v in cand.items()})
amb=[k for k in cand if len(cand[k])>1]
sol=[]
for combo in itertools.product(*[sorted(cand[k]) for k in amb]):
    D={k:next(iter(v)) for k,v in cand.items() if len(v)==1};D.update(zip(amb,combo))
    vals=list(D.values())
    if len(set(vals))<len(vals): continue
    if any(a!=b and b.startswith(a) for a in vals for b in vals): continue
    if not all(any(all(o[k]==D[g[k]] for k in range(3)) for o in opts) for g,opts in splits): continue
    inv={v:k for k,v in D.items()};s=ob['long-inscription.json']['encoded'];out='';i=0;ok=True
    while i<len(s):
        for L in (2,3,4):
            if s[i:i+L] in inv: out+=inv[s[i:i+L]];i+=L;break
        else: ok=False;break
    if ok and len(out)==ob['long-inscription.json']['symbol_count'] and zlib.crc32(out.encode())==ob['long-inscription.json']['crc32']:
        sol.append(out+'|'+','.join(D[k] for k in syms))
print(len(sol),sol[:1]);open('a14a.txt','w').write(sol[0])
