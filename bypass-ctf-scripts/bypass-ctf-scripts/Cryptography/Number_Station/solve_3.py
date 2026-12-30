from sympy.ntheory.modular import crt
x = int(crt(moduli, residues)[0])
assert pow(g, x, p) == A          # sanity check: this is the real key
The assert passes. The private value is a 523-bit integer:
x =
21780433637965628836084848596627405323855816698082972782865722890555319278921
89423182220797296205378616256453503823752461324133766695467489695339201051187
9556
Never skip the final pow(g, x, p) == A check. If a factor were missed, or g had a smaller
