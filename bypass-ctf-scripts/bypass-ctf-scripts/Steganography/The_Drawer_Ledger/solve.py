def read_aliases(path):
    """Split every pixel into (colour number 0..63, alias number 0..3)."""
    im = Image.open(path)
    idx, pal = np.array(im), im.getpalette()
    groups = defaultdict(list)
    for i in range(256):
        groups[tuple(pal[3 * i:3 * i + 3])].append(i)
    assert len(groups) == 64 and all(len(g) == 4 for g in groups.values())
    colour, alias = np.zeros(256, int), np.zeros(256, int)
    for k, (_, members) in enumerate(sorted(groups.items())):
        for j, i in enumerate(members):
            colour[i], alias[i] = k, j
    return colour[idx], alias[idx]
The Drawer Ledger | BYPASS CTF
2

1.3 Making it visible
I first joined the alias numbers into bytes in several bit orders and searched for readable text, which
