def solve_mod(A, b, p):
    """Solve A x = b (mod p). Returns (one solution, nullspace basis) or (None, None)."""
    n = len(A[0]); M = [list(r) + [v] for r, v in zip(A, b)]; piv = []; r = 0
    for c in range(n):
        k = next((i for i in range(r, len(M)) if M[i][c] % p), None)
        if k is None: continue
        M[r], M[k] = M[k], M[r]; iv = pow(M[r][c], p - 2, p)
        M[r] = [v * iv % p for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] % p:
                f = M[i][c]; M[i] = [(a - f * q) % p for a, q in zip(M[i], M[r])]
        piv.append(c); r += 1
    if any(M[i][n] % p for i in range(r, len(M))): return None, None
    x = [0] * n
    for i, c in enumerate(piv): x[c] = M[i][n]
    ns = []
    for f in (c for c in range(n) if c not in piv):
        v = [0] * n; v[f] = 1
        for i, c in enumerate(piv): v[c] = -M[i][f] % p
        ns.append(v)
    return x, ns
22 / 23

B. Berlekamp–Welch (k coefficients, up to e errors)
def berlekamp_welch(points, k, e, p):
    # Unknowns: Q (deg k+e-1, k+e coeffs) and monic E (deg e, e free coeffs).
    # Each point gives  Q(x) - y*E(x) = 0  ->  -Q(x) + y*E_low(x) = -y*x^e
    A, B = [], []
    for x, y in points:
        A.append([-pow(x, i, p) for i in range(k + e)] +
                 [y * pow(x, i, p) % p for i in range(e)])
        B.append(-y * pow(x, e, p) % p)
    s, _ = solve_mod(A, B, p)
    Q, E = s[:k + e], s[k + e:] + [1]
    f, rem = poly_divmod(Q, E, p)
    assert not rem          # zero remainder: decode succeeded
    return (f + [0] * k)[:k]
C. The chain driver
def open_set(i, prev_text: bytes):
    ct = cts[i - 1]
    ks = hashlib.shake_256(b'EC' + struct.pack('>I', i) + prev_text).digest(len(ct))
    return zlib.decompress(bytes(a ^ b for a, b in zip(ct, ks)))
prev = b'DISPATCH-056C3A5BCCB80AF4F448202B60023B0B7C2BD61C4EA6D1E6'
for i in range(1, 20):
    blob = open_set(i, prev)
    if not blob.startswith(b'LNP3'):
        print(blob.decode()); break          # set 19 -> the flag
    answers = [solve(rec) for rec in records(blob)]   # each verified by its own hash/CRC
    prev = '\n'.join(answers).encode()
D. RANSAC over a field (pattern used in 2.1, 3.1, 8.1, 12.1, 16.1, 16.2)
best = None
for _ in range(TRIES):
    sub = random.sample(rows, MIN_ROWS)
    model = exact_solve(sub)                 # solve_mod, or integer np.linalg.solve
    if model is None: continue
    score = sum(fits(model, r) for r in rows)
    if best is None or score > best[0]: best = (score, model)
    if score >= len(rows) - KNOWN_FAULTS: break   # can't do better
23 / 23
