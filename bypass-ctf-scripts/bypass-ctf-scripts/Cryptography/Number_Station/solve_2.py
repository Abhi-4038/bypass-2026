from math import isqrt
def bsgs(h, y, q):
    """Solve h^k = y (mod p) where h has prime order q."""
    m = isqrt(q) + 1
    table, e = {}, 1
    for j in range(m):              # baby steps
        table.setdefault(e, j)
        e = e * h % p
    step = pow(h, -m, p)            # h^(-m) via modular inverse
    gamma = y
    for i in range(m):              # giant steps
        if gamma in table:
            return i * m + table[gamma]
        gamma = gamma * step % p
    raise ValueError("no solution")
Running it for all 17 factors gives every residue of x:
Prime q
x mod q
2
0
7174665863
483345269
8 / 14

Prime q
x mod q
15109127641
3381740591
8354868023
2538893719
5689296659
3100533681
3914599631
1736571899
2455863073
1001681112
904898101
194833446
3786465197
988967263
10288003463
2455378194
4609161301
1069706298
8579525827
8428773171
17070904247
8776559971
14484115433
5409924375
12819100267
12417102490
8712499427
5213654901
15815676271
13466973939
