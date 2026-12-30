import json
from sympy import isprime
d = json.load(open("beacon.json"))
p, g, A = d["p"], d["g"], d["A"]
print(p.bit_length(), isprime(p), A < p)
Output:
525 True True
What this rules out and what it leaves:
• p is prime, so there is no CRT trick on p itself (that would apply if p were composite).
