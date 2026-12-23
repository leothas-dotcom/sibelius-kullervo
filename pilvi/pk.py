import sys
from ohj import *
R=[];nimi=sys.argv[1]   # aikapisteet
for a in sys.argv[2:]:
    t=float(a);s=[q for q in SHOTS if q[0]<=t<q[1]][0];T=ajat(s[0],s[1]);f=s[2](T);j=min(len(T)-1,int(np.searchsorted(T,t)))
    for z in range(max(0,j-14),j): f(z,T[z])
    o=cv2.resize(f(j,T[j]),(640,360),interpolation=cv2.INTER_AREA)[:,:,::-1].copy();cv2.putText(o,a,(6,16),0,.5,(255,255,255),1,cv2.LINE_AA);R.append(o)
while len(R)%3: R.append(R[0]*0)
cv2.imwrite(nimi,np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]),[1,88])
