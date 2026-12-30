#!/usr/bin/env python3
"""The Ladder Tax (BYPASS CTF): full solver. PNG in, flag out.
    pip install numpy pillow python-flint
    python3 solve.py The_Ladder_Tax.png
"""
import hashlib, hmac, json, random, struct, sys, zlib
from collections import Counter, defaultdict
from itertools import combinations, product
import numpy as np
from flint import fmpz_mat
from PIL import Image
P = 43  # the prime printed on the sheet: "REGISTER 43"
# ---------- Step 1: read the animation by hand ----------
def unfilter(raw, w, h):
