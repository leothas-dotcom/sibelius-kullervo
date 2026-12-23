"""ajoitus.py video.mp4 ruutukansio. Mitataan valmiista videosta, ei koodin luvuista: (1) ääni verrattuna alkuperäiseen, (2) leikkaukset verrattuna nuotin merkkeihin, (3) kuvan muutokset verrattuna äänen iskuihin ja voimaan."""
import json
import subprocess
import sys

import librosa
import numpy as np
from scipy.signal import fftconvolve

sys.stdout.reconfigure(encoding="utf-8")
V, D = sys.argv[1], sys.argv[2]
def aani(f,t=None):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,*(["-t",str(t)] if t else []),"-ac","1","-ar","22050","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(r,np.float32)
a=aani(V); b=aani("build/kullervo1/soundtrack.wav",66)
s=slice(22050*25,22050*45); c=fftconvolve(b,a[s][::-1],"valid"); print("ääni siirtynyt %.1f ms"%((np.argmax(c)-s.start)/22.05))
r=subprocess.run(["ffmpeg","-v","error","-i",V,"-vf","scale=192:108","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True).stdout
X=np.frombuffer(r,np.uint8).reshape(-1,108,192,3).astype(float); n=len(X)
d=np.abs(np.diff(X,axis=0)).mean((1,2,3))
L=json.load(open(D + "/otokset.json")); T=json.load(open("annotations/ajat_kullervo1.json",encoding="utf8"))["ajat"]
for nm,t0,_ in L[1:]:
    i=int(round(t0*24)); j=max(range(i-12,i+12),key=lambda q:d[q-1]); m=min(T.items(),key=lambda k:abs(k[1]["t"]-j/24))
    print(f"{nm}: leikkaus kuvassa {j/24:6.2f} s, lähin merkki {m[0]} {m[1]['t']:.2f} (ero {1000*(j/24-m[1]['t']):+.0f} ms)")
# railojen valo: kirkkaat sinivalkoiset pisteet järvellä
R=(X[...,2]>X[...,0]+8)&(X.max(-1)>105)
g=np.array([(x*m).sum()/m.size for x,m in zip(X.mean(-1),R)])
rms=np.interp(np.arange(n)/24,librosa.times_like(librosa.feature.rms(y=b)[0],sr=22050),librosa.feature.rms(y=b)[0])
for nm,t0,t1 in L:
    i,j=int(t0*24)+3,int(t1*24)-1; u,w=d[i:j],rms[i:j]; f=lambda z:z-np.convolve(np.pad(z,12,"edge"),np.ones(25)/25,"valid")[:len(z)]
    print(nm,"voiman ja kuvan liikkeen yhteys %.2f"%np.corrcoef(w,u)[0,1],"| nopeat vaihtelut %.2f"%np.corrcoef(f(w),f(u))[0,1],"| railojen valo ja voima %.2f"%(np.corrcoef(g[i:j],w)[0,1] if g[i:j].std()>0 else 0))
