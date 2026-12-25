# one film to a file:  film.py number [first second, last second] [out]
import sys; sys.path.insert(0,'/opt/ad/comp'); import engine,filmler
n=int(sys.argv[1]); f=getattr(filmler,f'F{n}')(); a,b=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,f.dur); out=sys.argv[4] if len(sys.argv)>4 else f'/opt/ad/out/{f.name}.mp4'
full=(a,b)==(0,f.dur); engine.run(f,out,f'/opt/ad/wav/{f.name}.wav' if full else None,rng=None if full else range(int(a*60),int(b*60)))
