# LTX-2.3 image-to-video (video branch only, sound is made elsewhere) on OpenVINO. Weights: 22B distilled 1.1, Q4_K_M.
import sys,os; sys.path.insert(0,'/opt/ad/src')
from fx2 import *
from fx2 import G as _G
L_=os.path.realpath('/opt/ad')+'/../models/ltx/'; D=4096; HD=32
SIG=(1.,.99375,.9875,.98125,.975,.909375,.725,.421875,0.)
class GG(_G):
    def q4k(s,n):
        """exact Q4_K: u4 values, one float scale and one float zero point for every 32 weights"""
        d,ty,off=s.T[n]; assert ty==12; c=int(np.prod(d)); o=s.b+off; b=s.mm[o:o+c//256*144].reshape(-1,144); dd=b[:,:2].copy().view('<f2').astype('f4'); dm=b[:,2:4].copy().view('<f2').astype('f4'); z=b[:,4:16]; q=b[:,16:].reshape(-1,4,1,32)
        a,m,h=z[:,:4],z[:,4:8],z[:,8:]; ls=np.concatenate([a&63,(h&15)|((a>>2)&48)],1).astype('f4')*dd; lm=np.concatenate([m&63,(h>>4)|((m>>2)&48)],1).astype('f4')*dm
        v=np.concatenate([q&15,q>>4],2).reshape(-1,32); S=ls.reshape(-1); Z=lm.reshape(-1); e=S==0; S=np.where(e,np.where(Z>0,Z,1),S); v=np.where(e[:,None],0,v).astype('u1'); g=d[1]//32
        nb=np.ascontiguousarray(v[:,0::2]|(v[:,1::2]<<4)).reshape(-1); t=ov.Tensor(nb,[d[0],g,32],ov.Type.u4); KEEP.append((nb,t)); return t,S.reshape(d[0],g,1).astype('f4'),(Z/S).reshape(d[0],g,1).astype('f4')
    def q6k(s,n):
        d,ty,off=s.T[n]; assert ty==14; c=int(np.prod(d)); o=s.b+off; b=s.mm[o:o+c//256*210].reshape(-1,210); ql=b[:,:128].reshape(-1,2,64); qh=b[:,128:192].reshape(-1,1,64); sc=b[:,192:208].copy().view('i1').astype('f4'); dd=b[:,208:].copy().view('<f2').astype('f4')
        lo=np.stack([ql&15,ql>>4],2).reshape(-1,4,64)
        lo=np.stack([ql[:,0]&15,ql[:,0]>>4,ql[:,1]&15,ql[:,1]>>4],1) if 0 else None
        q=np.empty((b.shape[0],256),'u1'); qlf=b[:,:128]; qhf=b[:,128:192]
        for j in range(2):
            l=qlf[:,64*j:64*j+64]; h=qhf[:,32*j:32*j+32]; q[:,128*j:128*j+32]=(l[:,:32]&15)|((h&3)<<4); q[:,128*j+32:128*j+64]=(l[:,32:]&15)|(((h>>2)&3)<<4); q[:,128*j+64:128*j+96]=(l[:,:32]>>4)|(((h>>4)&3)<<4); q[:,128*j+96:128*j+128]=(l[:,32:]>>4)|((h>>6)<<4)
        return ((q.astype('f4')-32).reshape(-1,16,16)*(sc*dd)[:,:,None]).reshape(d)
    def w(s,n):
        ty=s.T[n][1]
        if ty==12: t,S,Z=s.q4k(n); d=s.T[n][0]; return O.reshape(O.multiply(O.subtract(O.convert(O.constant(t),F),C(Z)),C(S)),I(d),False)
        if ty==14: a=s.q6k(n); k=np.abs(a).max(1,keepdims=True)/127+1e-12; return O.multiply(O.convert(O.constant(np.rint(a/k).astype('i1')),F),C(k))
        return bfc(tobf(s.raw(n)),s.T[n][0])
    def lin(s,x,n): y=O.matmul(x,s.w(n+'.weight'),False,True); return O.add(y,C(s.raw(n+'.bias'))) if n+'.bias' in s.T else y
KEEP=[]
def bfc(u2,shape):
    """bf16 constant straight from its bytes (numpy has no such type)"""
    b=np.ascontiguousarray(u2).view('u1').reshape(-1); t=ov.Tensor(b,list(shape),ov.Type.bf16); KEEP.append((b,t)); return O.convert(O.constant(t),F)
def tobf(a): return ((np.ascontiguousarray(a,'<f4').view('<u4')+0x8000)>>16).astype('<u2')
def rn(x,eps=1e-6): return O.divide(x,O.sqrt(O.add(O.reduce_mean(O.power(x,C(2.)),I([-1]),True),C(eps))))
def hs(x): return O.transpose(O.reshape(x,I([0,0,HD,-1]),True),I([0,2,1,3]))
def rot(x,cos,sin): a,b=O.split(x,I(-1),2).outputs(); return O.concat([O.subtract(O.multiply(a,cos),O.multiply(b,sin)),O.add(O.multiply(a,sin),O.multiply(b,cos))],-1)
def attention(g,x,ctx,p,pe=None):
    q=O.multiply(rn(g.lin(x,p+'to_q'),1e-5),C(g.raw(p+'q_norm.weight'))); k=O.multiply(rn(g.lin(ctx,p+'to_k'),1e-5),C(g.raw(p+'k_norm.weight'))); v=g.lin(ctx,p+'to_v'); q,k,v=hs(q),hs(k),hs(v)
    if pe: q,k=rot(q,*pe),rot(k,*pe)
    y=O.scaled_dot_product_attention(q,k,v); gt=O.multiply(O.sigmoid(g.lin(x,p+'to_gate_logits')),C(2.)); y=O.multiply(O.transpose(y,I([0,2,1,3])),O.unsqueeze(gt,I(-1))); return g.lin(O.reshape(y,I([0,0,-1]),True),p+'to_out.0')
def md(x,sh,sc): return O.add(O.multiply(x,O.add(sc,C(1.))),sh)
PARTS=6; NL=48; OVD=L_+'ov/'
def dit(k):
    """part k of the transformer (8 of 48 layers); parts are run one after another"""
    g=GG(L_+'ltx-2.3-22b-distilled-1.1-Q4_K_M.gguf'); P=lambda s_,n,t=F: O.parameter(s_,t,name=n); n=NL//PARTS; inp=[]
    idx=P([-1],'idx',np.int64); tm=P([2,9,D],'tm'); pm=P([1,2,D],'pm'); ctx=P([1,-1,D],'ctx'); cos=P([1,HD,-1,64],'cos'); sin=P([1,HD,-1,64],'sin'); inp=[idx,tm,pm,ctx,cos,sin]
    def pick(t,n): return O.split(O.gather(t,idx,I(1)),I(0),n).outputs()       # t: [n,2,D] -> n x [1,N,D]
    if k==0: x=P([1,-1,128],'x'); inp.append(x); h=g.lin(x,'patchify_proj')
    else: h=P([1,-1,D],'h'); inp.append(h)
    for i in range(k*n,k*n+n):
        b=f'transformer_blocks.{i}.'; m=pick(O.transpose(O.add(tm,C(g.raw(b+'scale_shift_table')[None])),I([1,0,2])),9); ps,pc=O.split(O.add(pm,C(g.raw(b+'prompt_scale_shift_table')[None])),I(1),2).outputs()
        z=md(rn(h),m[0],m[1]); h=O.add(h,O.multiply(attention(g,z,z,b+'attn1.',(cos,sin)),m[2])); h=O.add(h,O.multiply(attention(g,md(rn(h),m[6],m[7]),md(ctx,ps,pc),b+'attn2.'),m[8]))
        h=O.add(h,O.multiply(g.lin(O.gelu(g.lin(md(rn(h),m[3],m[4]),b+'ff.net.0.proj'),'tanh'),b+'ff.net.2'),m[5]))
    if k==PARTS-1: em=P([2,1,D],'em'); inp.append(em); sh,sc=pick(O.transpose(O.add(em,C(g.raw('scale_shift_table')[None])),I([1,0,2])),2); h=g.lin(md(ln(h),sh,sc),'proj_out')
    return ov.Model([h],inp,f'ltx{k}')
def export():
    import gc; os.makedirs(OVD,exist_ok=True)
    for k in range(PARTS):
        if os.path.exists(OVD+f'p{k}.xml'): continue
        t=time.time(); m=dit(k); ov.save_model(m,OVD+f't{k}.xml',compress_to_fp16=False); del m; KEEP.clear(); gc.collect(); os.rename(OVD+f't{k}.bin',OVD+f'p{k}.bin'); os.rename(OVD+f't{k}.xml',OVD+f'p{k}.xml'); print('part',k,'%.0fs'%(time.time()-t),'%.2f GB'%(os.path.getsize(OVD+f'p{k}.bin')/1e9),flush=True)
    m=Mods(); np.savez(OVD+'mods.npz',**{f'{a}{i}':v for a,L in m.p.items() for i,v in enumerate(L)}); print('EXPORTED',flush=True)
class Mods:
    """time-dependent modulation, worked out once with numpy"""
    def __init__(s):
        s.p={}
        if os.path.exists(OVD+'mods.npz'): z=np.load(OVD+'mods.npz'); s.p={a:[z[f'{a}{i}'] for i in range(6)] for a in('adaln_single','prompt_adaln_single')}; return
        g=GG(L_+'ltx-2.3-22b-distilled-1.1-Q4_K_M.gguf')
        for a in('adaln_single','prompt_adaln_single'): s.p[a]=[np.array(g.raw(f'{a}.{k}')) for k in('emb.timestep_embedder.linear_1.weight','emb.timestep_embedder.linear_1.bias','emb.timestep_embedder.linear_2.weight','emb.timestep_embedder.linear_2.bias','linear.weight','linear.bias')]
    def f(s,a,sig):
        w1,b1,w2,b2,w3,b3=s.p[a]; q=np.exp(-np.log(10000.)*np.arange(128)/128)*sig*1000; e=np.concatenate([np.cos(q),np.sin(q)]).astype('f4'); sl=lambda v: v/(1+np.exp(-v)); e=w2@sl(w1@e+b1)+b2; return (w3@sl(e)+b3).reshape(-1,D),e
    def __call__(s,sig):
        a0,e0=s.f('adaln_single',0.); a1,e1=s.f('adaln_single',sig); p,_=s.f('prompt_adaln_single',sig); return dict(tm=np.stack([a0,a1]).astype('f4'),em=np.stack([e0,e1])[:,None].astype('f4'),pm=p[None].astype('f4'))
def pos(T,H,W,fps=24.,end=False):
    """end: one more picture (key frame) at the first moment of the last latent, one picture long"""
    nf=D//6; ind=np.exp(np.log(10000.)*np.arange(nf)/(nf-1))*np.pi/2; ct=lambda i: max(0.,i*8+1-8)/fps
    t=np.array([.5*(ct(i)+ct(i+1)) for i in range(T)])/20; h=(np.arange(H)*32+16)/2048; w=(np.arange(W)*32+16)/2048; t=np.r_[t,((T-2)*8+1.5)/fps/20] if end else t; c=np.stack(np.meshgrid(t,h,w,indexing='ij'),-1).reshape(-1,3)*2-1
    f=np.zeros((len(c),D//2)); f[:,D//2-3*nf:]=(ind[None,:,None]*c[:,None,:]).reshape(len(c),-1); f=f.reshape(len(c),HD,64).transpose(1,0,2)[None]; return np.cos(f).astype('f4'),np.sin(f).astype('f4')
# ---------- video VAE (32x32x8, 128 channels)
class VW(ST):
    def bf(s,k): e=s.d[k]; assert e['dtype']=='BF16'; a,b=e['data_offsets']; return bfc(np.array(s.mm[s.b+a:s.b+b]).view('<u2'),e['shape'])
def c3(w,x,n,causal):
    a=O.gather(x,I([0]),I(2)); z=O.gather(x,I([-1]),I(2)); x=O.concat([a,a,x] if causal else [a,x,z],2); y=O.convolution(x,w.bf(n+'.conv.weight'),[1,1,1],[0,1,1],[0,1,1],[1,1,1]); return O.add(y,C(w[n+'.conv.bias'].reshape(1,-1,1,1,1)))
def pn(x,eps=1e-6): return O.divide(x,O.sqrt(O.add(O.reduce_mean(O.power(x,C(2.)),I([1]),True),C(eps))))
def rb3(w,x,n,ca):
    j=0
    while f'{n}.res_blocks.{j}.conv1.conv.weight' in w.d: p=f'{n}.res_blocks.{j}.'; x=O.add(x,c3(w,silu(pn(c3(w,silu(pn(x)),p+'conv1',ca))),p+'conv2',ca)); j+=1
    return x
def up(x,ft,fs,s):
    """s=(C,T,H,W) of x ; pixel shuffle, first frame dropped when time doubles"""
    c,t,h,w=s
    if fs==2: c//=2; x=O.reshape(O.transpose(O.reshape(x,I([1,c,2,t*h,w]),False),I([0,1,3,4,2])),I([1,c,t,h,w*2]),False); w*=2; c//=2; x=O.reshape(O.transpose(O.reshape(x,I([1,c,2,t,h,w]),False),I([0,1,3,4,2,5])),I([1,c,t,h*2,w]),False); h*=2
    if ft==2: c//=2; x=O.reshape(O.transpose(O.reshape(x,I([1,c,2,t,h*w]),False),I([0,1,3,2,4])),I([1,c,t*2,h,w]),False); t=t*2-1; x=O.slice(x,I([1]),I([t+1]),I([1]),I([2]))
    return x,(c,t,h,w)
def vdec(T,H,W):
    w=VW(L_+'video_vae.safetensors'); z=O.parameter([1,128,T,H,W],F,name='z'); st=lambda k: C(w[f'per_channel_statistics.{k}-of-means'].reshape(1,-1,1,1,1)); x=O.add(O.multiply(z,st('std')),st('mean')); x=c3(w,x,'decoder.conv_in',False); s=(w.d['decoder.conv_in.conv.weight']['shape'][0],T,H,W)
    for i,k in enumerate((None,(2,2),None,(2,2),None,(2,1),None,(1,2),None)):
        n=f'decoder.up_blocks.{i}'
        if k is None: x=rb3(w,x,n,False)
        else: x=c3(w,x,n+'.conv',False); x,s=up(x,*k,(w.d[n+'.conv.conv.weight']['shape'][0],)+s[1:])
    x=c3(w,silu(pn(x,1e-8)),'decoder.conv_out',False); return ov.Model([x],[z],'vdec')
def down(x,ft,fs,s):
    c,t,h,w=s
    if ft==2: x=O.reshape(O.transpose(O.reshape(x,I([1,c,t//2,2,h*w]),False),I([0,1,3,2,4])),I([1,c*2,t//2,h,w]),False); c*=2; t//=2
    if fs==2: x=O.reshape(O.transpose(O.reshape(x,I([1,c,t,h//2,2,w]),False),I([0,1,4,2,3,5])),I([1,c*2,t,h//2,w]),False); c*=2; h//=2; x=O.reshape(O.transpose(O.reshape(x,I([1,c,t*h,w//2,2]),False),I([0,1,4,2,3])),I([1,c*2,t,h,w//2]),False); c*=2; w//=2
    return x,(c,t,h,w)
def venc(H,W,T=1):
    """T frames (1 or 8k+1) of 4x4-patched pixels -> normalized latents"""
    w=VW(L_+'video_vae.safetensors'); p=O.parameter([1,48,T,H,W],F,name='p'); x=c3(w,p,'encoder.conv_in',True); s=(128,T,H,W)
    for i,k in enumerate((None,(1,2),None,(2,1),None,(2,2),None,(2,2),None)):
        n=f'encoder.down_blocks.{i}'
        if k is None: x=rb3(w,x,n,True); continue
        if k[0]==2: x=O.concat([O.gather(x,I([0]),I(2)),x],2); s=(s[0],s[1]+1)+s[2:]
        y,sy=down(c3(w,x,n+'.conv',True),*k,(w.d[n+'.conv.conv.weight']['shape'][0],)+s[1:]); r,sr=down(x,*k,s); g=sr[0]//sy[0]; r=O.reshape(O.reduce_mean(O.reshape(r,I([1,sy[0],g,sr[1],sr[2]*sr[3]]),False),I([2]),False),I([1,*sy]),False) if g>1 else r; x=O.add(y,r); s=sy
    x=c3(w,silu(pn(x,1e-8)),'encoder.conv_out',True); x=O.slice(x,I([0]),I([128]),I([1]),I([1])); st=lambda k: C(w[f'per_channel_statistics.{k}-of-means'].reshape(1,-1,1,1,1)); return ov.Model([O.divide(O.subtract(x,st('mean')),st('std'))],[p],'venc')
def patch(v): t,h,w,_=v.shape; a=(v*2-1).astype('f4').reshape(t,h//4,4,w//4,4,3).transpose(5,4,2,0,1,3); return a.reshape(1,48,t,h//4,w//4)             # channel, column, row
def unpatch(a): _,_,t,h,w=a.shape; return np.clip(a.reshape(3,4,4,t,h,w).transpose(3,4,2,5,1,0).reshape(t,h*4,w*4,3)/2+.5,0,1)
def hassas():
    """half precision only where the processor really has it (see fx2.hassas)"""
    try: f=open('/proc/cpuinfo').read()
    except OSError: return 'f32'
    return 'bf16' if 'amx_bf16' in f or 'avx512_bf16' in f else 'f32'
CFG=lambda th=4: {'INFERENCE_PRECISION_HINT':hassas(),'INFERENCE_NUM_THREADS':th,'PERFORMANCE_HINT':'LATENCY'}
def h264(rgb,crf=33):
    """the model was trained on lightly compressed first frames; a perfectly clean one tends to freeze"""
    import subprocess; h,w=rgb.shape[:2]; r=['ffmpeg','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-']; a=subprocess.run(r+['-c:v','libx264','-crf',str(crf),'-pix_fmt','yuv420p','-f','h264','-'],input=(rgb*255+.5).astype('u1').tobytes(),capture_output=True).stdout
    b=subprocess.run(['ffmpeg','-loglevel','error','-f','h264','-i','-','-f','rawvideo','-pix_fmt','rgb24','-'],input=a,capture_output=True).stdout; return np.frombuffer(b,'u1').reshape(h,w,3).astype('f4')/255

if __name__=='__main__' and sys.argv[1]=='export': export()
