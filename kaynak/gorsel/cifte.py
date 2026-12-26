# are in-between pictures seen double?  Compares, for the half way between two pictures of the raw 24-fps clip, what both pictures say about the same place.  cifte.py name...
import sys; sys.path.insert(0,'/opt/ad/src')
import numpy as np,ara,parca,klipsil
for n in sys.argv[1:]:
    q=parca.P.get(n,{}); V=np.load(f'/opt/ad/clip/{n}.npy',mmap_mode='r'); V=np.array(V[:q.get('bit',10**6)+1]) if not q.get('sil') else klipsil.sil(np.array(V),**q['sil'])[:q.get('bit',10**6)+1]; ara.IZ=[]
    for i in range(len(V)-1): ara.between(V[i].astype('f4')/255,V[i+1].astype('f4')/255,.5)
    L=[(round(e,2),i,x,y) for i,(e,x,y) in enumerate(ara.IZ)]; print('CIFTE',n,'usual %.2f'%np.median([l[0] for l in L]),'strongest (how strong, picture, x, y):',sorted(L,reverse=True)[:7],flush=True)
