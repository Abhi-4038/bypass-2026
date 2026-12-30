def dispatch(H):
    dp = {(0, 0): (0, ())}                    # (node, cost) -> (-reward, path)
    for layer in H['layers']:
        nxt = {}
        for (u, c), (r, p) in dp.items():
            for a, b, cost, rew in layer:
                if a == u and c + cost <= H['budget']:
                    k, v = (b, c + cost), (r - rew, p + (b,))
                    if k not in nxt or v < nxt[k]:
                        nxt[k] = v
        dp = nxt
    return min(dp.values())
neg_reward, path = dispatch(HEADER)
key1 = ''.join(HEADER['glyphs'][i][n] for i, n in enumerate(path))
5 / 29
