"""Oikea liike tallenteista ennen kuin mitään elettä rakennetaan (Niko 27.12.2026: "etsi se motion capture").
tallennehaku.py nosto                               molempien käsien nostot kaikista tallenteista (build/elokuva/liike): alku, huippu, kuinka kauan kädet pysyvät ylhäällä
tallennehaku.py tikku ulos.jpg 113_23@0.3:6.0 ...   tallenteen kohta tikku-ukkona edestä ja sivulta; tästä valitaan, ja vasta sitten kohtaukseen (harju.tallenteesta)
Luettelo: build/elokuva/liike/cmu_index.txt; puuttuva tallenne haetaan samasta kirjastosta kuin urls.txt:ssä."""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d as g

import keho as K


def yksi(n):
    try: d=K.lue_bvh(n)
    except Exception as e: return [(n,"VIRHE",str(e)[:60])]
    ix={q:i for i,q in enumerate(d["nimet"])}; s=max(1,round(d["fps"]/24)); P=d["P"][::s]; P=P[1:]
    N=[q for q in ix if re.search("Hand$|Wrist",q)]
    f=lambda *k: next((ix[q] for q in k if q in ix),None)
    L,R,H,S,Lf=f("LeftHand"),f("RightHand"),f("Head"),f("Hips","hip"),f("LeftFoot")
    La,Ra=f("LeftArm"),f("RightArm")
    if None in(L,R,H,S,La,Ra): return [(n,"NIMET",list(ix)[:12])]
    P=g(P,1.5,axis=0); kor=np.percentile(P[:,H,1],95)-np.percentile(P[:,Lf,1],5)
    ol=(P[:,La,1]+P[:,Ra,1])/2; l=(P[:,L,1]-ol)/kor; r=(P[:,R,1]-ol)/kor; m=np.minimum(l,r); M=np.maximum(l,r)
    pys=(P[:,H,1]-P[:,S,1])/kor; ro=np.linalg.norm(np.gradient(P[:,S][:,[0,2]],axis=0),axis=1)*24/kor
    u=[]; i=0; n_=len(P)
    while i<n_:
        if M[i]<-.18:
            a=i
            while i<n_ and M[i]<-.18: a=i; i+=1
            j=a
            while j<n_ and j<a+24*5 and m[j]<.10 and not (j>a+6 and M[j]<-.18): j+=1
            if j<n_ and m[j]>=.10:
                k=j
                while k+1<n_ and m[k+1]>.05: k+=1
                hu=j+int(np.argmax(m[j:k+1])); b=hu
                e=np.abs(l[a:hu+1]-r[a:hu+1]).mean()
                u.append((n,round((a+1)/24,2),round((hu+1)/24,2),round((hu-a)/24,2),round((k-j)/24,2),round(float(m[hu]),2),round(float(e),3),round(float(ro[a:hu+1].mean()),2),round(float(pys[a:hu+1].min()),2),n_/24))
                i=k+1; continue
        i+=1
    return u


def rivi(n,a,b,m=12,w=150,h=210):
    d=K.lue_bvh(n); P=d["P"]; f=d["fps"]; ix={q:i for i,q in enumerate(d["nimet"])}
    kor=np.percentile(P[1:,ix["Head"],1],95)-np.percentile(P[1:,ix["LeftFoot"],1],5); R=[]
    A=int(a*f)+1; ha=P[A,ix["LeftArm"]]-P[A,ix["RightArm"]]; S=np.array([ha[0],0,ha[2]]); S/=np.linalg.norm(S); F=np.cross(S,[0,1,0])
    for nak in (S,-F):
        K_=[]
        for t in np.linspace(a,b,m):
            p=P[min(int(t*f)+1,len(P)-1)]; c=p[ix["Hips"]]; k=np.full((h,w,3),245,np.uint8)
            q=np.stack([w/2-((p-c)@nak)/kor*95 if nak is S else w/2+((p-c)@nak)/kor*95, 135-(p[:,1]-c[1])/kor*95],1)
            for j,v in enumerate(d["vanh"]):
                if v>=0:
                    nm=d["nimet"][j]; col=(40,40,200) if "Left" in nm else (200,90,20) if "Right" in nm else (40,40,40)
                    cv2.line(k,tuple(int(x) for x in q[v]),tuple(int(x) for x in q[j]),col,3,cv2.LINE_AA)
            cv2.circle(k,tuple(int(x) for x in q[ix["Head"]]),8,(40,40,40),2,cv2.LINE_AA)
            cv2.putText(k,f"{t:.1f}",(4,h-5),0,.4,(90,90,90),1,cv2.LINE_AA); K_.append(k)
        R.append(np.hstack(K_))
    x=np.vstack(R); cv2.putText(x,f"{n}  {a:.1f}-{b:.1f}",(6,16),0,.5,(0,120,0),1,cv2.LINE_AA); return x


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "tikku":
        cv2.imwrite(sys.argv[2], np.vstack([rivi(n, *map(float, r.split(":"))) for n, r in (q.split("@") for q in sys.argv[3:])]))
    else:
        A = sorted({p.stem for k in ("npz", "bvh") for p in K.LIIKE.glob(f"*_*.{k}")})
        with ProcessPoolExecutor(8) as ex:
            U = [x for v in ex.map(yksi, A, chunksize=3) for x in v if not isinstance(x[1], str)]
        U.sort(key=lambda x: x[6] * 3 + x[7] + max(0, .44 - x[8]) * 2 + max(0, 1.0 - x[3]) * .3)      # tasainen, paikallaan, pystyssä, ei liian nopea
        print("tallenne alku huippu nousu pysyy korkeus epäsymmetria vauhti pystyssä kesto")
        for x in U[:40]:
            print(*x[:9], round(x[9], 1))
