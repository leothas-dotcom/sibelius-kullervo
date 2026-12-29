"""Neutraali ARKit-pää (USC ICT-FaceKit, MIT) 52 arvosta kuvaksi: näkyykö tunne pelkistä arvoista. Tekee ict.npz:n ensimmäisellä ajolla."""
import numpy as np, cv2, os, glob
from pathlib import Path
W=(Path(__file__).resolve().parents[3]/"build/osa2/kasvot2/haku").as_posix()+"/"
def lue(p):
    V=[];F=[];m=None;M=[]
    for r in open(p):
        if r[:2]=="v ": V.append([float(x) for x in r.split()[1:4]])
        elif r[:6]=="usemtl": m=r.split()[1]
        elif r[:2]=="f ": F.append([int(x.split("/")[0])-1 for x in r.split()[1:5]]); M.append(m)
    return np.array(V,np.float32),F,M
def tee():
    V,F,M=lue(W+"ict/generic_neutral_mesh.obj"); ot={"M_Face":0,"M_BackHead":0,"M_Teeth":1,"M_GumsTongue":2,"M_ScleraLeft":4,"M_ScleraRight":4,"M_EyeLashes":5}
    f=[(a if len(a)==4 else a+[a[2]],ot[m]) for a,m in zip(F,M) if m in ot]; n=[];D=[]
    for p in sorted(glob.glob(W+"ict/*.obj")):
        k=os.path.basename(p)[:-4]
        if k in("generic_neutral_mesh","cheekRaiser_L","cheekRaiser_R"): continue
        n.append(k); D.append(lue(p)[0]-V)
    np.savez_compressed(W+"ict.npz",V=V,F=np.array([a for a,_ in f]),M=np.array([m for _,m in f]),n=np.array(n),D=np.array(D,np.float32))
class Paa:
    VARI=np.array([[170,190,215],[225,235,235],[110,110,190],[95,70,50],[235,238,240],[40,45,60],[15,12,10]],float)
    def __init__(s):
        if not os.path.exists(W+"ict.npz"): tee()
        d=np.load(W+"ict.npz"); s.V,s.F,s.M,s.D=d["V"],d["F"],d["M"],d["D"]; s.n=[str(x) for x in d["n"]]; e=s.V[np.unique(s.F[s.M==0])]; s.kesk=np.array([0,-1.5,0]); 
        for sv in (-1,1):
            i=np.where((s.M==4)&(np.sign(s.V[s.F].mean(1)[:,0])==sv))[0]; C=s.V[s.F[i]].mean(1); c=(C.max(0)+C.min(0))/2; u=(C-c); u/=np.linalg.norm(u,axis=1,keepdims=True); s.M[i[u[:,2]>.90]]=3; s.M[i[u[:,2]>.985]]=6
        s.valo=np.array([-.35,.45,.82]); s.valo/=np.linalg.norm(s.valo)
    def verkko(s,w):
        """w: sanakirja ARKit-nimi -> arvo"""
        V=s.V.copy()
        for i,k in enumerate(s.n):
            a=w.get(k.replace("_L","Left").replace("_R","Right"),w.get("browInnerUp",0) if k.startswith("browInnerUp") else 0)
            if abs(a)>1e-4: V+=a*s.D[i]
        return V
    def kuva(s,w,R=np.eye(3),K=240,yaw=0):
        c,q=np.cos(np.radians(yaw)),np.sin(np.radians(yaw)); R=R@np.array([[c,0,q],[0,1,0],[-q,0,c]]); V=(s.verkko(w)-s.kesk)@R.T; z=V[:,2]; k=K/24.; P=np.stack([K/2+V[:,0]*k,K*.5-V[:,1]*k],1)
        Q=V[s.F]; N=np.cross(Q[:,2]-Q[:,0],Q[:,3]-Q[:,1]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; o=np.where((N[:,2]>0.02)&(s.M!=5))[0]; 
        vn=np.zeros_like(V); [np.add.at(vn,s.F[:,j],N) for j in range(4)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9; l=np.clip((vn[s.F].mean(1))@s.valo,0,1)*.75+.28
        o=o[np.argsort(Q[o,:,2].mean(1)+0)]; im=np.full((K*2,K*2,3),60,np.uint8); p=np.round(P*2*16).astype(np.int32)
        for i in o: cv2.fillConvexPoly(im,p[s.F[i]],tuple(np.clip(s.VARI[s.M[i]]*l[i],0,255)),cv2.LINE_8,4)
        return cv2.resize(im,(K,K),interpolation=cv2.INTER_AREA)
if __name__=="__main__":
    p=Paa(); import time; t=time.time(); r=[p.kuva(w,K=300) for w in ({}, {"mouthSmileLeft":.7,"mouthSmileRight":.7,"cheekSquintLeft":.4,"cheekSquintRight":.4,"eyeSquintLeft":.4,"eyeSquintRight":.4},{"mouthSmileLeft":.9,"mouthSmileRight":.9,"jawOpen":.3},{"browInnerUp":.8,"mouthFrownLeft":.5,"mouthFrownRight":.5},{"eyeBlinkLeft":1,"eyeBlinkRight":1})]; print((time.time()-t)/5); cv2.imwrite(W+"arkit/ict.jpg",np.hstack(r))
