from yhteinen import *
nollaa(W,H,S,.1); maailma((.02,.03,.07),.25)
lt=puu('lattia',(.30,.19,.11),(.13,.075,.04),akseli='Y',skaala=1.6,lastu=1.5); sein=puu('seinä',(.36,.24,.15),(.16,.095,.05),akseli='X',skaala=1.4,lastu=1.3)
for i in range(20): laatikko('l',(.078,1.2,.02),(-.76+i*.08,.1,-.0102+R.uniform(-.0012,.0012)),lt,bev=.002)
for i in range(11): laatikko('s',(1.9,.045,.061),(0,.335+R.uniform(-.003,.003),.03+i*.062),sein,bev=.009,vino=.002)
o=poika((.150,.03,.0135),(0,0,math.radians(-34)))
asento(o,vartalo=(26,0,0),paa=(10,0,8),lonkka_o0=(-128,0,-6),lonkka_v0=(-124,0,8),lonkka_o1=(112,0,0),lonkka_v1=(108,0,0),olka_o0=(-72,0,14),olka_v0=(-70,0,-14),olka_o1=(-30,0,-0),olka_v1=(-34,0,0))
# lattiaan: istuinluut ja kengät koskettavat pintaa, mikään ei leiju eikä uppoa
def alin(ob): return min((ob.matrix_world@Vector(c)).z for c in ob.bound_box)
bpy.context.view_layer.update(); lp=[c for c in o['lantio'].children if c.name.startswith('lantiopala')][0]
o['juuri'].location.z-=alin(lp)-.0006
for n in('lonkka_o','lonkka_v'):
    for _ in range(240):
        bpy.context.view_layer.update(); ke=[c for c in o[n][2].children if c.name.startswith('kenkä')][0]; dz=alin(ke)
        if abs(dz-.0004)<.0006: break
        o[n][0].rotation_euler.x+=math.radians(.4 if dz>0 else -.4); o[n][2].rotation_euler.x=-(o[n][0].rotation_euler.x+o[n][1].rotation_euler.x)-o['lantio'].rotation_euler.x
    print('LATTIA',n,round(alin(ke)*1000,2),'mm')
def kaikki(e):
    for c in e.children_recursive: yield c
for c in kaikki(o['juuri']): c.visible_shadow=False
# aikuisen miehen varjo: sama asento, sama hiuspehko
sil=[(-.02,0),(-.05,.05),(-.052,.13),(-.03,.20),(.005,.238),(.026,.246),(.020,.258),(.012,.272),(.011,.288),(.014,.303),(.021,.315),(.032,.323),(.041,.329),(.050,.327),(.060,.328),(.071,.322),(.081,.315),(.087,.303),(.091,.289),(.089,.275),(.083,.262),(.075,.250),(.072,.240),(.095,.222),(.118,.196),(.150,.150),(.176,.172),(.200,.166),(.214,.130),(.214,.060),(.232,.018),(.232,0)]
m=mat('sil'); s_=ob_from('mies',[(x,0,z) for x,z in sil],[tuple(range(len(sil)))],m); s_.visible_camera=False; s_.visible_glossy=False; s_.location=(-.115,.03,-.012); s_.scale=(.70,.70,.70)
L=(-.02,-.62,.050); valo('POINT',L,11,(1,.60,.30),.009)
valo('AREA',(.85,-.15,.6),3.0,(.35,.52,1),.25,(.1,.05,.05)); valo('SPOT',(.42,-.40,.40),4,(1,.72,.46),.03,(.15,.02,.07),spot=16)
kamera((.030,-.60,.150),(.022,.12,.112),39,3.2,(.15,.0,.09)); tallenna(OUT)
