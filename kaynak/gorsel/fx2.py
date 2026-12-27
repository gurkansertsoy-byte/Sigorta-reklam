# FLUX.2-klein-4B (Apache-2.0) image generator on OpenVINO: transformer + decoder graphs built from the GGUF / safetensors weights
import openvino as ov,numpy as np,struct,json,mmap,time,os,sys
from openvino import opset13 as O
M='/opt/ad/../models/'; F=np.float32
def gguf(p):
    f=open(p,'rb'); assert f.read(4)==b'GGUF'; f.read(4); nt,nk=struct.unpack('<QQ',f.read(16)); S={0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'?',10:'Q',11:'q',12:'d'}
    s=lambda: f.read(struct.unpack('<Q',f.read(8))[0]).decode('utf8','replace')
    def val(t):
        if t==8: return s()
        if t==9: et,n=struct.unpack('<IQ',f.read(12)); return [val(et) for _ in range(n)]
        return struct.unpack('<'+S[t],f.read(struct.calcsize('<'+S[t])))[0]
    kv={}
    for _ in range(nk): k=s(); kv[k]=val(struct.unpack('<I',f.read(4))[0])
    T={}
    for _ in range(nt): n=s(); nd,=struct.unpack('<I',f.read(4)); d=struct.unpack('<%dQ'%nd,f.read(8*nd)); ty,off=struct.unpack('<IQ',f.read(12)); T[n]=(d[::-1],ty,off)
    al=kv.get('general.alignment',32); base=(f.tell()+al-1)//al*al; mm=np.memmap(p,np.uint8,'r'); return T,mm,base
def bf16(a): return (a.astype('<u4')<<16).view('<f4')
class G:
    def __init__(s,p): s.T,s.mm,s.b=gguf(p)
    def raw(s,n):
        d,ty,off=s.T[n]; c=int(np.prod(d)); o=s.b+off
        if ty==0: return s.mm[o:o+4*c].view('<f4').reshape(d)
        if ty==1: return s.mm[o:o+2*c].view('<f2').astype('f4').reshape(d)
        if ty==30: return bf16(s.mm[o:o+2*c].view('<u2')).reshape(d)
        if ty==8:                                     # Q8_0: blocks of 32: f16 scale + 32 i8
            b=s.mm[o:o+c//32*34].reshape(-1,34); return b[:,:2].copy().view('<f2').reshape(d[0],-1,1),b[:,2:].copy().view('i1').reshape(d[0],-1,32)
        raise ValueError(ty)
class ST:
    def __init__(s,p):
        f=open(p,'rb'); n,=struct.unpack('<Q',f.read(8)); s.d=json.loads(f.read(n)); s.b=8+n; s.mm=np.memmap(p,np.uint8,'r')
    def __getitem__(s,k):
        e=s.d[k]; a,b=e['data_offsets']; r=s.mm[s.b+a:s.b+b]; t=e['dtype']; return (bf16(r.view('<u2')) if t=='BF16' else r.view({'F32':'<f4','F16':'<f2'}[t]).astype('f4')).reshape(e['shape'])
C=lambda v,t=F: O.constant(np.asarray(v,t))
I=lambda v: O.constant(np.asarray(v,np.int64))
MODE=os.environ.get('FXW','row')                      # row: i8 with one scale per row; grp: exact Q8_0 groups; bf16
def lin(g,x,n):
    w=g.raw(n+'.weight')
    if isinstance(w,tuple):
        sc,q=w
        if MODE=='grp': W=O.reshape(O.multiply(O.convert(O.constant(q),F),O.convert(O.constant(sc),F)),I([q.shape[0],-1]),False)
        else:
            full=(q.astype('f4')*sc.astype('f4')).reshape(q.shape[0],-1)
            if MODE=='bf16': W=O.convert(O.constant(full,dtype=ov.Type.bf16),F)
            else: s=np.abs(full).max(1,keepdims=True)/127; W=O.multiply(O.convert(O.constant(np.rint(full/s).astype('i1')),F),C(s))
    else: W=O.convert(O.constant(np.array(w),dtype=ov.Type.bf16),F)
    return O.matmul(x,W,False,True)
def ln(x): return O.mvn(x,I([-1]),True,1e-6,'inside_sqrt')
def rms(g,x,n): v=O.reduce_mean(O.power(x,C(2.)),I([-1]),True); return O.multiply(O.divide(x,O.sqrt(O.add(v,C(1e-6)))),C(g.raw(n+'.scale')))
def split(x,sizes,ax=-1): return O.variadic_split(x,I(ax),I(sizes)).outputs()
def silu(x): return O.swish(x)
def mod(x,sh,sc): return O.add(O.multiply(x,O.add(sc,C(1.))),sh)
def rope(x,cos,sin):
    a=O.reshape(x,I([0,0,0,-1,2]),True); p=O.split(a,I(-1),2).outputs(); r=O.reshape(O.concat([O.negative(p[1]),p[0]],-1),I([0,0,0,-1]),True); return O.add(O.multiply(x,cos),O.multiply(r,sin))
def heads(x,H=24): return O.transpose(O.reshape(x,I([0,0,H,-1]),True),I([0,2,1,3]))
def attn(q,k,v,cos,sin): 
    y=O.scaled_dot_product_attention(rope(q,cos,sin),rope(k,cos,sin),v); return O.reshape(O.transpose(y,I([0,2,1,3])),I([0,0,-1]),True)
def swiglu(x): a,b=O.split(x,I(-1),2).outputs(); return O.multiply(silu(a),b)
def transformer(path=M+'flux2-klein-4b-Q8_0.gguf',depth=(5,20)):
    g=G(path); D=3072; img=O.parameter([1,-1,128],F,name='img'); txt=O.parameter([1,-1,7680],F,name='txt'); te=O.parameter([1,1,256],F,name='te'); cos=O.parameter([1,1,-1,128],F,name='cos'); sin=O.parameter([1,1,-1,128],F,name='sin'); nt=O.parameter([1],np.int64,name='nt')
    vec=silu(lin(g,silu(lin(g,te,'time_in.in_layer')),'time_in.out_layer')); mi=split(lin(g,vec,'double_stream_modulation_img.lin'),[D]*6); mt=split(lin(g,vec,'double_stream_modulation_txt.lin'),[D]*6); ms=split(lin(g,vec,'single_stream_modulation.lin'),[D]*3)
    x=lin(g,img,'img_in'); c=lin(g,txt,'txt_in'); ts=O.concat([nt,I([-1])],0)
    for i in range(depth[0]):
        b=f'double_blocks.{i}.'; r=[]
        for n,h,m in(('txt',c,mt),('img',x,mi)):
            q,k,v=split(lin(g,mod(ln(h),m[0],m[1]),b+n+'_attn.qkv'),[D]*3); r.append((rms(g,heads(q),b+n+'_attn.norm.query_norm'),rms(g,heads(k),b+n+'_attn.norm.key_norm'),heads(v)))
        y=attn(*[O.concat([r[0][j],r[1][j]],2) for j in range(3)],cos,sin); yt,yi=O.variadic_split(y,I(1),ts).outputs(); o=[]
        for n,h,m,a in(('txt',c,mt,yt),('img',x,mi,yi)):
            h=O.add(h,O.multiply(lin(g,a,b+n+'_attn.proj'),m[2])); h=O.add(h,O.multiply(lin(g,swiglu(lin(g,mod(ln(h),m[3],m[4]),b+n+'_mlp.0')),b+n+'_mlp.2'),m[5])); o.append(h)
        c,x=o
    h=O.concat([c,x],1)
    for i in range(depth[1]):
        b=f'single_blocks.{i}.'; q,k,v,mlp=split(lin(g,mod(ln(h),ms[0],ms[1]),b+'linear1'),[D,D,D,6*D]); a=attn(rms(g,heads(q),b+'norm.query_norm'),rms(g,heads(k),b+'norm.key_norm'),heads(v),cos,sin)
        h=O.add(h,O.multiply(lin(g,O.concat([a,swiglu(mlp)],-1),b+'linear2'),ms[2]))
    x=O.variadic_split(h,I(1),ts).outputs()[1]; sh,sc=O.split(lin(g,vec,'final_layer.adaLN_modulation.1'),I(-1),2).outputs(); return ov.Model([lin(g,mod(ln(x),sh,sc),'final_layer.linear')],[img,txt,te,cos,sin,nt],'klein')
# ---- decoder / encoder (AutoencoderKL, 32 channels, 2x2 patches, batch-norm statistics)
def conv(w,x,n,p=1,s=1,pe=None): 
    k=w[n+'.weight']; y=O.convolution(x,O.convert(O.constant(np.array(k),dtype=ov.Type.bf16),F),[s,s],[p,p] if pe is None else [0,0],[p,p] if pe is None else [1,1],[1,1]); return O.add(y,C(w[n+'.bias'].reshape(1,-1,1,1)))
def gn(w,x,n): return O.group_normalization(x,C(w[n+'.weight']),C(w[n+'.bias']),32,1e-6)
def res(w,x,n):
    h=conv(w,silu(gn(w,x,n+'.norm1')),n+'.conv1'); h=conv(w,silu(gn(w,h,n+'.norm2')),n+'.conv2'); return O.add(conv(w,x,n+'.conv_shortcut',0) if n+'.conv_shortcut.weight' in w.d else x,h)
def vattn(w,x,n):
    h=gn(w,x,n+'.group_norm'); sh=O.shape_of(h); t=O.transpose(O.reshape(h,I([0,0,-1]),True),I([0,2,1])); L=lambda y,k: O.add(O.matmul(y,C(w[f'{n}.{k}.weight']),False,True),C(w[f'{n}.{k}.bias'])); u=lambda y: O.unsqueeze(y,I(1))
    y=O.scaled_dot_product_attention(u(L(t,'to_q')),u(L(t,'to_k')),u(L(t,'to_v'))); return O.add(x,O.reshape(O.transpose(L(O.squeeze(y,I(1)),'to_out.0'),I([0,2,1])),sh,False))
def decoder(h,wd):
    w=ST(M+'flux2_vae.safetensors'); z=O.parameter([1,128,h,wd],F,name='z'); sd=np.sqrt(w['bn.running_var']+1e-4).reshape(1,-1,1,1); x=O.add(O.multiply(z,C(sd)),C(w['bn.running_mean'].reshape(1,-1,1,1)))
    x=O.reshape(x,I([1,32,2,2,h,wd]),False); x=O.reshape(O.transpose(x,I([0,1,4,2,5,3])),I([1,32,h*2,wd*2]),False)
    if 'post_quant_conv.weight' in w.d: x=conv(w,x,'post_quant_conv',0)
    x=conv(w,x,'decoder.conv_in'); x=res(w,x,'decoder.mid_block.resnets.0'); x=vattn(w,x,'decoder.mid_block.attentions.0'); x=res(w,x,'decoder.mid_block.resnets.1')
    for i in range(4):
        for j in range(3): x=res(w,x,f'decoder.up_blocks.{i}.resnets.{j}')
        if i<3: x=O.interpolate(x,C([2.,2.]),'nearest','scales',[0,0],[0,0],'asymmetric','floor',False,-0.75,I([2,3])); x=conv(w,x,f'decoder.up_blocks.{i}.upsamplers.0.conv')
    return ov.Model([conv(w,silu(gn(w,x,'decoder.conv_norm_out')),'decoder.conv_out')],[z],'dec')
def encoder(h,wd):
    w=ST(M+'flux2_vae.safetensors'); p=O.parameter([1,3,h,wd],F,name='p'); x=conv(w,p,'encoder.conv_in')
    for i in range(4):
        for j in range(2): x=res(w,x,f'encoder.down_blocks.{i}.resnets.{j}')
        if i<3: x=conv(w,x,f'encoder.down_blocks.{i}.downsamplers.0.conv',0,2,pe=1)
    x=res(w,x,'encoder.mid_block.resnets.0'); x=vattn(w,x,'encoder.mid_block.attentions.0'); x=res(w,x,'encoder.mid_block.resnets.1'); x=conv(w,silu(gn(w,x,'encoder.conv_norm_out')),'encoder.conv_out')
    if 'quant_conv.weight' in w.d: x=conv(w,x,'quant_conv',0)
    x=O.split(x,I(1),2).outputs()[0]; H,W=h//16,wd//16; x=O.reshape(x,I([1,32,H,2,W,2]),False); x=O.reshape(O.transpose(x,I([0,1,3,5,2,4])),I([1,128,H,W]),False); sd=np.sqrt(w['bn.running_var']+1e-4).reshape(1,-1,1,1)
    return ov.Model([O.divide(O.subtract(x,C(w['bn.running_mean'].reshape(1,-1,1,1))),C(sd))],[p],'enc')
def freqs(ids):
    c,s=[],[]
    for a in range(4):
        om=1./(2000.**(np.arange(0,32,2)/32.)); t=np.outer(ids[:,a],om); c.append(np.repeat(np.cos(t),2,1)); s.append(np.repeat(np.sin(t),2,1))
    return np.concatenate(c,1)[None,None].astype('f4'),np.concatenate(s,1)[None,None].astype('f4')
def ids(nt,h,w,refs=()):
    t=np.zeros((nt,4)); t[:,3]=np.arange(nt); o=[t]
    for k,(a,b) in enumerate([(h,w)]+list(refs)):
        g=np.zeros((a*b,4)); g[:,0]=10*k; g[:,1]=np.repeat(np.arange(a),b); g[:,2]=np.tile(np.arange(b),a); o.append(g)
    return np.concatenate(o)
def sigmas(n,seq):
    a1,b1,a2,b2=8.73809524e-05,1.89833333,.00016927,.45666666; m200=a2*seq+b2; m10=a1*seq+b1; a=(m200-m10)/190; mu=m200 if seq>4300 else a*n+m200-200*a; t=1-np.arange(n+1)/n; s=np.zeros(n+1); k=t>0; s[k]=np.exp(mu)/(np.exp(mu)+(1/t[k]-1)); return s
def temb(s): f=np.exp(-np.log(10000.)*np.arange(128)/128); a=s*1000*f; return np.concatenate([np.cos(a),np.sin(a)])[None,None].astype('f4')
def ir(core,p,make):
    """keeps the graph as a file: its weights are then read through the page cache and do not stay in memory twice"""
    if not os.path.exists(p): m=make(); ov.save_model(m,p+'.tmp.xml',compress_to_fp16=False); del m; os.rename(p+'.tmp.bin',p[:-4]+'.bin'); os.rename(p+'.tmp.xml',p)
    return core.read_model(p)
def trim():
    import gc,ctypes; gc.collect()
    try: ctypes.CDLL('libc.so.6').malloc_trim(0)
    except Exception: pass
def hassas():
    """number format for this processor: half precision only where the processor really has it (on others it is imitated and four times slower than plain f32)"""
    try: f=open('/proc/cpuinfo').read()
    except OSError: return 'f32'
    return 'bf16' if 'amx_bf16' in f or 'avx512_bf16' in f else 'f32'
class Klein:
    def __init__(s,threads=4,prec=None,cache=None):
        prec=prec or hassas()
        s.c=ov.Core(); s.cfg={'INFERENCE_PRECISION_HINT':prec,'INFERENCE_NUM_THREADS':threads,'PERFORMANCE_HINT':'LATENCY'}; s._r=None; s.d={}; s.e={}; s.r
    @property
    def r(s):
        """the transformer, loaded when it is needed (a few seconds from the page cache)"""
        if s._r is None: t=time.time(); m=ir(s.c,M+'klein.xml',transformer); s._r=s.c.compile_model(m,'CPU',s.cfg).create_infer_request(); del m; print('transformer ready %.0fs'%(time.time()-t),flush=True)
        return s._r
    def vae(s,k,h,w):
        q=s.d if k=='d' else s.e
        if (h,w) not in q: q.clear(); trim(); q[(h,w)]=s.c.compile_model((decoder if k=='d' else encoder)(h,w),'CPU',s.cfg).create_infer_request()
        return q[(h,w)]
    def slim(s): s.d.clear(); s.e.clear(); trim()          # the picture decoder keeps about 2 GB of work space: give it back
    def encode(s,rgb): r=s.vae('e',*rgb.shape[:2]); r.infer([(rgb.transpose(2,0,1)[None]*2-1).astype('f4')]); return r.get_output_tensor(0).data.copy()
    def bosalt(s):
        """the transformer goes out of memory (its work space is several GB after a large picture) before the decoder comes in ; it is loaded again for the next picture"""
        s._r=None; trim()
    def decode(s,z): np.save('/opt/ad/img/_son_z.npy',z); s.bosalt(); r=s.vae('d',*z.shape[2:]); r.infer([z.astype('f4')]); return np.clip(r.get_output_tensor(0).data[0].transpose(1,2,0)/2+.5,0,1).copy()
    def __call__(s,txt,W,H,seed,steps=4,refs=(),x=None,log=True,s0=0,noise=None):
        h,w=H//16,W//16; seq=h*w; txt=txt.reshape(1,-1,7680).astype('f4'); nt=txt.shape[1]; R=[s.encode(r) if r.ndim==3 else r for r in refs]; cos,sin=freqs(ids(nt,h,w,[r.shape[2:] for r in R])); fl=lambda z: z.reshape(1,128,-1).transpose(0,2,1); rt=[fl(r) for r in R]; s.slim()
        n=np.random.default_rng(seed).normal(size=(1,seq,128)).astype('f4') if noise is None else noise; sg=sigmas(steps,seq); z=n if x is None else sg[s0]*n+(1-sg[s0])*fl(x); T=time.time()
        for i in range(s0,steps):
            t=time.time(); s.r.infer({'img':np.concatenate([z]+rt,1).astype('f4'),'txt':txt,'te':temb(sg[i]),'cos':cos,'sin':sin,'nt':np.array([nt],np.int64)}); v=s.r.get_output_tensor(0).data[:,:seq]; z=z+(sg[i+1]-sg[i])*v
            if log: print('  step %d %.1fs'%(i,time.time()-t),flush=True)
        o=z.transpose(0,2,1).reshape(1,128,h,w); t=time.time(); im=s.decode(o); 
        if log: print('  decode %.1fs total %.1fs'%(time.time()-t,time.time()-T),flush=True)
        return im
def shift_mu(n,seq):
    a1,b1,a2,b2=8.73809524e-05,1.89833333,.00016927,.45666666; m200=a2*seq+b2; m10=a1*seq+b1; a=(m200-m10)/190; return m200 if seq>4300 else a*n+m200-200*a
def edit(K,rgb,cond,seed=11,mask=None,steps=4,start=1.,ref=True,extra=(),log=True,feather=6):
    """changes a photo. rgb: float 0..1, sides divisible by 16 ; mask: 1 where the picture may change (everything else keeps its exact pixels) ; start<1: only refines (0.3 fine detail, 0.6 new surfaces) ; ref: the photo itself is shown to the model ; extra: more example pictures"""
    import cv2
    H,W=rgb.shape[:2]; h,w=H//16,W//16; seq=h*w; txt=cond.reshape(1,-1,7680).astype('f4'); nt=txt.shape[1]; fl=lambda z: z.reshape(1,128,-1).transpose(0,2,1); z0=K.encode(rgb); R=([z0] if ref else [])+[K.encode(e) for e in extra]; K.slim()
    cos,sin=freqs(ids(nt,h,w,[r.shape[2:] for r in R])); rt=[fl(r) for r in R]; x0=fl(z0); n=np.random.default_rng(seed).normal(size=(1,seq,128)).astype('f4'); mu=shift_mu(steps,seq); em=np.exp(mu); t0=start/(em*(1-start)+start) if start<1 else 1.; t=t0*(1-np.arange(steps+1)/steps); sg=np.zeros(steps+1); k=t>0; sg[k]=em/(em+(1/t[k]-1)); z=sg[0]*n+(1-sg[0])*x0 if start<1 or mask is not None else n
    if start>=1: z=n
    m=None
    if mask is not None: g=cv2.dilate((mask>.02).astype('u1'),np.ones((17,17),'u1')); m=(cv2.resize(g.astype('f4'),(w,h),interpolation=cv2.INTER_AREA)>.02).astype('f4').reshape(1,seq,1)
    T=time.time()
    for i in range(steps):
        K.r.infer({'img':np.concatenate([z]+rt,1).astype('f4'),'txt':txt,'te':temb(sg[i]),'cos':cos,'sin':sin,'nt':np.array([nt],np.int64)}); v=K.r.get_output_tensor(0).data[:,:seq]; z=z+(sg[i+1]-sg[i])*v
        if m is not None: z=z*m+(1-m)*(sg[i+1]*n+(1-sg[i+1])*x0)
        if log: print('  edit step %d sigma %.2f  %.0fs'%(i,sg[i],time.time()-T),flush=True)
    im=K.decode(z.transpose(0,2,1).reshape(1,128,h,w).astype('f4'))
    if mask is not None: q=np.clip(cv2.GaussianBlur(cv2.dilate((mask>.5).astype('f4'),np.ones((2*feather+1,)*2,'u1')),(0,0),feather*.6),0,1)[:,:,None]; im=rgb*(1-q)+im*q
    return im
def text(prompt,key):
    p=f'/opt/ad/cond/{key}.npy'
    if not os.path.exists(p): os.makedirs('/opt/ad/cond',exist_ok=True); import metin; np.save(p,metin.flux([prompt])[0].astype('f2')); trim()
    return np.load(p)
