"""film 14: measures of the ten-storey house and of the camera, shared by the 3D scenes (sahne/bina.py, sahne/vinc.py) and the cut (kurgu/sahne14.py). Metres ; x along the right-hand front, y along the left-hand front, both away from the corner, z up"""
import math
PW,PH=1188,2272                 # plate, with 160 more rows of sky above
F,CX,CY=1516.,594.,1792.        # focal length, middle of the lens and horizon in pixels of the plate
UFUK=665.                       # horizon in the photo of the empty plot (f14_arsa, 720 x 1280): its row 0 lies at row CY-UFUK*1.65 of the plate
H0=3.7                          # height of the camera: it looks over the fence (two metres high, 13 m away)
KOSE,ACI=(-3.9,46.),40.         # corner of the house seen from the camera (right, away) ; direction of the right-hand front
N=10; Z=[0.]+[3.9+3.05*k for k in range(N)]      # upper edge of the slabs
AX=[5.*i for i in range(7)]; AY=[4.8*i for i in range(6)]      # axes of the columns
KONX=((0,1),(2,3),(4,5)); KONY=((0,1),(2,3),(4,5)); KON=1.35       # bays with a balcony (from axis, to axis), how far it stands out ; the corner balcony runs around
VINC=(19.4,56.,50.)             # tower crane: right, away, height of the jib
def dunya(x,y,z): a=math.radians(ACI); return KOSE[0]+x*math.cos(a)-y*math.sin(a),KOSE[1]+x*math.sin(a)+y*math.cos(a),z
def px(x,y,z): X,Y,Z_=dunya(x,y,z); return CX+F*X/Y,CY-F*(Z_-H0)/Y
if __name__=='__main__':
    for n,p in dict(corner_top=(-1.6,-1.6,Z[N]+1.1),corner_foot=(-.25,-.25,0),right_top=(AX[-1]+.25,-.25,Z[N]),right_foot=(AX[-1]+.25,-.25,0),left_top=(-.25,AY[-1]+.25,Z[N]),left_foot=(-.25,AY[-1]+.25,0)).items(): print(n,[round(v) for v in px(*p)])
    print('mast',round(CX+F*VINC[0]/VINC[1]),'jib',round(CY-F*(VINC[2]-H0)/VINC[1]))
