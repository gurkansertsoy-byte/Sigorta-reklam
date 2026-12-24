# clip lengths: shot seconds (with cross-fade) at about 0.85 speed -> 1+8k pictures.  klipler.py list|pick <plate> <clip name>
import sys,os
SHOT=dict(f1_far=2.5,f1_berber=2.5,f1_aile=2.5,f1_araba=2.5,f2_cam=2.5,f2_cekici=2.5,f3_aile=3.,f4_kepenk=3.75,f4_dukkan=3.75,f5_muayene=2.25,f5_erkek=1.5,f5_kadin=1.5,f5_cift=1.5,f5_uc=1.5,f5_dort=1.5,f5_kontrol=3.75,f6_kapi=2.5,f7_araba=2.7,f7_telefon=3.25,
 f8_ucgen=3.75,f8_ara112=3.125,f8_foto=3.125,f8_tutanak=3.125,f8_acente=3.125,f9_duzen=3.75,f10_ip=3.,f10_cift=3.,f10_hamile=3.,f10_el=2.25,f11_vapur=3.,f11_masa=4.5,f11_sahil=3.75,f12_bisiklet=3.,f12_cizgi=3.,f12_sofra=6.)
def frames(s,sp=.85,mx=81): return min(mx,1+8*max(4,round((24*sp*(s+.3)-1)/8)))
if __name__=='__main__':
    if sys.argv[1]=='list':
        tot=0
        for k,s in SHOT.items(): n=frames(s); t=(n-1)//8+1; tot+=t*350; print(k,s,n,'speed %.2f'%min(1,(n-1)/24/(s+.3)))
        print('tokens',tot)
    if sys.argv[1]=='pick':
        d=f'/opt/ad/clip/{sys.argv[2]}_hd.npy'
        if os.path.lexists(d): os.remove(d)
        os.symlink(f'/opt/ad/clip/{sys.argv[3]}_hd.npy',d); print(d,'->',sys.argv[3])
