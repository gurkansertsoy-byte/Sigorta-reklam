# written descriptions -> text states for the two picture models, with nothing but the model files themselves
#   flux(prompt)      -> [1,512,7680]   Qwen3-4B, states after layers 9, 18 and 27
#   ltx([prompts])    -> [1024,4096] each   Gemma 3 12B (all 49 states) -> projection -> connector (8 layers, empty places filled with learned registers)
import sys,os,gc,time,struct,heapq; sys.path.insert(0,'/opt/ad/src')
from ltx import *
S_={0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'?',10:'Q',11:'q',12:'d'}
def kv(p,want):
    f=open(p,'rb'); f.read(8); nt,nk=struct.unpack('<QQ',f.read(16)); s=lambda: f.read(struct.unpack('<Q',f.read(8))[0]).decode('utf8','replace'); r={}
    def val(t):
        if t==8: return s()
        if t==9: et,n=struct.unpack('<IQ',f.read(12)); return list(struct.unpack('<%d%s'%(n,S_[et]),f.read(n*struct.calcsize('<'+S_[et])))) if et in S_ else [val(et) for _ in range(n)]
        return struct.unpack('<'+S_[t],f.read(struct.calcsize('<'+S_[t])))[0]
    for _ in range(nk):
        k=s(); v=val(struct.unpack('<I',f.read(4))[0])
        if k in want: r[k]=v
    return r
# ---------- tokens
class Qwen:
    """byte-level pairs, joined in the order of the model's own list"""
    def __init__(s,p):
        import regex
        d=kv(p,('tokenizer.ggml.tokens','tokenizer.ggml.merges','tokenizer.ggml.token_type')); T=d['tokenizer.ggml.tokens']; s.V={t:i for i,t in enumerate(T)}; s.R={tuple(m.split(' ')):i for i,m in enumerate(d['tokenizer.ggml.merges'])}
        s.sp=regex.compile('('+'|'.join(map(regex.escape,sorted((t for t,ty in zip(T,d['tokenizer.ggml.token_type']) if ty in(3,4)),key=len,reverse=True)))+')'); s.re=regex.compile(r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}| ?[^\s\p{L}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+")
        k=list(range(33,127))+list(range(161,173))+list(range(174,256)); s.B={c:chr(c) for c in k}; s.B.update({c:chr(256+i) for i,c in enumerate(c for c in range(256) if c not in s.B)})
    def word(s,w):
        P=[s.B[c] for c in w.encode('utf8')]
        while len(P)>1:
            r,i=min((s.R.get((a,b),1<<30),i) for i,(a,b) in enumerate(zip(P,P[1:])))
            if r==1<<30: break
            P[i:i+2]=[P[i]+P[i+1]]
        return [s.V[q] for q in P]
    def __call__(s,x):
        import unicodedata; o=[]
        for q in s.sp.split(x):
            if q in s.V and s.sp.fullmatch(q): o.append(s.V[q])
            elif q: o+=[i for w in s.re.findall(unicodedata.normalize('NFC',q)) for i in s.word(w)]
        return o
class Spm:
    """sentencepiece without the library: the neighbouring pair with the best score is joined first"""
    def __init__(s,p): d=kv(p,('tokenizer.ggml.tokens','tokenizer.ggml.scores')); s.T=d['tokenizer.ggml.tokens']; s.V={t:i for i,t in enumerate(s.T)}; s.S=d['tokenizer.ggml.scores']
    def __call__(s,x):
        P=list(x.replace(' ','\u2581')); n=len(P); nx=list(range(1,n))+[-1]; pv=[-1]+list(range(n-1)); H=[]
        def push(i):
            j=nx[i]
            if i>=0 and j>=0:
                k=s.V.get(P[i]+P[j])
                if k is not None: heapq.heappush(H,(-s.S[k],i,P[i],P[j]))
        for i in range(n-1): push(i)
        while H:
            _,i,a,b=heapq.heappop(H); j=nx[i]
            if P[i]!=a or j<0 or P[j]!=b: continue
            P[i]=a+b; P[j]=None; nx[i]=nx[j]
            if nx[j]>=0: pv[nx[j]]=i
            nx[j]=-1; push(i)
            if pv[i]>=0: push(pv[i])
        o=[]
        for q in P:
            if q is None: continue
            if q in s.V: o.append(s.V[q])
            else: o+=[s.V['<0x%02X>'%c] for c in q.encode('utf8')]
        return [2]+o
# ---------- one layer of a language model as a graph
class GQ(GG):
    def w(s,n):
        if s.T[n][1]==8: sc,q=s.raw(n); return O.constant((q.astype('f4')*sc.astype('f4')).reshape(s.T[n][0]))
        return super().w(n)
def rmw(g,x,n,eps=1e-6): return O.multiply(O.divide(x,O.sqrt(O.add(O.reduce_mean(O.multiply(x,x),I([-1]),True),C(eps)))),C(g.raw(n)))
def ro(x,cos,sin): a,b=O.split(x,I(-1),2).outputs(); return O.add(O.multiply(x,cos),O.multiply(O.concat([O.negative(b),a],-1),sin))
def layer(g,i,D_,H,KV,hd,gemma,mask):
    x=O.parameter([1,-1,D_],F,name='x'); cos=O.parameter([1,1,-1,hd],F,name='cos'); sin=O.parameter([1,1,-1,hd],F,name='sin'); m=O.parameter([1,1,-1,-1],F,name='mask'); p=f'blk.{i}.'; h=rmw(g,x,p+'attn_norm.weight')
    sp=lambda y,n: O.transpose(O.reshape(y,I([0,0,n,hd]),True),I([0,2,1,3])); q=rmw(g,sp(g.lin(h,p+'attn_q'),H),p+'attn_q_norm.weight'); k=rmw(g,sp(g.lin(h,p+'attn_k'),KV),p+'attn_k_norm.weight'); v=sp(g.lin(h,p+'attn_v'),KV); q,k=ro(q,cos,sin),ro(k,cos,sin); r=H//KV
    rep=lambda y: O.reshape(O.tile(O.unsqueeze(y,I(2)),I([1,1,r,1,1])),I([0,H,-1,hd]),True); y=O.scaled_dot_product_attention(q,rep(k),rep(v),m); y=g.lin(O.reshape(O.transpose(y,I([0,2,1,3])),I([0,0,H*hd]),True),p+'attn_output')
    if gemma: y=rmw(g,y,p+'post_attention_norm.weight')
    x2=O.add(x,y); h=rmw(g,x2,p+'ffn_norm.weight'); a=g.lin(h,p+'ffn_gate'); a=O.gelu(a,'tanh') if gemma else O.swish(a); y=g.lin(O.multiply(a,g.lin(h,p+'ffn_up')),p+'ffn_down')
    if gemma: y=rmw(g,y,p+'post_ffw_norm.weight')
    return ov.Model([O.add(x2,y)],[x,cos,sin,m],f'l{i}')
def rope_(n,hd,th,sc=1.): f=np.outer(np.arange(n)/sc,1/th**(np.arange(0,hd,2)/hd)); f=np.concatenate([f,f],1)[None,None]; return np.cos(f).astype('f4'),np.sin(f).astype('f4')
def causal(n,real=None):
    """nobody looks ahead, nobody looks at the filled-up places"""
    m=np.where(np.tri(n,dtype=bool),0.,-np.inf).astype('f4')
    if real is not None and real<n: m[:,real:]=-np.inf
    return m[None,None]
def flux(prompts,path=M+'Qwen3-4B-Q8_0.gguf',N=512,cut=False):
    g=GQ(path); t=Qwen(path); c=ov.Core(); d,ty,off=g.T['token_embd.weight']; X=[]; L=[]
    for p in prompts:
        q=t('<|im_start|>user\n'+p+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')[:N]; n=len(q); q=q+[151643]*(0 if cut else N-n); L.append(n); sc,w=g.raw('token_embd.weight'); X.append((w[q].astype('f4')*sc[q].astype('f4')).reshape(1,len(q),-1))
    o=[[] for _ in prompts]; cfg={'INFERENCE_PRECISION_HINT':'f32','INFERENCE_NUM_THREADS':4,'PERFORMANCE_HINT':'LATENCY'}
    for i in range(27):
        r=c.compile_model(layer(g,i,2560,32,8,128,False,None),'CPU',cfg).create_infer_request()
        for j in range(len(X)):
            cos,sin=rope_(X[j].shape[1],128,1e6); r.infer(dict(x=X[j],cos=cos,sin=sin,mask=causal(X[j].shape[1],L[j]))); X[j]=r.get_output_tensor(0).data.copy()
            if i+1 in(9,18,27): o[j].append(X[j])
        del r
    return [np.concatenate(a,2) for a in o]
def connector(c):
    """the last 8 layers of the text side live in the video model's file: kept as a small graph of their own"""
    p=OVD+'con.xml'
    if not os.path.exists(p):
        g=GG(L_+'ltx-2.3-22b-distilled-1.1-Q4_K_M.gguf'); x=O.parameter([1,1024,D],F,name='x'); cos=O.parameter([1,HD,1024,64],F,name='cos'); sin=O.parameter([1,HD,1024,64],F,name='sin'); h=x
        for i in range(8): b=f'video_embeddings_connector.transformer_1d_blocks.{i}.'; z=rn(h); h=O.add(h,attention(g,z,z,b+'attn1.',(cos,sin))); h=O.add(h,g.lin(O.gelu(g.lin(rn(h),b+'ff.net.0.proj'),'tanh'),b+'ff.net.2'))
        np.save(OVD+'reg.npy',np.asarray(g.raw('video_embeddings_connector.learnable_registers'))); ov.save_model(ov.Model([rn(h)],[x,cos,sin],'con'),OVD+'t.xml',compress_to_fp16=False); KEEP.clear(); os.rename(OVD+'t.bin',OVD+'con.bin'); os.rename(OVD+'t.xml',p)
    return c.compile_model(c.read_model(p),'CPU',CFG()).create_infer_request(),np.load(OVD+'reg.npy')
def rows(g,n,ids):
    """only the wanted lines of a big table (the whole one would take 4 GB)"""
    d,ty,off=g.T[n]; q={14:210,12:144}[ty]*(d[1]//256); h=GQ.__new__(GQ); h.b=0; h.mm=np.concatenate([np.asarray(g.mm[g.b+off+i*q:g.b+off+(i+1)*q]) for i in ids]); h.T={'e':((len(ids),d[1]),ty,0)}
    if ty==14: return h.q6k('e')
    t,S,Z=h.q4k('e'); v=t.data.reshape(-1); v=np.stack([v&15,v>>4],1).reshape(len(ids),-1,32).astype('f4'); return ((v-Z)*S).reshape(len(ids),-1)
def ltx(prompts,log=True):
    path=L_+'gemma-3-12b-it-Q4_K_M.gguf'; g=GQ(path); t=Spm(path); c=ov.Core(); T_=[t(p.strip()) for p in prompts]; X=[(rows(g,'token_embd.weight',q)*62.)[None].astype('f4') for q in T_]
    Hs=[[x[0]] for x in X]; t0=time.time(); rm=lambda a: a/np.sqrt((a*a).mean(-1,keepdims=True)+1e-6)
    for i in range(48):
        gl=(i+1)%6==0; r=c.compile_model(layer(g,i,3840,16,8,256,True,None),'CPU',CFG()).create_infer_request()
        for j in range(len(X)): n=X[j].shape[1]; cos,sin=rope_(n,256,1e6 if gl else 1e4,8. if gl else 1.); r.infer(dict(x=X[j],cos=cos,sin=sin,mask=causal(n))); X[j]=r.get_output_tensor(0).data.copy(); Hs[j].append(X[j][0] if i<47 else rm(X[j][0])*g.raw('output_norm.weight'))
        del r; KEEP.clear(); gc.collect()
        if log and i%12==11: print('  gemma layer',i+1,'%.0fs'%(time.time()-t0),flush=True)
    trim(); A=[]
    while Hs: H=Hs.pop(0); A.append(np.stack([rm(h) for h in H],-1).reshape(len(H[0]),-1)*np.float32(np.sqrt(4096/3840)))      # one after the other: with many texts both together did not fit into memory
    w=ST(L_+'connectors.safetensors'); k='text_embedding_projection.video_aggregate_embed.'; e=w.d[k+'weight']; a0=w.b+e['data_offsets'][0]; R,Q=e['shape']; Y=[np.empty((len(a),R),'f4') for a in A]
    for r0 in range(0,R,256):
        W=bf16(w.mm[a0+r0*Q*2:a0+(r0+256)*Q*2].view('<u2')).reshape(-1,Q)
        for y,a in zip(Y,A): y[:,r0:r0+256]=a@W.T
    b=w[k+'bias']; r,reg=connector(c); reg=np.tile(reg,(8,1)); ind=np.exp(np.log(10000.)*np.arange(2048)/2047)*np.pi/2; f=(ind[None]*(np.arange(1024)/4096*2-1)[:,None]).reshape(1024,HD,64).transpose(1,0,2)[None]; o=[]
    for y in Y: x=reg.copy(); x[:len(y)]=y+b; r.infer(dict(x=x[None].astype('f4'),cos=np.cos(f).astype('f4'),sin=np.sin(f).astype('f4'))); o.append(r.get_output_tensor(0).data[0].copy())
    if log: print('  text states %.0fs'%(time.time()-t0),[len(q) for q in T_],flush=True)
    return o
if __name__=='__main__':
    import hareket; L=[k for k in (sys.argv[1:] or hareket.M) if not os.path.exists(f'/opt/ad/cond/ltx_{k}.npy')]
    if L:
        for k,a in zip(L,ltx([hareket.text(k) for k in L])): np.save(f'/opt/ad/cond/ltx_{k}.npy',a.astype('f2')); print(k,a.shape,'std %.3f'%a.std())
    print('METINDONE')
