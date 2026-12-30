def decode_word(start_level, levels, lsb_first, flip_means):
    seq = [start_level] + levels          # 9 levels after the reset level
    bits = [flip_means if seq[i] != seq[i+1] else 1 - flip_means
            for i in range(9)]
    assert sum(bits) % 2 == 0             # even parity check
    data = bits[:8]
    if lsb_first:
        data = data[::-1]
    return int(''.join(map(str, data)), 2)
The 90-byte token:
2 / 6

8a86e5f0e8dbc68f67321a9c75e0a7d636cbba9e551f7ba983b4bedb
ac2432f2e079937f7bf5bc6a5446e27e2cd2c9b243fa22a819703a5b
2b3ac7739504d7552f9927711cbebc9e7acd6c032737199ee082a07f
9d525275b068
