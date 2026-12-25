# pojan kaiverrukset tammeen: lapsen viiva, ei Gallen-Kallelan eikä kenenkään muun kuva
from PIL import Image, ImageDraw, ImageFilter
import random, math
W,H=2400,2400; im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); r=random.Random(11)
def viiva(p,w=11):
    q=[]
    for (a,b),(c,e) in zip(p,p[1:]):
        n=max(2,int(math.hypot(c-a,e-b)/16))
        for i in range(n): t=i/n; q.append((a+(c-a)*t+r.uniform(-1.8,1.8),b+(e-b)*t+r.uniform(-1.8,1.8)))
    q.append(p[-1])
    for i,(u,v) in enumerate(zip(q,q[1:])): d.line([u,v],fill=255,width=max(4,int(w*(.75+.4*math.sin(i*.7+w)))))
def ymp(x,y,s,w=11): viiva([(x+s*math.cos(a*math.pi/9),y+s*math.sin(a*math.pi/9)) for a in range(19)],w)
def mies(x,y,s,ase=None,iso=False):
    ymp(x,y,s*.22); viiva([(x,y+s*.22),(x+r.uniform(-4,4),y+s*.95)]); viiva([(x,y+s*.95),(x-s*.25,y+s*1.5)]); viiva([(x,y+s*.95),(x+s*.25,y+s*1.5)])
    viiva([(x-s*.42,y+s*.70),(x,y+s*.42),(x+s*.45,y+s*.38)])
    if ase=='miekka': viiva([(x+s*.45,y+s*.52),(x+s*.62,y-s*.55)],14); viiva([(x+s*.36,y+s*.24),(x+s*.66,y+s*.30)])
    if ase=='keihäs': viiva([(x+s*.45,y+s*1.4),(x+s*.45,y-s*.7)],10); viiva([(x+s*.36,y-s*.5),(x+s*.45,y-s*.82),(x+s*.54,y-s*.5)],10)
def talo(x,y,s):
    viiva([(x,y),(x,y-s*.7),(x+s,y-s*.7),(x+s,y),(x,y)],13); viiva([(x-s*.12,y-s*.64),(x+s*.5,y-s*1.25),(x+s*1.12,y-s*.64)],13)
    viiva([(x+s*.18,y),(x+s*.18,y-s*.44),(x+s*.42,y-s*.44),(x+s*.42,y)]); viiva([(x+s*.58,y-s*.22),(x+s*.58,y-s*.48),(x+s*.84,y-s*.48),(x+s*.84,y-s*.22),(x+s*.58,y-s*.22)]); viiva([(x+s*.71,y-s*.22),(x+s*.71,y-s*.48)],7)
def vene(x,y,s): viiva([(x,y),(x+s*.2,y+s*.24),(x+s*.8,y+s*.24),(x+s,y)]); 
def aallot(x,y,L,n=2):
    for k in range(n): viiva([(x+i*L/14,y+k*34+11*math.sin(i*1.3)) for i in range(15)],8)
def lintu(x,y,s): viiva([(x-s,y-s*.35),(x-s*.4,y-s*.55),(x,y),(x+s*.4,y-s*.55),(x+s,y-s*.35)],9)
def aurinko(x,y,s):
    ymp(x,y,s)
    for a in range(12): viiva([(x+s*1.25*math.cos(a*math.pi/6),y+s*1.25*math.sin(a*math.pi/6)),(x+s*1.7*math.cos(a*math.pi/6),y+s*1.7*math.sin(a*math.pi/6))],8)
def tuli(x,y,s):
    for k in range(5): viiva([(x+k*s*.2,y),(x+k*s*.2+s*.06,y-s*(.4+.3*(k%2))),(x+k*s*.2+s*.14,y)],9)
# keskellä: talo ja kolme, joista pienin on hän
talo(1010,1330,330); mies(880,1130,120); mies(1440,1140,112); mies(1532,1218,62)
aurinko(1560,700,70); vene(560,760,250); aallot(500,850,420); mies(690,650,60)
for i in range(7): mies(430+i*150,1720+18*(i%3),118,['miekka','keihäs'][i%2])
for i in range(6): mies(1560+i*120,1660+20*(i%2),106,['keihäs','miekka'][i%2])
for i in range(8): mies(330+i*230+r.uniform(-20,20),2080+r.uniform(-20,20),132,['miekka','keihäs','miekka'][i%3])
for i in range(5): mies(1720+i*110,1130+24*(i%2),88,'keihäs')
for i in range(4): mies(330+i*120,1230+20*(i%2),92,'miekka')
tuli(1700,820,260); [lintu(x,y,46) for x,y in((980,560),(1110,500),(1240,560),(830,470),(1370,450))]
for i in range(5): mies(560+i*210,300+22*(i%2),88,['keihäs','miekka'][i%2])
vene(1700,430,220); aallot(1660,520,360)
im=im.filter(ImageFilter.GaussianBlur(1.6)); im.save('tammi.png')
