import struct
d = open('Seattle_Subway_Echo.wav', 'rb').read()
p = 12                      # skip 'RIFF' + size + 'WAVE'
while p + 8 <= len(d):
    cid = d[p:p+4]; n = struct.unpack('<I', d[p+4:p+8])[0]
    print(p, cid, n)
    p += 8 + n + (n & 1)    # RIFF pads odd chunks
3. Read bCFG . It is plain JSON with three parts:
◦ archive : bDAT is XORed with a keystream built as HMAC-SHA256(key, nonce ‖
counter_u32be) for counter = 0, 1, 2, …, where key = SHA256(token) and nonce =
