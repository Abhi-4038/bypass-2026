#!/usr/bin/env python3
"""number station - BYPASS CTF solver (Pohlig-Hellman on a smooth-order DH
group)"""
import json, sys, hashlib, time
from math import isqrt
from sympy import factorint, isprime
from sympy.ntheory.modular import crt
from Crypto.Cipher import AES
11 / 14

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "beacon.json"))
p, g, A = d["p"], d["g"], d["A"]
ct = bytes.fromhex(d["flag_ciphertext"])
# Step 1: recon on the modulus
print(f"[*] p is {p.bit_length()} bits, prime = {isprime(p)}")
# Step 2: factor the group order p-1
n = p - 1
factors = factorint(n, limit=10**7)
assert all(isprime(q) for q in factors)
print("[*] p-1 = " + " * ".join(f"{q}^{e}" if e > 1 else str(q) for q, e in
factors.items()))
print(f"[*] largest factor: {max(factors).bit_length()} bits -> p-1 is
smooth")
# Step 3: order of g (confirms g generates the full group)
order = n
for q in factors:
    while order % q == 0 and pow(g, order // q, p) == 1:
        order //= q
print(f"[*] ord(g) == p-1: {order == n}")
# Step 4 + 5: project into each subgroup, solve with baby-step giant-step
def bsgs(h, y, q):
    """solve h^x = y (mod p), where h has prime order q"""
    m = isqrt(q) + 1
    table, e = {}, 1
    for j in range(m):               # baby steps: h^j
        table.setdefault(e, j)
        e = e * h % p
    step = pow(h, -m, p)             # h^(-m)
    gamma = y
    for i in range(m):               # giant steps: y * h^(-im)
        if gamma in table:
            return i * m + table[gamma]
        gamma = gamma * step % p
    raise ValueError("no log found")
residues, moduli = [], []
t0 = time.time()
for q, e in factors.items():
12 / 14

    assert e == 1                    # all exponents are 1 here
    h = pow(g, n // q, p)            # generator of the order-q subgroup
    y = pow(A, n // q, p)            # A projected into that subgroup
    xi = bsgs(h, y, q)
    residues.append(xi); moduli.append(q)
    print(f"    x = {xi:>12} (mod {q})")
print(f"[*] all subgroup logs solved in {time.time()-t0:.1f}s")
# Step 6: Chinese Remainder Theorem
x = int(crt(moduli, residues)[0])
assert pow(g, x, p) == A
print(f"[+] private exponent x = {x}")
# Step 7: decode the static: AES-128-CTR, key = SHA-256(x as big-endian
bytes)[:16]
key = hashlib.sha256(x.to_bytes((x.bit_length() + 7) // 8, "big")).digest()
[:16]
pt = AES.new(key, AES.MODE_CTR, nonce=b"").decrypt(ct)
print(f"[+] flag: {pt.decode()}")
Output (residue lines shortened):
[*] p is 525 bits, prime = True
[*] p-1 = 2 * 7174665863 * 15109127641 * ... * 15815676271
