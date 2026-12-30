import json,struct,zlib,hashlib,sys,traceback
sys.path.insert(0,'/tmp/fc')
import solvers
d=json.load(open('/mnt/user-data/uploads/11b3f797-Ferrite_Cathedral.json'))
ents=d['archive']['entries']
prev=b'DISPATCH-25D0FD8734BF3B6409507403047B838CF947AA98237AC0F2'
try: cache=json.load(open('/tmp/fc/cache.json'))
except: cache={}
for i,h in enumerate(ents,1):
    e=bytes.fromhex(h); k=hashlib.shake_256(b'FC'+struct.pack('>I',i)+prev).digest(len(e))
    raw=bytes(a^b for a,b in zip(e,k))
    try: out=zlib.decompress(raw).decode()
    except Exception as ex: print('decrypt fail',i,ex,raw[:60]); break
    if i==len(ents): print('FINAL',out); break
    j=json.loads(out); json.dump(j,open(f'/tmp/fc/folio{i}.json','w'))

8
    ans=[]
    for c in j['cryptograms']:
        key=f"{i}:{c['record']}"
        if key in cache: ans.append(cache[key]); continue
        fn=solvers.get(c['record'])
        if not fn:
            print('NEED',i,c['record']); print(c['specification']); print(json.dumps(c['obse
rvations'])[:3000]); sys.exit()
        try: a=fn(c)
        except Exception: traceback.print_exc(); print('FAIL',i,c['record']); sys.exit()
        print(i,c['record'],'->',a[:200])
        cache[key]=a; json.dump(cache,open('/tmp/fc/cache.json','w')); ans.append(a)
    prev='\n'.join(ans).encode()
8. Step 5: the reusable toolkit
A few building blocks solved most puzzles:
Tool
Used for
Modular Gaussian elimination solve(A,n,p) , which
also returns the nullspace
All linear puzzles, GF(2) puzzles (p = 2), Möbius
map, recurrence
Polynomial arithmetic (mul/divmod/gcd/eval) and
Berlekamp–Welch bw()
Rational Refraction, Mirrors, Twin Choirs,
Numbered Shares, Split Codeword
Pairwise voting affvote() / per-bit permutation
voting
Every “calibration with a few damaged rows” step
RANSAC (numpy least squares, round to integers)
Resonance Kernel, Ghost Instrument, Projection
Calc, Network, Interaction Ghost
z3 (SMT solver)
State Echo (Mealy machine), Cipher Cages,
Fragmented Seating
Dynamic programming
Viterbi (Trellis, Latent Channel), CKY parsing,
alignment
Branch & bound / Dijkstra / meet-in-the-middle
Colouring, placement, labyrinth, subset sums
VM simulator with inverse steps
Clockwork Oracle, Packed Oracle
