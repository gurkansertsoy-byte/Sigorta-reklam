# finished films: size, length, sound level, silent or frozen parts.  qc.py folder
import sys,glob,subprocess,re,json,os
from concurrent.futures import ThreadPoolExecutor
def q(f):
    j=json.loads(subprocess.run(['ffprobe','-v','error','-print_format','json','-show_streams','-show_format',f],capture_output=True,text=True).stdout); v=[s for s in j['streams'] if s['codec_type']=='video'][0]; a=[s for s in j['streams'] if s['codec_type']=='audio']
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-filter_complex','[0:v]scale=270:480,freezedetect=n=0.0006:d=0.35[v];[0:a]ebur128=peak=true,silencedetect=n=-55dB:d=0.4[a]','-map','[v]','-map','[a]','-f','null','-'],capture_output=True,text=True).stderr
    I=re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]; P=re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1]; fr=re.findall(r'freeze_start: ([\d.]+)',e); fd=re.findall(r'freeze_duration: ([\d.]+)',e); si=re.findall(r'silence_start: ([\d.]+)',e)
    bad=[]
    if (v['width'],v['height'],v['r_frame_rate'],v['codec_name'],v['pix_fmt'])!=(1080,1920,'24/1','h264','yuv420p'): bad.append('format')
    if not a or a[0]['codec_name']!='aac' or a[0]['sample_rate']!='48000': bad.append('audio')
    d=float(v['duration']); da=float(a[0]['duration']) if a else 0
    if not 10<=d<=30: bad.append('length')
    if abs(d-da)>.12: bad.append(f'audio {da:.2f}')
    if abs(float(I)+14.5)>.6 or float(P)>-.3: bad.append('level')
    return f"{os.path.basename(f):26s} {d:6.2f}s {os.path.getsize(f)/1e6:5.1f} MB  {I} LUFS peak {P}  frozen {list(zip(fr,fd))}  silent {si}  {'OK' if not bad else 'CHECK '+','.join(bad)}"
if __name__=='__main__':
    with ThreadPoolExecutor(2) as p: print('\n'.join(p.map(q,sorted(glob.glob(sys.argv[1]+'/*.mp4')))))
