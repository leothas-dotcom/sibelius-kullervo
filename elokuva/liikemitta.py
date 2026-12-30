"""Kuvattujen ruutujen (parilliset) välinen liike ja epäjatkuvuus: missä laskettu väliruutu (valiruudut.py) hajoaisi ja ruutu pitää kuvata oikeasti (VALIT=1 yovahti.py). -> build/elokuva/yo/liike.json {jakso/otos: [[i, p99.5 liike, huono osuus %, suurin huono läiskä %]]}"""
import cv2, json, numpy as np, sys
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, str(Path(__file__).resolve().parent))
from levytys import LEV
B=Path("build/elokuva")
def lue(f):
    x=cv2.imread(str(f),cv2.IMREAD_REDUCED_COLOR_4); return cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)
def otos(d):
    cv2.setNumThreads(1); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); F=sorted(f for f in d.glob("[0-9]*.jpg") if int(f.stem)%2==0); r=[]
    if len(F)<2: return str(d),r
    a=lue(F[0]); h,w=a.shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    for f,g in zip(F,F[1:]):
        b=lue(g)
        if int(g.stem)-int(f.stem)==2:
            u=D.calc(a,b,None); v=D.calc(b,a,None); vb=cv2.remap(v,X+u[...,0],Y+u[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            e=np.linalg.norm(u+vb,axis=2); m=np.linalg.norm(u,axis=2); q=np.abs(a.astype(np.float32)-cv2.remap(b,X+u[...,0],Y+u[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
            z=((e>4)&(cv2.GaussianBlur(q,(0,0),2)>5)).astype(np.uint8); z=cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,_,s,_=cv2.connectedComponentsWithStats(z); s=s[1:,4].max() if n>1 else 0
            r.append([int(f.stem),round(float(np.percentile(m,99.5)),1),round(100*float(z.mean()),3),round(100*float(s)/z.size,3)])
        a=b
    return d.parent.name.split("_")[1]+"/"+d.name,r
if __name__=="__main__":
    L=[d for k in B.glob(f"{LEV}_*_4k") for d in sorted(k.iterdir()) if d.is_dir()]
    with Pool(6) as p: R=dict(p.imap_unordered(otos,L))
    (B/"yo").mkdir(exist_ok=True); json.dump(R,open(B/"yo/liike.json","w"))
    for k,r in sorted(R.items(),key=lambda x:-np.mean([q[2] for q in x[1]] or [0])):
        if r: r=np.array(r); print(f"{k:14s} n{len(r):4d} liike {np.median(r[:,1]):5.1f}/{r[:,1].max():5.1f} huono% {np.median(r[:,2]):6.2f}/{r[:,2].max():6.2f} laiska% {np.median(r[:,3]):6.2f}/{r[:,3].max():6.2f}")
