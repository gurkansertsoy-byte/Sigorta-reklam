"""made-up lettering on a door panel: the panel gets empty name plates and plain metal.
1. in the photo each name plate gets its own plain colour and the engraved column in the middle is closed over
2. in every picture of the finished clip the upper part of the panel is this clean photo, moved with the panel and lit like the picture;
   the name plates lower down, near the hand, are laid over one by one; the hand and the sleeve stay in front
panel.py <clip> <plate> <new clip>"""
import sys,cv2,numpy as np
sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import cliphd as C
from sabit import read
# inside of the name plates in plate pixels (top left, top right, bottom right, bottom left), right and left column from the top
R=[[(973,473),(1050,432.5),(1050.5,470),(973.5,507.5)],[(973,530),(1050,494.5),(1050.5,532.5),(973.5,565)],[(973,587),(1050,553.7),(1050.7,592.5),(973.5,624.5)],[(973,645.5),(1050,616.7),(1051,653.7),(973.5,682)],[(973,702),(1050,677.5),(1051,713.7),(973.7,737)],[(973,760),(1050,738.7),(1050.7,778.7),(974,797.5)],[(974,820),(1050,801.2),(1051.2,841.7),(975.5,857.5)],[(975,879.5),(1051,865.5),(1052,904.5),(976,917)],[(975.5,937.5),(1051.2,926.5),(1052.5,966.2),(976.2,975)],[(975.7,994.5),(1052,987.5),(1053,1030.5),(976.5,1033.5)],[(975.5,1056),(1052.5,1054),(1053,1105.5),(976,1104.5)],[(976,1127.5),(1053.7,1128.7),(1054.5,1173),(976.5,1169)],[(976.5,1189.2),(1054.5,1195.5),(1055,1238.7),(978,1231)]]
L=[[(820,578),(867.5,553.2),(868,588.7),(820.5,610)],[(820,629.5),(868,609),(868.2,638),(820.5,659)],[(820,676),(868,657),(868.2,690.7),(820.5,707)],[(820,725),(868,708),(868.5,739.5),(820.5,755)],[(820.5,773),(868.5,758),(869,790),(821,802)],[(821,818.5),(870,807),(870.5,837),(821.5,849.5)],[(821.5,863),(870.5,853.5),(871.5,885),(822,891.5)],[(822,909),(871.5,900),(872,933),(822.2,940)],[(822.5,957.5),(872,951.5),(872.5,985),(822.7,989.5)],[(822.5,1009),(872,1004),(872.5,1038.5),(823,1040)],[(823.2,1060),(873.5,1057.5),(874,1099),(823.7,1099.5)],[(823.7,1120),(874,1119.5),(874.5,1154),(824.2,1155)],[(825,1175),(874.5,1178),(875,1212),(826,1210)]]
MID=[[(877,490),(958,453),(962,509),(880,535)],[(893,590),(960,572),(960,818),(893,834)]]; FOOT=[(908,1308),(952,1314),(956,1350),(910,1342)]
UP=[(813,502),(1062,388),(1066,974),(970,985),(925,996),(880,995),(813,1000)]
RIGHT=[(967,900),(1100,900),(1100,1400),(967,1400)]      # the hand never comes in front of the right column
UR,UL=(-.10,1.14,-.15,1.25),(-.14,1.24,-.19,1.31)      # a whole name plate with its bright and dark rims, measured in widths and heights of its inside
quad=lambda P: np.float32(P)
def mask(P,shape,H=None,soft=0.):
    q=quad(P); q=q if H is None else cv2.perspectiveTransform(q[None],np.float64(H))[0]; m=np.zeros(shape[:2],'u1'); cv2.fillPoly(m,[np.int32(np.round(q*16))],255,cv2.LINE_AA,4); m=m.astype('f4')/255; return cv2.GaussianBlur(m,(0,0),soft) if soft else m
def outer(P,U):
    u0,u1,v0,v1=U; T=cv2.getPerspectiveTransform(np.float32([(0,0),(1,0),(1,1),(0,1)]),quad(P)); return cv2.perspectiveTransform(np.float32([[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]]),T)[0]
def plain(f,m):
    """colour of the plain metal inside a name plate: a sloping surface through its lighter pixels"""
    ys,xs=np.nonzero(m>.5); p=f[ys,xs]; g=p.mean(1); u=(xs-xs.mean())/np.ptp(xs); v=(ys-ys.mean())/np.ptp(ys); X=np.stack([np.ones_like(u),u,v],1); w=np.ones(len(g),bool)
    for q in (.45,.35,.35): c=np.linalg.lstsq(X[w],p[w],rcond=None)[0]; d=g-(X@c).mean(1); w=(d>np.quantile(d,q))&(d<np.quantile(d,.92))
    return ys,xs,(X@c).astype('f4')
def closed(f,m,k=27,s=5.):
    """dark strokes on metal are closed over"""
    K=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); b=cv2.morphologyEx(cv2.morphologyEx(f,cv2.MORPH_CLOSE,K(k)),cv2.MORPH_OPEN,K(k-6)); return cv2.GaussianBlur(b,(0,0),s)
def hands(f,H):
    """skin, cuff and sleeve in front of the lower part of the panel"""
    r,g,b=[cv2.GaussianBlur(f[:,:,i],(0,0),1.5) for i in range(3)]; low=mask([(700,1000),(1188,1000),(1188,2112),(700,2112)],f.shape,H)>.5; m=((((r>.66)&(r-b>.13)&(r-g>.05))|((b>r*1.12)&(r<.25)))&low).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),'u1')); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27))); n,l,s,_=cv2.connectedComponentsWithStats(m); o=np.zeros_like(m)
    for i in range(1,n):
        if s[i,4]>2500: o[l==i]=1
    return cv2.GaussianBlur(cv2.dilate(o,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype('f4'),(0,0),1.5)
def photo(P,rng):
    o=P.copy(); h=hands(P,np.eye(3)); h=h*(1-mask(RIGHT,P.shape)); grain=rng.normal(0,.007,P.shape[:2]+(1,)).astype('f4')
    for T in R+L:
        m=mask(T,P.shape); ys,xs,p=plain(P,m*(h<.5)); b=o.copy(); b[ys,xs]=p; s=(m*(1-h))[:,:,None]; s=cv2.GaussianBlur(s,(0,0),.7)[:,:,None]*(m>0)[:,:,None]; o=o*(1-s)+(b+grain)*s
    for T in MID+[FOOT]: s=(mask(T,P.shape,soft=3.)*(1-h))[:,:,None]; o=o*(1-s)+(closed(P,s)+grain)*s
    return np.clip(o,0,1).astype('f4')
def light(f,w,big,s):
    """how much lighter or darker the picture is than the laid-over part, without the lettering: middle value over a wide field"""
    r=np.clip(f/np.maximum(w,.02),0,2.5); r=np.stack([cv2.medianBlur((r[:,:,i]*100+.5).astype('u1'),big) for i in range(3)],2).astype('f4')/100; return cv2.GaussianBlur(r,(0,0),s)
def lay(f,Q,H,rng):
    h,w=f.shape[:2]; o=f.copy(); hd=hands(f,H); W=cv2.warpPerspective(Q,H,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=mask(UP,f.shape,H,2.)[:,:,None]; o=o*(1-m)+W*light(f,W,61,18.)*m
    hr=hd*(1-mask(RIGHT,f.shape,H))
    for T,U,hd in ((R,UR,hr),(L,UL,hd)):
        for k in range(9,13):
            src=T[8-(k-9)%3]; M=cv2.getPerspectiveTransform(quad(src),cv2.perspectiveTransform(quad(T[k])[None],np.float64(H))[0]); W=cv2.warpPerspective(Q,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); q=mask(outer(T[k],U),f.shape,H,1.6)*(1-hd); m=(q*(1-mask(UP,f.shape,H,2.)))[:,:,None]; o=o*(1-m)+W*light(f,W,41,12.)*m
    m=(mask(FOOT,f.shape,H,3.)*(1-hd))[:,:,None]; o=o*(1-m)+closed(f,m)*m; return np.clip(o,0,1)
def track(P,V):
    K=.5; H_,W_=P.shape[:2]; g=lambda a: cv2.GaussianBlur(cv2.resize(cv2.cvtColor(a.astype('f4'),cv2.COLOR_RGB2GRAY),None,fx=K,fy=K,interpolation=cv2.INTER_AREA),(0,0),1.2); mk=(cv2.resize(mask([(800,500),(1062,382),(1075,1000),(960,985),(890,985),(805,1000)],P.shape),None,fx=K,fy=K)>.5).astype('u1')*255; ref=g(P); M=np.eye(3,dtype='f4'); S=np.diag([K,K,1.]); o=[]
    for i,v in enumerate(V):
        cc,M=cv2.findTransformECC(ref,g(v.astype('f4')/255),M,cv2.MOTION_HOMOGRAPHY,(3,60,1e-5),mk,5); o.append(np.linalg.inv(S)@M@S)
        if i%5==0: a=cv2.perspectiveTransform(np.float32([[[930,700]]]),o[-1])[0,0]; print(i,'match %.3f'%cc,'panel at %.0f %.0f'%tuple(a),flush=True)
    return o
if __name__=='__main__':
    import json; name,plate,new=sys.argv[1:4]; last=json.load(open('/opt/ad/src/last.json')).get(plate,10**6); V=read(name)[:last+1]; P=np.clip(np.load(f'/opt/ad/sets/{plate}.npy').astype('f4'),0,1); rng=np.random.default_rng(4); Q=photo(P,rng); np.save('/opt/ad/out/_panel_photo.npy',Q.astype('f2')); T=track(P,V); C.pack(C.CL+new+'_hd.npy',[(lay(v.astype('f4')/255,Q,H,rng)*255+.5).astype('u1') for v,H in zip(V,T)]); print('written',new,len(V))
