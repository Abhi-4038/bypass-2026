#!/usr/bin/env python3
"""The Drawer Ledger (BYPASS CTF) - full solver.
usage:  pip install pillow numpy ortools
        python3 solve.py The_Drawer_Ledger.png
"""
import hashlib, hmac, itertools, json, struct, sys
from collections import defaultdict
import numpy as np
from ortools.sat.python import cp_model
from PIL import Image
PERMS = list(itertools.permutations(range(4)))
N, CELL, TOP, LEFT = 208, 8, 78, 40          # "208 SQUARE AT 78,40"
def compact(obj):
    return json.dumps(obj, separators=(",", ":")).encode()
def unseal(material, sealed):
    """HMAC-SHA256 counter-mode stream, checked against the given SHA256."""
    key = hashlib.sha256(material).digest()
    ct = bytes.fromhex(sealed["ciphertext"])
    stream = b"".join(hmac.new(key, struct.pack(">I", i), "sha256").digest()
                      for i in range(len(ct) // 32 + 1))
    pt = bytes(a ^ b for a, b in zip(ct, stream))
    assert hashlib.sha256(pt).hexdigest() == sealed["sha256"], "wrong key"
    return pt
# ---------------------------------------------------------------- stage 1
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
The Drawer Ledger | BYPASS CTF
12

            colour[i], alias[i] = k, j
    return colour[idx], alias[idx]
def save_hidden_text(colour, alias, out="hidden_text.png"):
    """White = pixel does not use the usual alias of its colour."""
    border = np.zeros(colour.shape, bool)
    border[700:, 2060:] = border[700:, :280] = border[300:600, 600:2300] = True
    usual = np.array([np.bincount(alias[border & (colour == k)], minlength=4).argmax()
                      for k in range(64)])
    Image.fromarray(((alias != usual[colour]) * 255).astype("uint8")).save(out)
# ---------------------------------------------------------------- stage 2
def read_inks(colour, alias):
