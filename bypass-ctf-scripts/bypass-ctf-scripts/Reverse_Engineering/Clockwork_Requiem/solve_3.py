def backward(m, op, a, b):
    if   op == 'XOR':    m[a] ^= b
    elif op == 'ADD':    m[a] = (m[a] - b) & 255
    elif op == 'ROL':    m[a] = rol(m[a], 8 - b % 8)
    elif op == 'SWAP':   m[a], m[b] = m[b], m[a]
    elif op == 'MIX':    m[a] = (m[a] - m[b]) & 255
    elif op == 'MUL':    m[a] = m[a] * pow(2*b + 1, -1, 256) & 255
    elif op == 'XORMIX': m[a] ^= m[b]
m = [0] * 80
for j in range(80):
    m[source[j]] = sec['TERM'][j] ^ key[j]        # undo the export shuffle
for op, a, b in reversed(decode(sec['PROG'])):    # 6,500 instructions, last one first
    backward(m, names[op], a, b)
frame = bytes(m)
n = frame[2]
dispatch = frame[3:3+n].decode()
crc = struct.unpack('>I', frame[3+n:7+n])[0]
print(frame[:2], n, dispatch)
print(hex(crc), hex(zlib.crc32(dispatch.encode())))
b'CV' 57 DISPATCH-9927B37413FDF6BD03939E75862524944384AA9E80D74667
0x9a13a7a7 0x9a13a7a7
