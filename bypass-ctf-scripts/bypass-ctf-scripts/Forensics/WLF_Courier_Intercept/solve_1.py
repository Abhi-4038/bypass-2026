from collections import defaultdict
groups = defaultdict(list)
for p in pkts:
    ip = p[IP]
    key = (ip.src, ip.dst, ip.id, ip.proto)
    groups[key].append((ip.frag * 8, int(ip.flags.MF), bytes(ip.payload)))
def join(pieces):
    total = max(off + len(d) for off, mf, d in pieces if not mf)
    buf = bytearray(total)
    for off, mf, d in pieces:
        buf[off:off + len(d)] = d
    udp_len = int.from_bytes(buf[4:6], 'big')
    return bytes(buf[8:udp_len])   # skip the UDP header
