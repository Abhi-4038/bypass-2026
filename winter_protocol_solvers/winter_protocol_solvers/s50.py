from lib import *
d=json.load(open('r50.json'));O=[c['observations'][0]['json'] for c in d['cases']]
a2=feedcell(O[1]);print(chk(a2,O[1]));open('ans50.txt','w').write(cages(O[0])+'\n'+a2)
