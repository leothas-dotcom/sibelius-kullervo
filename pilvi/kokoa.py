import sys;sys.argv=['ohj.py','n']
from ohj import *
import subprocess
L=[('alku_valmis.mp4',0,1465,0.)];ed=1465
for s in SHOTS:
    T=ajat(*s[:2]);n0=int(round(T[0]*24));n1=n0+len(T);k=max(0,ed-n0);o='osat/'+tunnus(s)+'.mp4'
    m=int(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip().strip(',') or 0)
    if m!=len(T): print('VIKA',o,m,len(T))
    if n0>ed: print('RAKO',o,ed,n0)
    L.append((o,k,len(T),s[0]));ed=n1
print('ruutuja',ed)
q=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-i','/home/claude/an/aani.m4a','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','Kullervo_2027.mp4'],stdin=subprocess.PIPE)
N=0
for o,a,b,_ in L:
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',o,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    for i in range(b):
        d=p.stdout.read(1280*720*3)
        if i>=a: q.stdin.write(d);N+=1
    p.stdout.close();p.wait()
q.stdin.close();q.wait();print(N)
