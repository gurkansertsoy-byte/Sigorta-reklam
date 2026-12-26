# Only some seconds of a finished film are drawn again; everything outside the key pictures around them stays bit for bit as it is, the sound too.
#   yama.py number t0 t1 [old.mp4]      old film: out/son/<name>.mp4, new film: out/<name>.mp4 ; the pictures right before t0 and after t1 must fit (same camera way): look at both joins
import sys,subprocess,os,time,shutil; sys.path.insert(0,'/opt/ad/comp'); import engine,filmler
from engine import *
def sor(*a): return subprocess.run(['ffprobe','-v','error',*a],capture_output=True,text=True,check=True).stdout
def nal(f): return subprocess.run(['ffmpeg','-v','error','-i',f,'-map','0:v','-c','copy','-bsf:v','h264_mp4toannexb','-frames:v','1','-f','h264','-'],capture_output=True,check=True).stdout.split(b'\x00\x00\x00\x01')
if __name__=='__main__':
    n,t0,t1=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); film=getattr(filmler,f'F{n}')(); alt=sys.argv[4] if len(sys.argv)>4 else f'/opt/ad/out/son/{film.name}.mp4'; out=f'/opt/ad/out/{film.name}.mp4'; D=f'/opt/ad/out/yama{n}/'; shutil.rmtree(D,ignore_errors=True); os.makedirs(D); T=time.time()
    K=[int(round(float(x.strip(',\n '))*FPS)) for x in sor('-select_streams','v','-skip_frame','nokey','-show_entries','frame=pts_time','-of','csv=p=0',alt).split() if x.strip(', ')]
    i0,i1=int(round(t0*FPS)),min(film.N,int(round(t1*FPS))); a=max(k for k in K if k<=i0); b=min([k for k in K if k>=i1]+[film.N]); print(f'{film.name}: new pictures {i0}..{i1-1}, encoded again {a}..{b-1} of {film.N}',flush=True)
    engine.FILM=film; engine.CODE=engine._code(film); engine.WAIT=engine._wait(); os.makedirs(engine.FC+film.name,exist_ok=True)
    raw=['-f','rawvideo','-pix_fmt','yuv420p']; sz=['-s',f'{W}x{H}','-r',str(FPS)]
    def eski(x,y,f): subprocess.run(['ffmpeg','-y','-v','error','-i',alt,'-map','0:v','-vf',f'select=between(n\\,{x}\\,{y-1})','-fps_mode','passthrough',*raw,f],check=True) if y>x else open(f,'wb').close()
    eski(a,i0,D+'1.yuv'); eski(i1,b,D+'3.yuv')
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24',*sz,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv',*raw,D+'2.yuv'],stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for q in pool.imap(engine._w,range(i0,i1),chunksize=2): p.stdin.write(q)
    p.stdin.close(); p.wait(); mr='%dk'%min(16000,int(27.6e6*8/film.dur/1000-256))      # the same settings as in engine.run
    def kod(mr,buf):
        e=subprocess.Popen(['ffmpeg','-y','-v','error',*raw,*sz,'-color_range','tv','-i','-','-c:v','libx264','-preset','medium','-crf','17','-maxrate',mr,'-bufsize',buf,'-profile:v','high','-level','4.2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','120','-movflags','+faststart',D+'yeni.mp4'],stdin=subprocess.PIPE)
        for f in '123':
            with open(D+f+'.yuv','rb') as h: shutil.copyfileobj(h,e.stdin,1<<24)
        e.stdin.close(); e.wait()
    kod(mr,'24M')
    # the whole film stays under 30 MB: the new part may take what the old one took and what is still free
    L=[x.split(',') for x in sor('-select_streams','v','-show_entries','packet=pts_time,size','-of','csv=p=0',alt).split()]; eskib=sum(int(x[1]) for x in L if a<=int(round(float(x[0])*FPS))<b); izin=29.8e6-os.path.getsize(alt)+eskib
    if os.path.getsize(D+'yeni.mp4')>izin:
        r=(izin*8*.985-3.6e6)/((b-a)/FPS); print('  part %.1f MB, allowed %.1f: again with at most %.1f Mbit/s'%(os.path.getsize(D+'yeni.mp4')/1e6,izin/1e6,r/1e6),flush=True); kod('%dk'%(r/1000),'4M')
    for f in '123': os.remove(D+f+'.yuv')
    A,B=([x.split(b'\x00\x00\x01')[0].rstrip(b'\x00') for x in nal(q) if x and x[0]&31 in (7,8)] for q in (alt,D+'yeni.mp4')); assert len(A)>1 and A==B,('the stream heads differ',[x[:40] for x in A],[x[:40] for x in B])
    kes=','.join('%.4f'%(k/FPS-.004) for k in (a,b) if 0<k<film.N)
    L=[D+'yeni.mp4']
    if kes:
        subprocess.run(['ffmpeg','-y','-v','error','-i',alt,'-map','0:v','-c','copy','-f','segment','-segment_times',kes,'-reset_timestamps','1',D+'p%d.mp4'],check=True)
        if a>0: L.insert(0,D+'p0.mp4')
        if b<film.N: L.append(D+f'p{2 if a>0 else 1}.mp4')
    open(D+'l.txt','w').write('ffconcat version 1.0\n'+''.join(f"file '{x}'\n" for x in L))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',D+'l.txt','-i',alt,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',out],check=True)
    # test: number of pictures, and the untouched ones are the same
    def ozet(f): return [x.split(',')[-1].strip() for x in subprocess.run(['ffmpeg','-v','error','-i',f,'-map','0:v','-f','framemd5','-'],capture_output=True,text=True,check=True).stdout.splitlines() if x and x[0]!='#']
    x,y=ozet(alt),ozet(out); assert len(y)==film.N==len(x),(len(x),len(y),film.N); g=[i for i in range(film.N) if x[i]!=y[i]]; assert not g or (min(g)>=a and max(g)<b),(min(g),max(g)); shutil.rmtree(D)
    print(film.name,out,'%d pictures, %d drawn again, %d the same, %.1f MB, %.0fs'%(len(y),i1-i0,film.N-len(g),os.path.getsize(out)/1e6,time.time()-T))
