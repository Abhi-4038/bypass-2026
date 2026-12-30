def unshuffle(Y):
    R, C = solve_anchor(Y)
    rows, cols = [], []
    for i in range(16, N):
        p, = [p for p in PERMS if all(p[C[j][j % 4]] == Y[i, j] for j in range(8))]
        R.append(p)
        rows.append(read_label([C[j].index(p.index(Y[i, j])) for j in range(8, 16)]))
    for j in range(16, N):
        p, = [p for p in PERMS if all(R[i][p[i % 4]] == Y[i, j] for i in range(8))]
        C.append(p)
        cols.append(read_label([p.index(R[i].index(Y[i, j])) for i in range(8, 16)]))
    assert sorted(rows) == sorted(cols) == list(range(192))
    Z = np.zeros((192, 192), int)
    for i, j in itertools.product(range(192), repeat=2):
        Z[rows[i], cols[j]] = C[j + 16].index(R[i + 16].index(Y[i + 16, j + 16]))
    data = (Z.reshape(-1, 4) @ [64, 16, 4, 1]).astype("uint8").tobytes()
    assert data[:4] == b"DRWR"
    return data
# ---------------------------------------------------------------- stage 4
def solve_registers(data):
    size = int.from_bytes(data[4:6], "big")
    spec, body = json.loads(data[6:6 + size]), data[6 + size:]
    rec = [struct.unpack(">HHHHB", body[9 * i:9 * i + 9]) for i in range(256)]
    group = [(g >> 8 & 15, g >> 4 & 15, g & 15) for g, *_ in rec]
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 8
    # 4a. fill the three grids
    model, rules, options = cp_model.CpModel(), defaultdict(list), []
    for i, (_, mA, mB, mC, rel) in enumerate(rec):
        r, c = divmod(i, 16)
        here = []
        for A, B, C in itertools.product(range(16), repeat=3):
            if not (mA >> A & mB >> B & mC >> C & 1):
                continue
            if (3 * A + 5 * B + 7 * C + A * B + B * C + C * A) % 13 != rel:
                continue
            v = model.NewBoolVar("")
            here.append((v, (A, B, C)))
            for t, s in enumerate((A, B, C)):
                rules["row", t, r, s].append(v)
                rules["col", t, c, s].append(v)
                rules["grp", t, group[i][t], s].append(v)
            rules["AB", A, B].append(v)
            rules["AC", A, C].append(v)
            rules["BC", B, C].append(v)
        model.AddExactlyOne(v for v, _ in here)
        options.append(here)
    for vs in rules.values():
        model.AddExactlyOne(vs)
    assert solver.Solve(model) == cp_model.OPTIMAL
    val = [next(t for v, t in here if solver.Value(v)) for here in options]
    grids = [[[val[16 * r + c][t] for c in range(16)] for r in range(16)]
             for t in range(3)]
    assert hashlib.sha256(compact(grids)).hexdigest() == spec["grid_sha256"]
The Drawer Ledger | BYPASS CTF
14

    # 4b. cheapest transversal
    def cost(i):
        (r, c), (A, B, C), (a, b, g) = divmod(i, 16), val[i], group[i]
        _, mA, mB, mC, _ = rec[i]
        return ((mA * 131 + mB * 137 + mC * 149 + a * 73 + b * 193 + g * 211)
                ^ (r * 257 + c * 19 + A * 37 + B * 41 + C * 43)) % 65521
    model, rules = cp_model.CpModel(), defaultdict(list)
    pick = [model.NewBoolVar("") for _ in range(256)]
    for i in range(256):
        rules["row", i // 16].append(pick[i])
        rules["col", i % 16].append(pick[i])
        for t in range(3):
            rules["grp", t, group[i][t]].append(pick[i])
            rules["sym", t, val[i][t]].append(pick[i])
    for vs in rules.values():
        model.AddExactlyOne(vs)
    model.Minimize(sum(cost(i) * pick[i] for i in range(256)))
    assert solver.Solve(model) == cp_model.OPTIMAL
    assert solver.ObjectiveValue() == spec["minimum_cost"]
    chosen = [[*divmod(i, 16), *val[i], *group[i]] for i in range(256)
              if solver.Value(pick[i])]
    json.dump([grids, chosen], open("registers.json", "w"))
    return json.loads(unseal(compact([*grids, chosen]), spec["sealed"]))
# ---------------------------------------------------------------- stage 5
def decode_function(spec):
    votes = np.zeros(1024, int)
    for view in spec["views"]:
        bits = np.unpackbits(np.frombuffer(bytes.fromhex(view["data"]), "uint8"))
        votes[(view["a"] * np.arange(1024) + view["b"]) % 1024] += bits
    rest = (votes >= 2).astype(int)          # majority truth table
    x, coeff = np.arange(1024), {}
    for degree in range(4, -1, -1):          # Reed decoding, top degree first
        layer = [m for m in range(1024) if bin(m).count("1") == degree]
        for m in layer:
            parity = np.zeros(1024, int)
            np.add.at(parity, x & ~m, rest)
            ballots = parity[(x & m) == 0] % 2
            coeff[m] = int(2 * ballots.sum() > len(ballots))
        for m in layer:
            if coeff[m]:
                rest ^= ((x & m) == m).astype(int)
    assert rest.sum() == 28                  # exactly the promised damage
    return unseal(compact([[m, coeff[m]] for m in sorted(coeff)]), spec["sealed"])
if __name__ == "__main__":
    colour, alias = read_aliases(sys.argv[1])
    save_hidden_text(colour, alias)
    print("[1] hidden text saved to hidden_text.png")
    inks = read_inks(colour, alias)
    print("[2] 208x208 ink grid recovered, no mixed cells")
    data = unshuffle(inks)
    print("[3] rows and columns restored, DRWR header found")
    spec = solve_registers(data)
    print("[4] registers solved, transversal cost matches, layer unsealed")
    print("[5]", decode_function(spec).decode())
The Drawer Ledger | BYPASS CTF
15
