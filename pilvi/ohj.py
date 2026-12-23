import sys,subprocess
from f1 import *
try: from f2 import *
except ImportError as e: print(e)
try: from f3 import *
except ImportError as e: print(e)
SHOTS.sort(key=lambda s:s[0])
def tunnus(s): return '%06.1f'%s[0]
if __name__=="__main__":
    m=sys.argv[1]
    if m=='kuvat':   # kontaktiarkki: aikavali, kuvia per otos
        a,b,k=float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]);R=[]
        for s in SHOTS:
            if s[1]<=a or s[0]>=b: continue
            T=ajat(s[0],s[1]);import time;t0=time.time();f=s[2](T);t1=time.time();r=[]
            for q in range(k):
                j=int((q+.5)/k*len(T))
                for z in range(max(0,j-(7 if len(sys.argv)<6 else 0)),j): f(z,T[z])
                t2=time.time();o=f(j,T[j]).copy();dt=time.time()-t2;r.append(cv2.resize(o,(480,270),interpolation=cv2.INTER_AREA)[:,:,::-1])
            r=np.hstack(r);cv2.putText(r,'%.1f  %.2fs %.1f'%(s[0],dt,t1-t0),(6,16),0,.45,(255,255,255),1,cv2.LINE_AA);R.append(r);print(s[0],'%.2f'%dt,flush=True);cv2.imwrite(sys.argv[-1] if sys.argv[-1].endswith('.jpg') else 'k.jpg',np.vstack(R),[1,85])
        cv2.imwrite(sys.argv[-1] if sys.argv[-1].endswith('.jpg') else 'k.jpg',np.vstack(R),[1,85])
    if m=='aja':
        w,n=int(sys.argv[2]),int(sys.argv[3]);import os
        os.makedirs('osat',exist_ok=True)
        for s in sorted(SHOTS,key=lambda s:s[0]-s[1]):
            o='osat/'+tunnus(s)+'.mp4'
            try: fd=os.open(o+'.lukko',os.O_CREAT|os.O_EXCL)
            except FileExistsError: continue
            T=ajat(s[0],s[1]);f=s[2](T)
            q=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
            for i,t in enumerate(T): q.stdin.write(f(i,t).tobytes())
            q.stdin.close();q.wait();print(s[0],len(T),flush=True)
