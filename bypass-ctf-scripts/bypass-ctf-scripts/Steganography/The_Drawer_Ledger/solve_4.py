def solve_anchor(Y):
    """Find R0..R15 and C0..C15 from Y[i,j] = Ri(Cj(X[i,j])), X known."""
    X = [[hashlib.sha256(compact([i, j])).digest()[0] % 4 for j in range(16)]
         for i in range(16)]
    found = []
    for guess in PERMS:                      # only C0 has to be guessed
        R = [[(0, 1, 2, 3)]] + [PERMS] * 15  # R0 is the identity
        C = [[guess]] + [PERMS] * 15
        changed, ok = True, True
        while changed and ok:
            changed = False
            for i, j in itertools.product(range(16), repeat=2):
                x, y = X[i][j], Y[i, j]
                mid = {p[x] for p in C[j]} & {p.index(y) for p in R[i]}
                r = [p for p in R[i] if p.index(y) in mid]
                c = [p for p in C[j] if p[x] in mid]
                if not r or not c:
                    ok = False
                    break
                if len(r) < len(R[i]) or len(c) < len(C[j]):
                    R[i], C[j], changed = r, c, True
The Drawer Ledger | BYPASS CTF
13

        if ok:
            found.append((R, C))
    assert len(found) == 1 and all(len(p) == 1 for p in found[0][0] + found[0][1])
    return [p[0] for p in found[0][0]], [p[0] for p in found[0][1]]
def read_label(q):
