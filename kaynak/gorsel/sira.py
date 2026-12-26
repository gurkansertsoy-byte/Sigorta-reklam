# photo queue (kq.txt) film by film: base photo -> repairs -> new neighbourhood (m_<plate>) -> film plate.   sira.py 8 1 2 ...
import sys
I='/opt/ad/img/'; P='640x1136'; Q='576x1024'; S='720x1280'; W='1088x512'; L='1088x832'
#  plate: (size, seed, example picture or '', neighbourhood edit yes/no)
F={8:dict(f8_ucgen=(P,11,'',1),f8_ara112=(P,12,'',1),f8_acente=(P,11,'f8_ucgen_11.png@0.2-0.85',1)),
   1:dict(f1_berber=(S,11,'',1),f1_aile=(P,11,'',1),f1_araba=(P,11,'',1),f1_apartman=(Q,21,'',2),f1_deprem=(W,22,'',0),f1_yangin=(W,21,'',0),f1_su2=(W,21,'',0),f1_hasta=(L,11,'',0)),
   2:dict(f2_cekici=(P,14,'',0),f2_park=(Q,11,'',1)),
   5:dict(f5_erkek=(P,11,'',0),f5_kadin=(P,11,'',3),f5_cift=(P,11,'',0),f5_dort=(P,11,'',0),f5_uc=(P,11,'',1),f5_muayene=(P,11,'',0),f5_kontrol=(P,11,'',0)),
   12:dict(f12_bisiklet=(P,12,'',1),f12_cizgi=(P,12,'',0),f12_sofra=(P,12,'',1)),
   11:dict(f11_vapur=(P,11,'',0),f11_masa=(P,11,'f11_vapur_11.png@0.25-0.85',1),f11_sahil=(Q,12,'f11_vapur_11.png@0.25-0.85',0)),
   10:dict(f10_cift=(P,11,'',0),f10_hamile=(P,12,'f10_cift_11.png@0.25-0.85',0),f10_ip=(Q,11,'',1),f10_bebek=(P,11,'f10_cift_11.png@0.25-0.85',0)),
   9:dict(f9_duzen=(P,11,'',1),f9_bina=(Q,21,'',0),f9_avize=(Q,21,'',0),f9_dagilmis=(Q,22,'',2)),
   3:dict(f3_aile=(P,11,'',1),f3_ev=(Q,21,'',0),f3_salon=(Q,21,'',2),f3_deprem=(W,21,'',0),f3_sel=(W,21,'',0),f3_yangin=(W,21,'',0),f3_firtina=(L,21,'',0)),
   4:dict(f4_kepenk=(P,11,'',1),f4_dukkan=(P,11,'f4_kepenk_11.png@0.25-0.85',0),f4_kivilcim=(Q,11,'',0),f4_duman=(Q,22,'',0)),
   7:dict(f7_telefon=(P,13,'',0),f7_araba=(Q,11,'',1)),
   6:dict(f6_kapi=(Q,11,'',1))}
def satirlar(n):
    o=[]
    for k,(s,sd,ref,m) in F[n].items():
        o.append(f'{k} {s} {sd}'+(f' ref={I}{ref}' if ref else ''))
        if m in(1,3): o+=[f'B {k} {k}_{sd}.png',f'm_{k} {s} 21 ref={I}b_{k}.png']
        if m==2: o.append(f'm_{k} {s} 21 ref={I}{k}_{sd}.png')      # painted over the photo as it is
        if m==3: o.append(f'm_f5_kadinb {s} 21 ref={I}m_f5_kadin_21.png')
        o.append('PREP '+k)
        if k=='f1_apartman': o+=[f'f1_apt_off {s} 21 ref={I}m_{k}_21.png','PREP f1_apt_off',f'f1_apt_ok {s} 21 ref={I}m_{k}_21.png','PREP f1_apt_ok']
        if k=='f3_salon': o+=[f'f3_salon_off {s} 22 ref={I}m_{k}_21.png','PREP f3_salon_off']
        if k=='f3_ev': o+=[f'f3_ev_off {s} 22 ref={I}{k}_{sd}.png','PREP f3_ev_off']
        if k=='f9_avize': o+=[f'f9_avize_bos {s} 21 ref={I}{k}_{sd}.png','PREP f9_avize_bos']
    return o
if __name__=='__main__':
    for n in sys.argv[1:]: print('\n'.join(satirlar(int(n))))
