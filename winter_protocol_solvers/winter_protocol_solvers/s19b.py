import json,numpy as np,itertools
from scipy.spatial import cKDTree
d=json.load(open('r19.json'));c=d['cases'][1];ob={x['name']:x['json'] for x in c['observations']}
cat=ob['catalog.json']['stars'];pl=ob['plate.json'];ids=[s[0] for s in cat];P=np.array([s[1:] for s in cat],float);ix={s:i for i,s in enumerate(ids)}
Det=np.array(pl['detected_stars'],float);F=np.array(pl['fiducials'],float);cands=pl['possible_fiducial_ids'];print(len(cat),len(Det),len(cands))
CP=np.array([P[ix[s]] for s in cands]);tol=pl['matching_tolerance'];lo,hi=pl['scale_bounds']
def fitsim(A,B,refl):
    # B ≈ s R A' + t, A' = A with y flipped if refl; complex least squares
    a=A[:,0]+1j*(A[:,1]*(-1 if refl else 1));b=B[:,0]+1j*B[:,1]
    am,bm=a.mean(),b.mean();z=np.vdot(a-am,b-bm)/np.vdot(a-am,a-am);t=bm-z*am
    return z,t
def apply(z,t,A,refl):
    a=A[:,0]+1j*(A[:,1]*(-1 if refl else 1));r=z*a+t;return np.c_[r.real,r.imag]
tree=cKDTree(CP);sols=[]
for i,j in itertools.permutations(range(len(cands)),2):
    for refl in (False,True):
        z,t=fitsim(CP[[i,j]],F[:2],refl)
        if not lo*0.95<=abs(z)<=hi*1.05: continue
        # map remaining fiducials back
        zi=1/z;b=F[2:,0]+1j*F[2:,1];a=zi*(b-t);a=np.c_[a.real,a.imag*(-1 if refl else 1)]
        dd,kk=tree.query(a)
        if (dd*abs(z)<tol*2).all() and len({i,j,*kk})==5:
            idx=[i,j,*kk];z2,t2=fitsim(CP[idx],F,refl);res=np.abs(apply(z2,t2,CP[idx],refl)-F).max()
            sols.append((res,tuple(sorted(cands[k] for k in idx)),refl,z2,t2))
sols.sort(key=lambda s:s[0]);print(len(sols),[(s[0],s[1],abs(s[3])) for s in sols[:4]])
res,fid,refl,z,t=sols[0]
M=apply(z,t,P,refl);dt=cKDTree(Det);dd,kk=dt.query(M)
gen=[ids[i] for i in range(len(ids)) if dd[i]<=tol and ids[i] not in fid];print(len(gen))
a2=','.join(sorted(gen))+'|'+','.join(fid);open('a19b.txt','w').write(a2)
