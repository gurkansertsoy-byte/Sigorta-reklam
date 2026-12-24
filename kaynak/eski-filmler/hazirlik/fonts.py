import glob,os,io
from fontTools.ttLib import TTFont
from fontTools import merge
os.makedirs('/opt/ad/ttf',exist_ok=True)
jobs={'BarlowCondensed':('barlow-condensed',[400,500,600,700,800]),'Barlow':('barlow',[400,500,600,700]),'Bebas':('bebas-neue',[400]),'Anton':('anton',[400]),'Oswald':('oswald',[500,600,700]),'SairaCondensed':('saira-condensed',[500,600,700,800]),'Inter':('inter',[400,500,600,700])}
for out,(p,ws) in jobs.items():
    for w in ws:
        fs=[]
        for sub in ('latin','latin-ext'):
            f=f'/opt/ad/npm/fonts/{p}/package/files/{p}-{sub}-{w}-normal.woff2'
            if not os.path.exists(f): print('missing',f); continue
            t=TTFont(f); t.flavor=None; q=f'/tmp/_{out}{w}{sub}.ttf'; t.save(q); fs.append(q)
        try:
            m=merge.Merger().merge(fs); m.save(f'/opt/ad/ttf/{out}-{w}.ttf'); cm=m.getBestCmap(); miss=[c for c in 'İıŞşĞğÇçÖöÜüÂâ–’“”&%0123456789' if ord(c) not in cm]; print(out,w,'glyphs',len(cm),'missing',miss)
        except Exception as e: print('ERR',out,w,repr(e)[:120])
