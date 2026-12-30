import struct, subprocess, sys
ROWS, COLS, TURNS = 5, 6, 7
blob = open(sys.argv[1], "rb").read()
off = lambda va: va - 0x1000000              # .rodata address -> file offset
# 1. Read the hidden data straight out of the binary -------------------------
ptrs  = struct.unpack_from("<5Q", blob, off(0x10003B0))       # row pointers
PARTS = [blob[off(p):off(p) + COLS].decode() for p in ptrs]
rot   = list(struct.unpack_from("<28I", blob, off(0x1000330))) + [0, 0]
ROT   = [rot[r * COLS:(r + 1) * COLS] for r in range(ROWS)]
# 2. Machine description -----------------------------------------------------
TEETH = {"B": (0, 1), "L": (0, 2), "F": (3, 0, 1), "X": (0, 1, 2, 3)}
STEP  = [(-1, 0), (0, 1), (1, 0), (0, -1)]   # 0=up 1=right 2=down 3=left
def strike(r, c, side, source, moved):
    if not (0 <= r < ROWS and 0 <= c < COLS) or PARTS[r][c] == ".":
        return
    teeth = {(t + ROT[r][c]) % 4 for t in TEETH[PARTS[r][c]]}  # before moving
    if side not in teeth or moved[r][c] >= 2:
        return
    neighbour_moved = any(
        moved[r + dr][c + dc] > 0
        for dr, dc in STEP
        if 0 <= r + dr < ROWS and 0 <= c + dc < COLS and (r + dr, c + dc) != source)
    turn = 3 if neighbour_moved or moved[r][c] == 1 else 1
    moved[r][c] += 1
    ROT[r][c] = (ROT[r][c] + turn) % 4
    for k in (1, 2, 3):                      # fixed order, depth-first
        out = (side + k) % 4
        if out in teeth:
            dr, dc = STEP[out]
            strike(r + dr, c + dc, (out + 2) % 4, (r, c), moved)
The Machine That Never Ran - Writeup
7 / 10

Part B: run the machine, decrypt, and submit
for _ in range(TURNS):
    strike(2, 0, 3, None, [[0] * COLS for _ in range(ROWS)])
tray = "\n".join("".join("." if PARTS[r][c] == "." else str(ROT[r][c])
                         for c in range(COLS)) for r in range(ROWS))
print("[+] parts:", *PARTS)
print("[+] resting tray:\n" + tray)
# 3. Decrypt the flag offline: FNV-1a hash -> xorshift keystream -> XOR -------
M = (1 << 64) - 1
h = 0xCBF29CE484222325
for ch in tray.encode():
    h = ((h ^ ch) * 0x100000001B3) & M
h = h or 1
flag = b""
for byte in blob[off(0x10003E0):off(0x10003E0) + 64]:
    h ^= (h << 13) & M
    h ^= h >> 7
    flag += bytes([byte ^ (h & 0xFF)])
    h ^= (h << 17) & M
print("[+] decrypted offline:", flag.decode())
# 4. Confirm with the real program -------------------------------------------
out = subprocess.run([sys.argv[1]], input=tray + "\n", text=True, capture_output=True).stdout
print("[+] program says     :", out.strip().splitlines()[-1])
Output
$ python3 solve.py ./the-machine
[+] parts: XLBBXX XBLLBX XLXXF. FXBBFL XFFX.B
[+] resting tray:
100331
301132
22303.
222210
3010.0
[+] decrypted offline: BYPASS_CTF{the_machine_that_never_ran_remembers_who_moved_first}
[+] program says     : BYPASS_CTF{the_machine_that_never_ran_remembers_who_moved_first}
7. Checking the answer with a debugger
