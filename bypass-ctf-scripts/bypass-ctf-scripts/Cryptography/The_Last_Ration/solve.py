import json, sys, random, itertools
P = 2147483647
d = json.load(open(sys.argv[1]))
T = [x['tickets'] for x in d['dispatchers']]
def inv(a): return pow(a % P, -1, P)
def cr(t, x):
    # cross-ratio: the Mobius map sending t0, t1, t2 -> 0, 1, inf, evaluated at x
    a, b, c = t
    num = (x - a) * (b - c) % P
    den = (x - c) * (b - a) % P
    return num * inv(den) % P
def match(A, B):
    random.seed(1)
    while True:
        tri = random.sample(A, 3)                       # base triple in A
        SA = {cr(tri, x): x for x in A if x not in tri}  # invariant -> alias
        for tb in itertools.permutations(B, 3):          # guess the matching triple
            hits = 0
            rest = [x for x in B[:14] if x not in tb]
            for x in rest[:10]:
                if cr(tb, x) in SA: hits += 1
            if hits >= 4:                                # right triple found
                m = {tri[i]: tb[i] for i in range(3)}
                for x in B:
                    if x in tb: continue
                    v = cr(tb, x)
                    if v in SA: m[SA[v]] = x
                if len(m) >= 60:
                    return m
m01 = match(T[0], T[1]); print(len(m01))
m02 = match(T[0], T[2]); print(len(m02))
12 / 16

core = sorted(set(m01) & set(m02))
print(len(core))
json.dump({'m01': {str(k): v for k, v in m01.items()},
           'm02': {str(k): v for k, v in m02.items()}}, open('match.json', 'w'))
solve.py (Steps 2 to 6: lattice, extraction, decryption)
import json, sys, hashlib, hmac
from fpylll import IntegerMatrix, LLL, BKZ
d = json.load(open(sys.argv[1]))
mm = json.load(open('match.json'))
m01 = {int(k): v for k, v in mm['m01'].items()}
m02 = {int(k): v for k, v in mm['m02'].items()}
D = d['dispatchers']
core = sorted(m01)  # d0 aliases; sorted order == original_order
assert len(core) == 64
idx0 = {a: i for i, a in enumerate(core)}
idx1 = {m01[a]: i for i, a in enumerate(core)}
idx2 = {m02[a]: i for i, a in enumerate(core)}
idxs = [idx0, idx1, idx2]
# Step 2 - unknowns: lo_i (0..63), hi_i (64..127), locals 128 + 8*disp + j
nv = 128 + 24
center = [128] * 128 + [32768] * 24
W = [2**12] * 128 + [2**4] * 24
eqs = []  # (coeff dict, const, q, cut, t)
for di, disp in enumerate(D):
    q = disp['field']
    locs = {}
    for k, tk in enumerate(disp['tickets']):
        if tk not in idxs[di]:
            locs[tk] = 128 + 8 * di + len(locs)
    assert len(locs) == 8
    for cut, salt, coefs, t in disp['receipts']:
        cv = {}
        const = salt
        for tk, a in zip(disp['tickets'], coefs):
            if tk in idxs[di]:
                i = idxs[di][tk]
                if di == 0:    # lo + 256*hi
                    cv[i] = cv.get(i, 0) + a; cv[64 + i] = cv.get(64 + i, 0)
+ 256 * a
13 / 16

                elif di == 1:  # 256*lo + hi
                    cv[i] = cv.get(i, 0) + 256 * a; cv[64 + i] = cv.get(64 +
i, 0) + a
                else:          # lo - 256*hi + 65280
                    cv[i] = cv.get(i, 0) + a; cv[64 + i] = cv.get(64 + i, 0)
- 256 * a
                    const += 65280 * a
            else:
                cv[locs[tk]] = cv.get(locs[tk], 0) + a
        eqs.append((cv, const, q, cut, t))
# Steps 3-4 - centred, weighted embedding lattice
ne = len(eqs)
dim = nv + ne + 1
M = 2**19
B = IntegerMatrix(dim, dim)
for k in range(nv):
    B[k, k] = W[k]
for j, (cv, const, q, cut, t) in enumerate(eqs):
    S = 2**(20 - cut)
    for k, a in cv.items():
        B[k, nv + j] = (a % q) * S
    B[nv + j, nv + j] = q * S
    K = (const + sum(a * center[k] for k, a in cv.items())
         - (t << cut) - (1 << (cut - 1))) % q
    B[dim - 1, nv + j] = K * S
B[dim - 1, dim - 1] = M
# Step 5 - find the row that is the secret
def try_extract(B):
    for r in range(B.nrows):
        row = [B[r, c] for c in range(B.ncols)]
        if abs(row[-1]) != M: continue
        s = 1 if row[-1] == M else -1
        u = [s * row[k] // W[k] for k in range(nv)]
        if any(s * row[k] % W[k] for k in range(nv)): continue
        v = [center[k] + u[k] for k in range(nv)]
        if all(0 <= x < 256 for x in v[:128]) and all(0 <= x < 65536 for x in
v[128:]):
            return v
    return None
print('dim', dim, flush=True)
14 / 16

LLL.reduction(B)
v = try_extract(B)
if v is None:
    for bs in (10, 20, 30):
        print('BKZ', bs, flush=True)
        BKZ.reduction(B, BKZ.Param(block_size=bs, max_loops=4))
        v = try_extract(B)
        if v: break
assert v, 'no solution'
for cv, const, q, cut, t in eqs:   # every receipt must match
    assert (const + sum(a * v[k] for k, a in cv.items())) % q >> cut == t
# Step 6 - key, seal check, decrypt
key = hashlib.sha256(b"SALT-LAKE/QUARANTINE\x00" +
                     b"".join(bytes([v[i], v[64 + i]]) for i in
range(64))).digest()
tr = d['transmission']
nonce = bytes.fromhex(tr['nonce']); enc = bytes.fromhex(tr['dispatch'])
assert hmac.digest(key, b"receipt\x00" + enc + nonce, "sha256").hex() ==
tr['seal'], 'seal mismatch'
stream = hashlib.shake_256(b"dispatch\x00" + key + nonce).digest(len(enc))
print(bytes(a ^ b for a, b in zip(enc, stream)).decode())
Takeaways and pitfalls
