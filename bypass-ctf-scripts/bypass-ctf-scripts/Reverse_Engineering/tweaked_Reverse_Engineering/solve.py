#!/usr/bin/env python3
with open('tweaked', 'rb') as f:
    data = f.read()
# .rodata: file offset == virtual address here, so read by address.
def rd(off, n): return data[off:off+n]
eTGT  = rd(0x20e0, 0x32)
eR    = rd(0x2120, 0x32)
eK2   = rd(0x2160, 0x32)
eK1   = rd(0x21a0, 0x32)
eSBOX = rd(0x21e0, 0x100)
KEY = 0x3c   # untraced key from the ptrace fork (0xc3 only under a debugger)
SBOX = bytes(b ^ KEY for b in eSBOX)
K1   = bytes(b ^ KEY for b in eK1)
K2   = bytes(b ^ KEY for b in eK2)
R    = bytes(b ^ KEY for b in eR)
TGT  = bytes(b ^ KEY for b in eTGT)
# S-box must be a permutation for the inverse to exist.
assert len(set(SBOX)) == 256
inv = [0]*256
for x in range(256):
    inv[SBOX[x]] = x
def ror8(v, n):
9 / 11

    n &= 7
    return ((v >> n) | (v << (8 - n))) & 0xff
# Invert, byte by byte:
#   key[i] = SBOX^-1[ (ror8(TGT[i] ^ K2[i], R[i]) - K1[i]) mod 256 ]
flag = bytearray(50)
for i in range(50):
    p = ror8(TGT[i] ^ K2[i], R[i])
    flag[i] = inv[(p - K1[i]) & 0xff]
# Verify forwards, exactly as main does, before trusting the answer.
def rol8(v, n):
    n &= 7
    return ((v << n) | (v >> (8 - n))) & 0xff
for i in range(50):
    al = (K1[i] + SBOX[flag[i]]) & 0xff
    al = rol8(al, R[i]) ^ K2[i]
    assert al == TGT[i]
print(flag.decode())
Running it prints the key directly:
BYPASS_CTF{tw34k3d_sb0x_n0t_4es_tr4c3_m3_1f_u_c4n}
Step 11 — Confirm against the real binary
