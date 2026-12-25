# kq.py front|back "<line>" ... : add lines to the picture queue
import sys,fcntl
with open('/opt/ad/kq.txt','a+') as f:
    fcntl.flock(f,2); f.seek(0); L=[l for l in f.read().splitlines() if l.strip()]; n=[a for a in sys.argv[2:] if a=='DUR' or a not in L]; L=n+L if sys.argv[1]=='front' else L+n; f.seek(0); f.truncate(); f.write('\n'.join(L)+'\n'); print(len(L))
