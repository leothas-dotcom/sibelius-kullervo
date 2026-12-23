import sys;ts=[float(x) for x in sys.argv[1:]];sys.argv=['ohj.py','n']
from ohj import *
import subprocess
for s in SHOTS:
    if any(abs(s[0]-t)<.06 for t in ts):
        o='osat/'+tunnus(s)+'.mp4';open(o+'.lukko','w').close();T=ajat(*s[:2]);f=s[2](T)
        q=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
        for i,t in enumerate(T): q.stdin.write(f(i,t).tobytes())
        q.stdin.close();q.wait();print(s[0],len(T),flush=True)
