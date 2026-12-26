# clips: size, cut and length for every photo that comes to life.   klipler.py list | jobs [plates…] | pick <plate> <clip name>
import sys,os
SHOT=dict(f1_far=2.5,f1_berber=2.5,f1_aile=2.5,f1_araba=2.5,f2_cam=2.5,f2_cekici=2.5,f3_aile=3.,f4_kepenk=3.75,f4_dukkan=3.75,f5_muayene=2.25,f5_erkek=1.5,f5_kadin=1.5,f5_cift=1.5,f5_uc=1.5,f5_dort=1.5,f5_kontrol=3.75,f6_kapi=2.5,f7_araba=2.7,f7_telefon=3.25,
 f8_ucgen=3.75,f8_ara112=3.125,f8_foto=3.125,f8_tutanak2=3.125,f8_acente=3.125,f9_duzen=3.75,f10_ip=3.,f10_cift=3.,f10_hamile=3.,f10_bebek=2.25,f11_vapur=3.,f11_masa=4.5,f11_sahil=3.75,f12_bisiklet=3.,f12_cizgi=3.,f12_sofra=6.)   # seconds on screen
ONE=(448,576,.277); GROUP=(512,672,.261); ALL=(448,800,-1.)          # one or two people / three or more / the whole picture ; last number: everything above it stays the photo
CUT=dict(f1_far=ALL,f1_berber=ALL,f1_aile=GROUP,f2_cam=ALL,f5_uc=GROUP,f5_dort=GROUP,f5_kontrol=GROUP,f7_araba=ALL,f8_foto=ALL,f8_tutanak2=ALL,f10_ip=ALL,f12_sofra=GROUP,f10_hamile=(448,640,.196),
 f1_araba=(448,576,.250),f5_kadin=(448,576,.260),f5_cift=(448,576,.255))
FPS=16; SEED=11; STEPS=5
def frames(s): return 1+8*max(3,round(FPS*.8*(s+.3)/8))
def job(k,seed=SEED): W,H,y=CUT.get(k,ONE); return f'{k} {W}x{H}x{frames(SHOT[k])} {seed} {STEPS} {FPS} {y}'
def cost(k): W,H,_=CUT.get(k,ONE); return W*H//1024*((frames(SHOT[k])-1)//8+1)
if __name__=='__main__':
    a=sys.argv[1]
    if a=='list':
        for k,s in SHOT.items(): n=frames(s); print(job(k),'on screen %.2fs, speed %.2f'%(s,(n-1)/FPS/(s+.3)),cost(k),'tokens')
        print('all',sum(map(cost,SHOT)),'tokens = %.1f h'%(sum(map(cost,SHOT))*STEPS*.036/3600))
    if a=='jobs': print('\n'.join(job(k) for k in sys.argv[2:] or SHOT))
    if a=='pick':
        d=f'/opt/ad/clip/{sys.argv[2]}_hd.npy'
        if os.path.lexists(d): os.remove(d)
        os.symlink(f'/opt/ad/clip/{sys.argv[3]}_hd.npy',d); print(d,'->',sys.argv[3])
