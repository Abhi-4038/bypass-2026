import sys, json
from base import dec
n = int(sys.argv[1])
prev = open(f'ans{n-1}.txt').read()
d = json.loads(dec(n, prev))
json.dump(d, open(f'r{n}.json', 'w'))
for i, c in enumerate(d['cases']):
    print('###', i, c['record']); print(c['specification'])
    for o in c['observations']:
        print('  ', o['name'], str(o.get('json', o))[:250])
Tools used (Python 3.13):
6 / 29

Library
Used for
ortools (CP-SAT, min-cost flow)
Anything with “exactly k observations are false”: each
observation gets a Boolean “is bad” variable that
