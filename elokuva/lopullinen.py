"""Lopullinen 4K kahdeksassa osassa (versio 8): kun Niko pyytää muutosta, vain se osa kootaan uudestaan ja osat liitetään. Kuvan kehitys vie koko näytönohjaimen, joten tätä ei ajeta renderöinnin rinnalla.
    python elokuva/lopullinen.py osa S1 S3        osat (S1 alku-metsä, S2 poro-ketju, S3 pysäkki, S4 bussi ohi, S5 yö-aamu-bussi, S6 uni, S7 koti, S8 ilmoitus); kolme yhtä aikaa, koko elokuva noin 20 min
    python elokuva/lopullinen.py yhteen runs/elokuva_v8/Kullervo_4K.mp4 runs/elokuva_v8/Kullervo_v8_puhelin.mp4
Osat jäävät kansioon build/elokuva/osat4k (5 Gt): poistetaan, kun Niko on hyväksynyt elokuvan."""
import sys
import os
import subprocess
sys.path.insert(0, 'elokuva')
os.environ.setdefault('LEVEYS','3840')
import leikkaus as K
from pathlib import Path
P,L=K.leikkauslista(); T0=P[0].alku; N=round((L.LOPPU-T0)*24)
import leikkausapu as X
A=lambda n: X.A(n)-T0
import math
f=lambda s: math.ceil(s*24-1e-3)
R=[0,f(A('t09')),f(A('y02b')),f(A('y11b')),f(A('y12')),f(X.T('laajennus')-T0),f(A('p04b')),f(A('t16')),N]
D=Path('build/elokuva/osat4k'); D.mkdir(exist_ok=True)
if sys.argv[1]=='osa':
    for s in sys.argv[2:]:
        i=int(s[1:])-1; ul=D/f'{s}.mp4'; tm=D/f'{s}_tekeilla.mp4'
        subprocess.run([sys.executable,'elokuva/leikkaus.py',str(tm),repr(R[i]/24),repr(R[i+1]/24)],env={**os.environ,'PIENI':str(D/f'{s}_pieni.mp4'),'VAINKUVA':'1','CRF':'21','KOODEKKI':'nvenc'},check=True)
        os.replace(tm,ul); print('valmis',s,R[i],R[i+1],flush=True)
else:
    O=[D/f'S{i+1}.mp4' for i in range(8)]; n=[int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(o)],capture_output=True,text=True).stdout) for o in O]
    assert n==[b-a for a,b in zip(R,R[1:])],(n,[b-a for a,b in zip(R,R[1:])])
    (D/'lista.txt').write_text(''.join(f"file '{o.name}'\n" for o in O))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(D/'lista.txt'),'-i',str(K.LV.aani()),'-map','0:v','-map','1:a','-t',f'{N/24:.4f}','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-af','aresample=48000,'+K.aanisuodin(max(0.0,-T0)),'-movflags','+faststart',sys.argv[2]],check=True)
    print('koottu',sys.argv[2],N,flush=True)
    (D/'lista2.txt').write_text(''.join(f"file 'S{i+1}_pieni.mp4'\n" for i in range(8)))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(D/'lista2.txt'),'-i',sys.argv[2],'-map','0:v','-map','1:a','-c','copy',str(D/'pieni.mp4')],check=True)
    K.puhelimeen(sys.argv[3],str(D/'pieni.mp4'))
