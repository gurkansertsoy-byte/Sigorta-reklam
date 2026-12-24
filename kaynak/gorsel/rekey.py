# after a change that does not touch the look of the given films: give their kept frames the new base code (only frames whose own shot is unchanged)
import sys,json,glob,os; sys.path[:0]=['/opt/ad/comp','/opt/ad/src']
import engine as E,filmler as F
for k in sys.argv[1].split():
    f=E.FILM=F.ALL[k](); E.CODE=E._code(f); n=m=0
    for p in glob.glob(E.FC+f.name+'/*.k'):
        d=json.load(open(p)); w=E._key(int(os.path.basename(p)[:4]))
        if d['c'][40:]==w[40:]: d['c']=w; json.dump(d,open(p,'w')); n+=1
        else: m+=1
    print(k,'kept',n,'outdated',m)
