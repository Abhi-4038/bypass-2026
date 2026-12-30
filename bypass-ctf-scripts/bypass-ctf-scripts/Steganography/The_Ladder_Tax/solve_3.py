def read_frames(path):
    data, pos, frames = open(path, 'rb').read(), 8, []
    while pos < len(data):
        size, = struct.unpack('>I', data[pos:pos + 4])
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + size]
        pos += size + 12
        if kind == b'fcTL':  # frame header
            _, w, h, x, y, delay, *_ = struct.unpack('>5I2H2B', body)
            frames.append(dict(w=w, h=h, x=x, y=y, delay=delay, raw=b''))
        elif kind == b'IDAT':  # pixels of frame 0
            frames[-1]['raw'] += body
        elif kind == b'fdAT':  # pixels of later frames
            frames[-1]['raw'] += body[4:]  # skip the sequence number
    for f in frames:
        raw = zlib.decompress(f.pop('raw'))
        f['pixels'], f['filters'] = unfilter(raw, f['w'], f['h'])
    return frames
# ---------- Step 2: the hidden signal is a red/blue shift ----------
def red_shift(frame, base):
    y, x = frame['y'], frame['x']
    d = frame['pixels'] - base[y:y + frame['h'], x:x + frame['w']]
    assert (d[..., 1] == 0).all() and (d[..., 0] == -d[..., 2]).all()
    return d[..., 0]
# ---------- Step 3: unmix the eight exposures ----------
def unmix(exposures):
    layers = []
    for rest in product((1, -1), repeat=7):
        total = sum(s * e for s, e in zip((1,) + rest, exposures))
18 / 23

        if (np.abs(total) == 4).all():  # only true patterns are this clean
            layers.append((total < 0).astype(np.uint8))
    assert len(layers) == 8
    return layers
# ---------- Step 4: the rule file ----------
def read_rules(layers):
    shards = {}
    for four in combinations(layers, 4):
        bits = np.bitwise_xor.reduce(four)
        for flip in (0, 1):
            raw = np.packbits(bits ^ flip).tobytes()
            tag, size = raw[:4], int.from_bytes(raw[4:6], 'big')
            shard, digest = raw[6:6 + size], raw[6 + size:38 + size]
            if tag in (b'LDR0', b'LDR1') and hashlib.sha256(shard).digest() == digest:
                shards[tag] = shard
    return json.loads(shards[b'LDR0'] + shards[b'LDR1'])
# ---------- Step 5: repair the strips ----------
def read_views(strips):
    copies = defaultdict(list)
    for f in strips:
        bits = f['signal'][::6, ::6] > 0  # 44 rows of 12 modules
        rows = bits @ (1 << np.arange(11, -1, -1))  # each row is a 12-bit number
        a, b = divmod(int(rows[0]), 64)  # header: two 6-bit numbers
        view = np.zeros(P, int)
        view[(a * np.arange(P) + b) % P] = rows[1:]  # undo the shuffle
        copies[f['delay']].append(view)
    views, total, ties = {}, None, 0
    for label in sorted(copies):  # label 1 is tie-free: sets the total
        options = []
        for three in np.array(copies[label]).T.tolist():
            value, votes = Counter(three).most_common(1)[0]
            options.append([value] if votes >= 2 else three)
        ties += sum(len(o) == 3 for o in options)
        fits = [c for c in product(*options) if total in (None, sum(c))]
        assert len(fits) == 1
        views[label], total = np.array(fits[0]), sum(fits[0])
    return views, total, ties
# ---------- Step 6: match every shuffled view to its slope ----------
def moment(view, k):
    return sum(int(view[v]) * pow(v, k, P) for v in range(P)) % P
def interpolate(ys, s):
    """Value at s of the polynomial through (0, ys[0]) ... (6, ys[6]), mod 43."""
    out = 0
    for i, y in enumerate(ys):
        for j in range(7):
            if j != i:
19 / 23

                y = y * (s - j) * pow(i - j, -1, P) % P
        out += y
    return out % P
def name_slopes(views):
    def predict(s, k):
        lead = moment(views[44], k)  # coefficient of s^k
        rest = [moment(views[i + 1], k) - lead * i ** k for i in range(7)]
        return (lead * s ** k + interpolate(rest, s)) % P
    fingerprint = {tuple(predict(s, k) for k in (4, 5, 6, 7)): s for s in range(7, P)}
    assert len(fingerprint) == 36  # all fingerprints differ
    named = {i: views[i + 1] for i in range(7)}
    for label in set(views) - {1, 2, 3, 4, 5, 6, 7, 44}:
        key = tuple(moment(views[label], k) for k in (4, 5, 6, 7))
        named[fingerprint[key]] = views[label]
    return named
# ---------- Step 7: recover the four lost views, then the grid ----------
def read_anchors(frames):
    log = sum((f['filters'] for f in frames), [])  # one base-5 digit per pixel row
    number = lambda digits: int(''.join(map(str, digits)), 5)
    anchors = {}
    for i in range(number(log[:4])):
        cell, value = divmod(number(log[4 + 8 * i:12 + 8 * i]), 64)
        anchors[divmod(cell, P)] = value  # (y, x) -> value
    return anchors
def rebuild(named, ysums, total, anchors):
    lost = [s for s in range(P) if s not in named]
    A, b = [], []
    for (y, x), value in anchors.items():  # one equation per known cell
        row = np.zeros((4, P), int)
        for i, s in enumerate(lost):
            row[i, (x + s * y) % P] = 1
        A.append(row.ravel())
        known = sum(named[s][(x + s * y) % P] for s in named)
        b.append(P * value + total - ysums[y] - known)
    for i in range(4):  # every lost view has the same total
        row = np.zeros((4, P), int); row[i] = 1
        A.append(row.ravel()); b.append(total)
    A, b = np.array(A), np.array(b)
    x, _, rank, _ = np.linalg.lstsq(A.astype(float), b.astype(float), rcond=None)
    x = np.rint(x).astype(int)
    assert rank == 4 * P and (A @ x == b).all()  # unique, and exact in integers
    full = {**named, **dict(zip(lost, x.reshape(4, P)))}
    yy, xx = np.mgrid[:P, :P]
    lines = sum(full[s][(xx + s * yy) % P] for s in range(P)) + ysums[:, None]
    grid = (lines - total) // P
    for s in range(P):  # re-project as a final check
        view = np.bincount(((xx + s * yy) % P).ravel(), grid.ravel(), P)
        assert (view == full[s]).all()
20 / 23

    assert (grid.sum(1) == ysums).all() and grid.min() >= 0 and grid.max() <= 63
    return grid, lost
# ---------- Step 8: the cheapest legal route ----------
def cheapest_route(M):
    INF = 10 ** 9
    # best[row, col, last direction, right ladders, down ladders, turns, stamp sum]
    best = np.full((P, P, 2, 5, 7, 23, 11), INF, np.int32)
    best[0, 0, :, 0, 0, 0, 0] = 0
    def landing(r, c, ladder):
        v, k = int(M[r, c]), (r + 1) * (c + 1)
        primary = v % 16 + 4 * ladder
        secondary = ((131 * r + 197 * c + 53 * v) ^ k) % 997
        return primary * 10 ** 5 + secondary, (k ^ v) % 11
    def moves_into(r, c):
        for ladder, d in product((0, 1), (0, 1)):  # d: 0 = right, 1 = down
            step = 3 if ladder else 1
            pr, pc = (r, c - step) if d == 0 else (r - step, c)
            if pr >= 0 and pc >= 0 and (not ladder or M[pr, pc] & (16, 32)[d]):
                yield ladder, d, pr, pc
    for r, c in product(range(P), repeat=2):
        for ladder, d, pr, pc in moves_into(r, c):
            price, stamp = landing(r, c, ladder)
            new = best[pr, pc, d].copy()  # same direction: no extra turn
            if (pr, pc) != (0, 0):  # the first move is never a turn
                turned = best[pr, pc, 1 - d]
                new[:, :, 1:] = np.minimum(new[:, :, 1:], turned[:, :, :-1])
            if ladder:  # one more ladder in direction d
                new = np.roll(new, 1, axis=d)
                new[(slice(None),) * d + (0,)] = INF
            new = np.roll(new, stamp, axis=3) + price
            best[r, c, d] = np.minimum(best[r, c, d], new)
    ends = best[42, 42, :, 4, 6, 22, 5]
    r, c, d, a, b, t, s = 42, 42, int(ends.argmin()), 4, 6, 22, 5
    assert ends[0] != ends[1]
    score, route = divmod(int(ends.min()), 10 ** 5), []
    while (r, c) != (0, 0):  # walk back; every step is unique
        found = []
        for ladder, d1, pr, pc in moves_into(r, c):
            if d1 != d:
                continue
            price, stamp = landing(r, c, ladder)
            for d0 in ((d,) if (pr, pc) == (0, 0) else (0, 1)):
                old = (pr, pc, d0, a - (ladder and d == 0), b - (ladder and d == 1),
                       t - (d0 != d), (s - stamp) % 11)
                if min(old) >= 0 and best[old] == best[r, c, d, a, b, t, s] - price:
                    found.append((ladder, old))
        assert len(found) == 1
        route.append([r, c, found[0][0]])
21 / 23

        r, c, d, a, b, t, s = found[0][1]
    return [[0, 0, 0]] + route[::-1], score
# ---------- Steps 9 and 10: the two envelopes ----------
def compact(obj):
    return json.dumps(obj, separators=(',', ':')).encode()
def open_envelope(sealed, material):
    key = hashlib.sha256(compact(material)).digest()
    secret = bytes.fromhex(sealed['ciphertext'])
    stream = b''.join(hmac.digest(key, i.to_bytes(4, 'big'), 'sha256')
                      for i in range(len(secret) // 32 + 1))
    plain = bytes(x ^ y for x, y in zip(secret, stream))
    assert hashlib.sha256(plain).hexdigest() == sealed['sha256']
    return plain
def find_numbers(observed, route):
    p, step, m = 2 ** 61 - 1, 2 ** 37, 21
    first8 = lambda i, j: hashlib.sha256(compact([i, route[i], j])).digest()[:8]
    T = [[1 + int.from_bytes(first8(i, j), 'big') % (p - 1) for j in range(6)]
         for i in range(1, 37)]
    big_part = lambda i, z: sum(t * v for t, v in zip(T[i], z)) % p // step
    W, K = 2 ** 24, 2 ** 60  # keeps wanted entries near 2^60
    for attempt in range(1, 1000):
        pick = random.sample(range(36), m)  # hope to miss both fake clues
        B = [[0] * (m + 7) for _ in range(m + 7)]
        for col, i in enumerate(pick):
            B[col][col] = p * W  # "mod p"
            for j in range(6):
                B[m + j][col] = T[i][j] * W  # the known multipliers
            B[m + 6][col] = -(observed[i] * step + step // 2) * W  # the clues
        for j in range(6):
            B[m + j][m + j], B[m + 6][m + j] = 1, -(p // 2)
        B[m + 6][m + 6] = K
        for row in fmpz_mat(B).lll().tolist():
            if abs(int(row[-1])) == K:
                sign = 1 if row[-1] > 0 else -1
                z = [(sign * int(row[m + j]) + p // 2) % p for j in range(6)]
                fake = [i + 1 for i in range(36) if big_part(i, z) != observed[i]]
                if len(fake) == 2:
                    return z, fake, attempt
def main(path):
    random.seed(2026)  # same attempts on every run
    frames = read_frames(path)
    print(f'[1]  frames: {len(frames)}; sizes:',
          dict(Counter(f"{f['w']}x{f['h']}" for f in frames)))
    for f in frames[1:]:
        f['signal'] = red_shift(f, frames[0]['pixels'])
22 / 23

    print(f'[2]  red/blue rule holds in all {len(frames) - 1} later frames')
    exposures = sorted(frames[1:9], key=lambda f: f['delay'])
    layers = unmix([f['signal'][::2, ::2] // 2 for f in exposures])
    sheet = max(layers, key=lambda bits: abs(bits.mean() - 0.5))
    Image.fromarray((1 - sheet) * 255).resize((1152, 352), 0).save('sheet.png')
    print(f'[3]  clean layers: {len(layers)} of 128 patterns; see sheet.png')
    rules = read_rules(layers)
    print('[4]  rule file sections:', list(rules))
    views, total, ties = read_views(frames[9:])
    print(f'[5]  views: {len(views)}; ties fixed: {ties}; common total: {total}')
    named = name_slopes(views)
    anchors = read_anchors([frames[0]] + exposures)
    grid, lost = rebuild(named, views[44], total, anchors)
    print(f'[6]  slopes named: {len(named)} of 43; lost slopes: {lost}')
    print(f'[7]  known cells: {len(anchors)}; grid rebuilt, all 44 projections match')
    route, (primary, secondary) = cheapest_route(grid)
    print(f'[8]  route: {len(route) - 1} landings, unique; '
          f'cost {primary}, tie-break {secondary}')
    puzzle = json.loads(open_envelope(rules['sealed'], route))
    print('[9]  envelope 1 opened, SHA-256 matches')
    z, fake, attempt = find_numbers(puzzle['observed'], route)
    print(f'[10] six numbers found on attempt {attempt}; fake clues: {fake}')
    print('     z =', *z, sep='\n       ')
    print('FLAG:', open_envelope(puzzle['sealed'], z).decode())
if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'The_Ladder_Tax.png')
23 / 23
