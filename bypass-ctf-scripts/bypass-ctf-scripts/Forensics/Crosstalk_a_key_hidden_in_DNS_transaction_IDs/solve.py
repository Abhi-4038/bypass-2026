#!/usr/bin/env python3
"""Crosstalk solver: python3 solve.py capture.pcap dump.bin"""
import hashlib
import re
import struct
import sys
TXID = 14 + 20 + 8          # Ethernet + IPv4 + UDP headers
def read_frames(path):
    """Yield each packet in a little-endian pcap file."""
    data = open(path, "rb").read()
    off = 24                # skip the pcap global header
    while off < len(data):
        caplen = struct.unpack("<I", data[off + 8:off + 12])[0]
        yield data[off + 16:off + 16 + caplen]
        off += 16 + caplen
def keystream(key, length):
    """SHA-256(key + b"CTR" + counter), concatenated."""
    out = b""
    i = 0
    while len(out) < length:
        out += hashlib.sha256(key + b"CTR" + i.to_bytes(4, "big")).digest()
        i += 1
    return out[:length]
5 / 7

txids = [frame[TXID:TXID + 2] for frame in read_frames(sys.argv[1])]
hint = bytes(t[0] for t in txids)
key = bytes(t[1] for t in txids)
print("hint:", hint.decode())
print("key: ", key.hex())
blob = open(sys.argv[2], "rb").read()
plain = bytes(a ^ b for a, b in zip(blob, keystream(key, len(blob))))
match = re.search(rb"BYPASS_CTF\{[^}]*\}", plain)
print("offset:", match.start())
print("flag: ", match.group().decode())
Output:
$ python3 solve.py capture.pcap dump.bin
hint: USE_THE_LOW_IDS!
key:  3285e642a1affbbb46ffa9749cebe34a
offset: 288
flag:  BYPASS_CTF{dns_txid_br34dcrumb_n0_s1gn4tur3_cr0ss_4rt1f4ct}
The key alone can also be pulled out with one shell line:
