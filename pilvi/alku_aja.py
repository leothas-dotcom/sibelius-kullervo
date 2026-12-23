import subprocess,sys
from alkuvalo import *
F='/mnt/user-data/uploads/Sibelius-Kullervo/build/elokuva/alku_v3.mp4'
n1=int(np.ceil(61.02*24));koe=len(sys.argv)>1
p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',F,'-vf','scale=1280:720:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
q=None if koe else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','alku_valmis.mp4'],stdin=subprocess.PIPE)
ot=[int(x*24) for x in (6.6,7.3,29.6,30.7,31.4,37.0,54.2,58.6,60.9)];R=[]
for i in range(n1):
    b=p.stdout.read(1280*720*3)
    if len(b)<1280*720*3: break
    if koe and i not in ot: continue
    im=np.frombuffer(b,np.uint8).reshape(720,1280,3);t=i/24;o=eloon(im,t,t<16.1)
    if koe: R.append(np.vstack([im,o])[::2,::2,::-1])
    else: q.stdin.write(o.tobytes())
if koe: cv2.imwrite('p.jpg',np.vstack([np.hstack(R[k:k+3]) for k in (0,3,6)]))
else: q.stdin.close();q.wait();print('alku',i+1)
