"""yovahti.py : 4K-yöajon vahti. Yksi Blender pyörii aina; toinen (ja kolmas) lähtee rinnalle vain, kun otosten mitattu muistintarve mahtuu kortille. Jumittunut Blender suljetaan ja otos jatkuu myöhemmin puuttuvista ruuduista.
Näin on kuvattu versiot 5-7 (4K, noin 10 000 ruutua): python elokuva/yovahti.py. Kokeilu ilman renderöintiä: python elokuva/yovahti.py koe (mitä puuttuu).
VALIT=1: liikkeen väliin puuttuvat ruudut kuvataan oikeasti kansioihin _4k_v (porokohtaukset versiossa 7). Ensin liikemitta.py -> liike.json, sitten otosten nimet (tai sana kaikki) tiedostoon vali_otokset.txt.
Kaikki tiedostot ovat kansiossa build/elokuva/yo: loki yovahti.txt, mitatut muistintarpeet tarve.json, enint.txt = montako rinnakkain, karki.txt = ensin nämä, lykatty.txt = ei vielä näitä, yovahti.seis = ei uusia otoksia, käynnissä olevat loppuun."""
import json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from levytys import LEV
J = Path(__file__).resolve().parent.parent; os.chdir(J); B = Path("build/elokuva"); T = B / "yo"; T.mkdir(parents=True, exist_ok=True); VALIT = os.environ.get("VALIT") == "1"; LOKI = T / "yovahti.txt"; TARVE = T / "tarve.json"
BASH = r"C:\Program Files\Git\bin\bash.exe"; SMI = "nvidia-smi"; KORTTI = 12282 / 1024; VARA = float(os.environ.get("VARA", 1.2)); RAMVARA = 2.5; TILA = os.environ.get("TILA", "0.25"); ENINT = int(os.environ.get("ENINT", 3))
OLETUS = dict(alku=4.2, harju=4.2, paluu=3.3, koti=5.2, metsa=5.2, kerros=4.0)
RAMTARVE = dict(alku=4.6, harju=4.6, paluu=4.2, koti=8.8, metsa=8.8, kerros=4.6)
tarve = json.loads(TARVE.read_text()) if TARVE.exists() else {}
def kirjaa(*a):
    r = time.strftime("%d.%m. %H:%M:%S ") + " ".join(str(x) for x in a); print(r, flush=True); open(LOKI, "a", encoding="utf-8").write(r + "\n")
def ehja(f):
    try:
        if f.stat().st_size < 1000: return False
        if f.suffix != ".jpg": return True
        with open(f, "rb") as q: q.seek(-2, 2); return q.read() == b"\xff\xd9"
    except OSError: return False
N8 = {"a04": 8, "a06b": 6, "m02b": 8, "m03": 4, "k02": 8, "y20": 16}
def otokset():
    if VALIT:
        return valiruudut()
    r = []
    for j in ("alku", "harju", "paluu", "koti", "metsa"):
        for n, x, y in json.load(open(B / f"{LEV}_{j}_filmi/otokset.json")): r.append(dict(j=j, k=f"{LEV}_{j}_4k", n=n, koko="3840x1920", nay=N8.get(n, 2), r=list(range(0, round((y - x) * 24), 2)), p=".jpg", laji=j))
    L = {n: (x, y) for n, x, y in json.load(open(B / f"{LEV}_alku_filmi/otokset.json"))}
    for n in ("a02", "a02b", "a02c", "a03", "a04", "a05", "a06", "a06b", "a07", "a08"):
        x, y = L[n]; r.append(dict(j="alku", k=f"{LEV}_alku_4k_kerros", n=n, koko="1920x960", nay=8, r=list(range(0, round((y - x) * 24), 2)), p=".png", laji="kerros"))
    for o in r: o["id"] = o["k"] + "/" + o["n"]; o["yrit"] = 0; o["lepo"] = 0
    return r
KER = ("a02", "a02b", "a02c", "a03", "a04", "a05", "a06", "a06b", "a07", "a08")
RAJA = float(os.environ.get("RAJA", .1))
def valiruudut():
    """Väliruudut, joita ei saa laskea: liike.json:n suurin epäjatkuva läiskä >= RAJA %. Kuvataan kansioon _4k_v."""
    r = []
    for q, L in json.load(open(T / "liike.json")).items():
        j, n = q.split("/"); v = [x[0] + 1 for x in L if x[3] >= RAJA]
        if v and (n in lista("vali_otokset.txt") or "kaikki" in lista("vali_otokset.txt")): r.append(dict(j=j, k=f"{LEV}_{j}_4k_v", n=n, koko="3840x1920", nay=N8.get(n, 2), r=v, p=".jpg", laji=j))
    r += [dict(o, k=f"{LEV}_alku_4k_kerros_v", koko="1920x960", nay=8, p=".png", laji="kerros") for o in r if o["j"] == "alku" and o["n"] in KER]      # railojen valokerros samoille väliruuduille
    for o in r: o["id"] = o["k"].replace("_v", "") + "/" + o["n"]; o["yrit"] = 0; o["lepo"] = 0
    return r
def puuttuu(o): return [i for i in o["r"] if not ehja(B / o["k"] / o["n"] / f"{i:05d}{o['p']}")]
def tar(o): return tarve.get(o["id"], OLETUS[o["laji"]])
def ps(k):
    try: return subprocess.run(["pwsh", "-NoProfile", "-Command", k], capture_output=True, text=True, timeout=40).stdout
    except Exception: return ""
MITTA = r"""$b=@{}; Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | ForEach-Object { $b[[string]$_.ProcessId]=$_ }
$g=@{}; foreach($c in @('Dedicated','Shared')){ try { (Get-Counter "\GPU Process Memory(*)\$c Usage" -ErrorAction Stop).CounterSamples | ForEach-Object { if($_.InstanceName -match 'pid_(\d+)_'){ $g["$c"+$Matches[1]]+=$_.CookedValue } } } catch {} }
foreach($p in $b.Keys){ '{0}|{1:F2}|{2:F2}|{3}' -f $p,($g["Dedicated$p"]/1GB),($g["Shared$p"]/1GB),$b[$p].CommandLine -replace ',(\d\d)\|','.$1|' }
'RAM|{0:F2}' -f ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB) -replace ',','.'"""
def mittaa():
    r, ram = {}, None
    for x in ps(MITTA).splitlines():
        q = x.split("|", 3)
        if q[0] == "RAM": ram = float(q[1])
        elif len(q) == 4: r[int(q[0])] = (float(q[1]), float(q[2]), q[3].replace("\\", "/"))
    try: kay = float(subprocess.run([SMI, "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout) / 1024
    except Exception: kay = None
    return r, ram, kay
def sulje(pid): ps(f"$q=Get-CimInstance Win32_Process -Filter 'ProcessId={pid}'; if($q.Name -eq 'blender.exe' -and $q.CommandLine -match '{LEV}_\\w+_4k'){{ Stop-Process -Id {pid} -Force -Confirm:$false }}")
ajossa = []
def lista(nimi):
    try: return (T / nimi).read_text().split()
    except OSError: return []
def elaa(o): return o["p_"] is None or o["p_"].poll() is None
def aloita(o):
    env = dict(os.environ, TARKKA="1", W="86400", OSA="1/1", ELOKUVA=o["j"], BMAX="6", CYCLES_CONCURRENT_STATES_FACTOR=TILA); g = f"v{int(time.time())}"
    if VALIT: env["VAIN"] = ",".join(map(str, puuttuu(o)))
    if o["laji"] == "kerros": env["KERROS"] = "1"
    (B / o["k"]).mkdir(exist_ok=True)
    o.update(p_=subprocess.Popen([BASH, os.environ.get("AJO", "elokuva/ajaD.sh"), f"build/elokuva/{o['k']}", g, o["n"], o["koko"], str(o["nay"]), "2"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL), t0=time.time(), g=g, alku=len(puuttuu(o)), viim=time.time(), jaljella=None, pid=None, yli=0, huippu=0)
    ajossa.append(o); kirjaa("alkaa", o["j"], o["n"], o["alku"], "ruutua, tarve", f"{tar(o):.1f} Gt")
def main():
    O = otokset(); jono = [o for o in O if puuttuu(o)]; kirjaa("vahti alkoi:", len(jono), "otosta,", sum(len(puuttuu(o)) for o in jono), "ruutua"); vh = time.time(); vr = sum(len(puuttuu(o)) for o in jono)
    for p, x in mittaa()[0].items():                      # vahti käynnistyi uudestaan: jo pyörivät omat Blenderit otetaan mukaan
        for o in jono:
            if f"/{o['k']} {o['n']} " in x[2]: o.update(p_=None, t0=time.time() - 60, g="?", alku=len(puuttuu(o)), viim=time.time(), jaljella=None, pid=p, yli=0, huippu=0); ajossa.append(o); kirjaa("jatkuu", o["j"], o["n"], o["alku"], "ruutua")
    vj = time.time()
    while True:
        b, ram, kay = mittaa(); nyt = time.time(); omat = 0
        if (T / "enint.txt").exists(): globals()["ENINT"] = int((T / "enint.txt").read_text())      # rinnakkaisten määrä vaihtuu kesken ajon
        if nyt - vj > 60:                                                                          # kesken ajon vapautetut otokset mukaan jonoon
            lyk0 = lista("lykatty.txt"); uudet = [o for o in O if o not in jono and o["n"] not in lyk0 and puuttuu(o)]; vj = nyt
            if uudet: jono += uudet; kirjaa("jonoon lisää:", " ".join(o["n"] for o in uudet))
        for o in list(ajossa):
            hae = [(p, v) for p, v in b.items() if f"/{o['k']} {o['n']} " in v[2]]
            if hae: o["pid"], v = hae[0]; omat += v[0]; o["yli"] = o["yli"] + 1 if v[1] > .6 else 0; o["huippu"] = max(o["huippu"], v[0] + max(0, v[1] - .1)); o["oma"] = v
            j = len(puuttuu(o))
            if j != o["jaljella"]: o["viim"] = nyt; o["jaljella"] = j
            if o["huippu"] > 2 and nyt - o["t0"] > 60: tarve[o["id"]] = round(max(o["huippu"], tarve.get(o["id"], 0) if o["yli"] else 0), 2)
            loppu = (o["p_"] is not None and o["p_"].poll() is not None) or (hae == [] and nyt - o["t0"] > 150 and b is not None and ram is not None)
            if j == 0 or loppu:
                if elaa(o) and j == 0 and hae and nyt - o["viim"] < 40: continue                # viimeinen ruutu juuri valmis: annetaan sulkeutua itse
                if o["pid"] in b: sulje(o["pid"])
                if elaa(o) and o["p_"]: o["p_"].kill()
                ajossa.remove(o); s = nyt - o["t0"]; n = o["alku"] - j; kirjaa("valmis" if j == 0 else "KESKEN", o["j"], o["n"], n, "ruutua", f"{s:.0f} s, {s / max(1, n):.1f} s/ruutu, muisti {o['huippu']:.1f} Gt", f"(puuttuu {j})" if j else "")
                if j == 0: jono.remove(o)
                else: o["yrit"] += 1; o["lepo"] = nyt + 30 * o["yrit"]
                TARVE.write_text(json.dumps(tarve, indent=0)); continue
            hidas = nyt - o["viim"] > (900 if o["jaljella"] == o["alku"] else 300) or (o["yli"] >= 12 and nyt - o["viim"] > 60)
            if hidas or (o["yli"] >= 4 and len(ajossa) > 1 and o is ajossa[-1]):
                kirjaa("JUMISSA" if hidas else "EI MAHDU", o["j"], o["n"], f"muisti {o.get('oma', ('?',))[0]}+{o.get('oma', ('?', '?'))[1]} Gt, puuttuu {j}")
                if o["pid"]: sulje(o["pid"])
                if o["p_"]: o["p_"].kill()
                ajossa.remove(o); o["yrit"] += 1; o["lepo"] = nyt + 30 * o["yrit"]; TARVE.write_text(json.dumps(tarve, indent=0))
        if not jono: break
        if not ajossa and (T / "yovahti.seis").exists(): kirjaa("seis-tiedosto: vahti lopettaa"); return
        muut = max(.8, (kay or 3) - omat); vapaa = KORTTI - VARA - muut - sum(max(tar(o), o["huippu"]) for o in ajossa)
        if len(ajossa) < ENINT and ram and kay is not None and not (T / "yovahti.seis").exists() and all(nyt - o["t0"] > 45 and o["huippu"] > 2 for o in ajossa):
            e = [o for o in jono if o not in ajossa and o["lepo"] < nyt and o["yrit"] < 8]
            lyk, kar = lista("lykatty.txt"), lista("karki.txt")                     # lykatty: odottavat korjausta; karki: ensin
            e = [o for o in e if o["n"] not in lyk]
            sopii = [o for o in e if tar(o) <= vapaa] if ajossa else e
            if ajossa: sopii = [o for o in sopii if ram >= RAMVARA + RAMTARVE[o["laji"]]]
            if sopii:
                sija = lambda o: kar.index(o["n"]) + 30 * max(0, o["yrit"] - 1) if o["n"] in kar else 999                      # karki.txt = järjestys
                sopii.sort(key=lambda o: (sija(o), o["yrit"], -tar(o), O.index(o)) if ajossa else (sija(o), o["yrit"], JARJ.index(o["laji"]), O.index(o)))
                aloita(sopii[0]); time.sleep(3)
            elif not ajossa and not e and not lyk: kirjaa("KAIKKI YRITYKSET KÄYTETTY:", [o["n"] for o in jono]); return
        if nyt - vh > 1200:
            r = sum(len(puuttuu(o)) for o in jono); v = (vr - r) / ((nyt - vh) / 60); kirjaa(f"TILANNE jäljellä {r} ruutua, {v:.1f} ruutua/min, valmis arviolta", time.strftime("%d.%m. %H:%M", time.localtime(nyt + r / max(v, .1) * 60)), "muut ohjelmat", f"{muut:.1f} Gt, RAM {ram} Gt"); vh, vr = nyt, r
        time.sleep(4)
    kirjaa("KAIKKI RUUDUT VALMIIT")
JARJ = ("metsa", "koti", "harju", "alku", "kerros", "paluu")
if __name__ == "__main__":
    if "koe" in sys.argv:
        t = time.time(); print(mittaa(), f"{time.time() - t:.1f} s"); O = otokset(); print({l: sum(len(puuttuu(o)) for o in O if o["laji"] == l) for l in JARJ}, f"{time.time() - t:.1f} s")
    else: main()
