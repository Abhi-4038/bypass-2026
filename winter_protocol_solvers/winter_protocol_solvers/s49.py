from lib import *
d=json.load(open('r49.json'));O=[c['observations'][0]['json'] for c in d['cases']]
open('ans49.txt','w').write(parities(O[0])+'\n'+projection(O[1]))
