# Winter Protocol: solver scripts

These are the scripts that solved the challenge, one per record.

Setup: `pip install ortools sympy numpy scipy pillow`, then put `Winter_Protocol.txt` in the same folder.

1. `base.py`: decryption (`dec`) and the dispatch DP. `b.py` / `c.py` decrypt records 1 and 2.
2. `python3 nxt.py N`: reads `ans{N-1}.txt`, decrypts record N to `rN.json` and prints its puzzles.
3. `python3 sN.py` (or `sNa.py` + `sNb.py`): solves record N and writes `ansN.txt`.
4. Repeat from record 3 up to 54. `nxt.py 55` raises a JSON error because record 55 is the flag, not JSON;
   print it with `python3 -c "from base import dec; print(dec(55, open('ans54.txt').read()))"`.

`lib.py` holds the reusable solvers for records 48-54. Some scripts are exploratory (a.py, t20.py).
