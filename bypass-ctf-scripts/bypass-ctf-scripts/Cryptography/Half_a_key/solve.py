import json
from fpylll import IntegerMatrix, LLL
from sympy import Poly, symbols, Integer
d  = json.load(open("leak.json"))
N, e, ph, ub = d["N"], d["e"], d["p_high_bits_known"], d["unknown_bits"]
X = 2**ub                         # bound on the unknown root, 2^200
x = symbols('x')
def polymul(a, b):                # multiply two coeff lists (low -> high)
    r = [0]*(len(a)+len(b)-1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            r[i+j] += ai*bj
    return r
f = [ph, 1]                       # f(x) = ph + x
for m in range(3, 10):
    t = m + 1
    fpows = [[1]]
    for _ in range(m):            # precompute f^0 .. f^m
        fpows.append(polymul(fpows[-1], f))
    polys  = [[c*N**(m-i) for c in fpows[i]] for i in range(m)]     # N-power family
    polys += [[0]*j + fpows[m][:] for j in range(t)]               # x-shift family
Half a key — CTF writeup
4 / 6

    deg = max(len(p) for p in polys)
    M = IntegerMatrix(len(polys), deg)
    for r, p in enumerate(polys):
        for c, coef in enumerate(p):
            M[r, c] = coef * X**c        # scale column c by X^c
    LLL.reduction(M)
    for r in range(M.nrows):
        coeffs = [M[r, c] // X**c for c in range(deg)]   # undo the scaling
        P = sum(Integer(cf) * x**k for k, cf in enumerate(coeffs))
        if P == 0:
            continue
        for root in Poly(P, x).ground_roots():
            p = ph + int(root)
            if p > 1 and N % p == 0:
                q = N // p
                print("m =", m, "p =", p, "q =", q)
                raise SystemExit
8 Unwrapping the key
With p and q known, the private exponent is the usual d = e−1 mod (p−1)(q−1) . But decrypting the
ciphertext as a raw RSA block gives garbage — and the ciphertext is only 45 bytes, far shorter than a 128-
