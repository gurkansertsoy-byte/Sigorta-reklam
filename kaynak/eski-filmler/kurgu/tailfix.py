# tailfix.py : new end-card text without touching the approved picture. Keeps every encoded frame before the last key frame
# that precedes the small print, renders only the rest again with the same encoder settings, and puts the original sound back.
import sys,os,subprocess,json; sys.path.insert(0,'/opt/ad/comp')
import films,engine,parts
OLD,TMP,NEW='/opt/ad/out/once','/opt/ad/out/tail','/opt/ad/final'; os.makedirs(TMP,exist_ok=True)
def sh(*a): return subprocess.run(a,check=True,capture_output=True,text=True).stdout
def legal_start(F): return max(x.t0 for x in F.texts if isinstance(x,parts.Text))     # the small print is the last text to appear
def one(key,name,procs):
    F=films.ALL[key](); old=f'{OLD}/{name}.mp4'; T=legal_start(F)
    K=[float(l.split(',')[0]) for l in sh('ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time,flags','-of','csv=p=0',old).split('\n') if ',K' in l]
    k=round(max(x for x in K if x<=T)*24); a,b=f'{TMP}/{name}_a.mp4',f'{TMP}/{name}_b.mp4'
    sh('ffmpeg','-y','-v','error','-i',old,'-map','0:v','-c','copy','-frames:v',str(k),a)
    engine.run(F,b,procs=procs,crf=20,rng=range(k,F.N))
    x=[json.loads(sh('ffprobe','-v','error','-select_streams','v','-show_entries','stream=extradata_hash,nb_frames','-show_data_hash','md5','-of','json',f))['streams'][0] for f in (a,b)]
    assert x[0]['extradata_hash']==x[1]['extradata_hash'],'encoder headers differ'; assert int(x[0]['nb_frames'])==k and int(x[1]['nb_frames'])==F.N-k,x
    l=f'{TMP}/{name}.txt'; open(l,'w').write(f"file '{a}'\nfile '{b}'\n")
    sh('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',l,'-i',old,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',f'{NEW}/{name}.mp4')
    print(f'TAMAM {name}: yazi {T:.2f} sn, ekleme {k/24:.3f} sn, yeni {F.N-k} kare',flush=True)
if __name__=='__main__':
    for x in sys.argv[2:]: k,n=x.split(':'); one(k,n,int(sys.argv[1]))
