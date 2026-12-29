from yhteinen import *
nollaa(W,H,S,.1); maailma((.03,.045,.08),.25)
lt=puu('lattia',(.30,.19,.11),(.13,.075,.04),akseli='Y',skaala=1.6,lastu=1.5); sein=puu('seinä',(.36,.24,.15),(.16,.095,.05),akseli='X',skaala=1.4,lastu=1.3)
for i in range(16): laatikko('l',(.078,1.2,.02),(-.6+i*.08,.1,-.0102+R.uniform(-.0012,.0012)),lt,bev=.002)
for i in range(11): laatikko('s',(1.5,.045,.061),(0,.335+R.uniform(-.003,.003),.03+i*.062),sein,bev=.009,vino=.002)
# kehto
kp=puu('kehto',(.60,.40,.22),(.36,.20,.09),akseli='X',skaala=5,lastu=5); K=niveljuuri('kehto',None,(.10,.06,.030)); K.rotation_euler=(0,math.radians(7),0)
laatikko('pohja',(.10,.165,.006),(0,0,.004),kp,parent=K)
for sx in(-1,1): laatikko('laita',(.006,.17,.052),(sx*.056,0,.028),kp,rot=(0,sx*math.radians(14),0),parent=K,vino=.0012,bev=.0018)
for sy,h in((-1,.052),(1,.088)): laatikko('paaty',(.118,.007,h),(0,sy*.084,h/2+.002),kp,rot=(sy*math.radians(-6),0,0),parent=K,vino=.0014,bev=.0025)
for sy in(-1,1):
    v=[];f=[];N=18
    for i in range(N+1):
        a=math.radians(-34+68*i/N); r=.155
        for rr in(r,r-.013):
            for d in(-.0045,.0045): v.append((rr*math.sin(a),d,.155-.026-rr*math.cos(a)+.0))
    for i in range(N):
        b=4*i; f+= [(b,b+1,b+5,b+4),(b+2,b+6,b+7,b+3),(b,b+4,b+6,b+2),(b+1,b+3,b+7,b+5)]
    f+=[(0,2,3,1),(4*N,4*N+1,4*N+3,4*N+2)]
    o=ob_from('jalas',v,f,kp,parent=K); o.location=(0,sy*.066,0); viiste(o,.0012)
# kapaloitu poika: veistetty kapalo, punainen kapalovyö
iho=puu('iho',(.76,.52,.31),(.60,.37,.19),skaala=5,lastu=7); kapalo=puu('kapalo',maali=(.60,.54,.43),kuluma=.42,skaala=8,lastu=6); vyo=pinta('vyö',(.42,.028,.018),.75)
si=pinta('si',(.01,.007,.005),.1); su=pinta('su',(.06,.02,.012),.8); tk=puu('tukka',(.86,.60,.22),(.66,.40,.12),skaala=3,lastu=.4)
B=niveljuuri('vauva',K,(0,.022,.052)); B.rotation_euler=(math.radians(-58),0,0)
sorvi('kapalo',[(.008,-.088),(.016,-.082),(.0215,-.05),(.024,-.022),(.019,-.004),(.010,.004)],kapalo,parent=B,n=14,faset=.03,sk=(1,.85))
for i in range(6):
    z=-.076+i*.0125; r=.0178+.0068*min(1,i/3.2); 
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.0012,major_segments=40,minor_segments=8); t=bpy.context.object; t.parent=B; t.location=(0,0,z); t.scale=(1.02,.88,1.6); t.rotation_euler=(math.radians(16 if i%2 else -16),0,0); t.data.materials.append(vyo)
P=niveljuuri('p',B,(0,0,.026)); P.rotation_euler=(math.radians(34),math.radians(3),math.radians(-20)); h=paa(iho,si,su,P,s=.86); lastutukka(h,tk,46,.72)
# äidin varjo: leikattu hahmo lampun ja seinän välissä, ei näy kameralle
sil=[(-.10,0),(-.115,.16),(-.095,.25),(-.075,.30),(-.05,.325),(-.04,.36),(-.012,.385),(.022,.378),(.040,.350),(.036,.318),(.018,.300),(.030,.285),(.075,.262),(.125,.222),(.168,.190),(.172,.176),(.158,.172),(.112,.196),(.062,.222),(.045,.20),(.055,.10),(.07,0)]
m=mat('sil'); o=ob_from('aiti',[(x,0,z) for x,z in sil],[tuple(range(len(sil)))],m); o.visible_camera=False; o.location=(-.125,.02,-.02); o.scale=(.56,.56,.56)
o.visible_glossy=False
L=(-.10,-.55,.055); valo('POINT',L,9.5,(1,.62,.32),.010)
valo('AREA',(.75,-.25,.6),3.0,(.35,.52,1),.25,(.1,.05,.05))
valo('SPOT',(.30,-.42,.42),5,(1,.72,.46),.03,(.10,.06,.09),spot=17)
kamera((.035,-.50,.215),(.025,.12,.105),42,2.8,(.10,.05,.095)); tallenna(OUT)
