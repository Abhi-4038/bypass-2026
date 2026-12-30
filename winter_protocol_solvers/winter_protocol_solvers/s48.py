from lib import *
d=json.load(open('r48.json'));O=[c['observations'][0]['json'] for c in d['cases']]
a1=road(O[0]);a2=subset(O[1]);print(chk(a1,O[0]),chk(a2,O[1]))
open('ans48.txt','w').write(a1+'\n'+a2)
