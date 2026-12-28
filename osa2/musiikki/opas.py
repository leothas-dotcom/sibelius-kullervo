r"""Kuunteluopas tapahtumista: .venv\Scripts\python.exe osa2\musiikki\opas.py  (tapahtumat.json -> kuunteluopas.md). Korjaukset tehdään tapahtumat.json:iin ja alla oleviin teksteihin."""
import levy
from cuet import cue                                                                      # kaikki ajat musiikista: cuet.json ja tapahtumat.json
import json
import re
from pathlib import Path

D = Path(__file__).resolve().parent; _t = json.load(open(levy.mitta("tapahtumat"), encoding="utf8")); E, KOH = _t["tapahtumat"], _t["kohtaukset"]; CUET = json.load(open(D / "cuet.json", encoding="utf8"))["cuet"]; aika = lambda t: f"{int(t) // 60}:{t % 60:04.1f}".replace(".", ",")
JAKSOT = [
    (0, cue("laskee_kuusella"), "Kehto 1", "Laulu lapselle, mutta sen sisällä on koko ajan pieni hankaus: G painaa Fis:ää vasten ja antaa sitten periksi. Pohja on Fis:n varassa, joten koti (H) ei ole vielä alla. Se tulee vasta 0:28, kun laulu on jo alkanut."),
    (cue("laskee_kuusella"), cue("niitty_aukeaa"), "Loitsu 1", "Kaikki ahtautuu muutaman sävelen ympärille, basso askeltaa näppäillen. Kolme kertaa yksi korkea ääni syttyy yksin ja syöksyy alas."),
    (cue("niitty_aukeaa"), cue("valkoinen_paita", 2.7), "Kehto 2", "Laulu palaa oktaavia korkeammalta ja loistaa. Sitten kaikki riisutaan: 1:28 jäljellä on kaksi ääntä tyhjän päällä."),
    (cue("valkoinen_paita", 2.7), cue("kallio_jarvimaa_aukeaa"), "Loitsu 2", "Sama junnaava sävelmä matalana ja tummana. 2:11 lattia pettää kesken kasvun. Lopussa neljä juoksua kiipeää, viimeinen ei enää palaa alas."),
    (cue("kallio_jarvimaa_aukeaa"), cue("kumartuu_hiljaisuus", 1), "Kehto 3, tyhjyys ja kaksi sointua", "Laulu täydellä äänellä, alla aalto. Alun hiljaisin ele (0:08) palaa 2:49 jakson kovimpana hetkenä. Sitten yli minuutti lähes tyhjää: kiertävä sävelmä, joka katkeaa kesken, ja kaksi yksinäistä sointua, joiden välissä ei ole mitään."),
    (cue("kumartuu_hiljaisuus", 1), cue("hiljaisuus_ennen_ukkosta", 1.2), "Paimen 1", "Räjähdys tyhjästä uuteen sävellajiin ja nopeampaan tahtiin. Riemu huipentuu 4:59. Sitten orkesteri riisutaan soitin kerrallaan, kunnes ilmaan jää yksi ratkaisematon sointu."),
    (cue("hiljaisuus_ennen_ukkosta", 1.2), cue("7.16b", 3.1), "Kehto 4", "Koko orkesteri lyö. Fis lukittuu pohjaksi 50 sekunniksi, ja iskut kovenevat porras kerrallaan. Iskujen keskellä 6:35 on yllättäen neljän pitkän äänen laulu. Viimeisen iskun sisältä jää yksi korkea A, joka laskeutuu osan hiljaisimpaan kohtaan."),
    (cue("7.16b", 3.1), cue("8.11a", .3), "Loitsu 3", "Kysymys ja vastaus, alla levoton vesi. Huippusävel nousee joka lauseessa: E, Fis, Gis."),
    (cue("8.11a", .3), cue("viimeinen_tomays_takavalot", 3.71), "Kehto 5", "Laulu hyökynä. Iskut katkaisevat sen, vasket vaihtavat soinnun, ja 8:44 koko orkesteri putoaa pois."),
    (cue("viimeinen_tomays_takavalot", 3.71), cue("10.13a", .55), "Paimen 2", "Luonto alkaa saman soinnun sisältä, johon väkivalta päättyi. Sama aihe matalampana ja tummempana. 9:44 torvikutsu, jonka toinen kerta on väärässä sävellajissa. Seitsemän sekunnin trilli jää ilman pohjaa."),
    (cue("10.13a", .55), cue("viimeinen_tupsu_jaljella", 2.2), "Loitsu 4 ja lasku", "Minuutin nousu kolmella portaalla: Fis, G, A. 11:13 se katkaistaan kesken lauseen, on täysi hiljaisuus, ja jatkuu kuin mitään ei olisi tapahtunut. Sitten basso laskee portaittain H–G–E–D–C, ja loitsu kutistuu yhteen ainoaan säveleen."),
    (cue("viimeinen_tupsu_jaljella", 2.2), cue("kahlaa_pimeaan", 4.95), "Kaksi purkausta", "Osan kovimmat hetket, kumpikin tyhjästä. Kummankin perään jää hiljainen sointu kuin toisesta maailmasta."),
    (cue("kahlaa_pimeaan", 4.95), cue("loppusointu_5_aurinko", 12.3), "Kehto 6", "Alku palaa samoilla sävelillä, mutta vastauksen paikalla keinuu vain basso. Pitkä Fis, jonka varassa koko osa on odottanut, purkautuu H:lle vasta 13:30. Viisi sointua hengittää, eikä yhdessäkään ole aksenttia."),
]
tx = lambda s: re.sub(r"(?<![\d:,.])([1-8]?\d{2}(?:\.\d+)?)(?=:n|:stä|:ää|:tä|:een|:llä|:lla| palaa| toist| uudest|$|[ ,;.)])(?! ?(?:Hz|hert|desib|dB|s\b|sek|%|millis))", lambda m: aika(float(m[1])) if 60 <= float(m[1]) < 842.5 and "." in m[1] else m[1], s)
o = ["# II osa, Kullervon nuoruus: kuunteluopas", "", levy.lue(levy.polku("ajat"))["nimi"].split(",")[0] + ", " + aika(levy.lue(levy.polku("ajat"))["kesto"])[:-2] + ". **Neljäs versio 28.12.2026:** koko levytys kuunneltu kahteen kertaan 10 sekunnin paloina äänestä mitattujen kuvien avulla (`kuuntele.py`), ja jokainen aika verrattu äänen alkuun (`hetki.py`, tyypillinen ero 0,04 s). Luettelossa on " + f"{len(E)} tapahtumaa. Partituuria ei ole käytetty. Tämä sivu on generoitu (`opas.py`); täydellinen luettelo yksityiskohtineen on `tapahtumat.json`, toistuvat teemat `teemat.json`.", "",
     "**Merkit:** **lihavoitu** = jokainen salissa huomaa · tavallinen = muusikko huomaa · (?) = epävarma tai todennäköinen. Soittimet ovat arvioita, koska kone erottaa puhaltimet heikosti. Levyn noin 50 hertsin hurina (G1) kuuluu läpi koko osan eikä ole soittoa.", "",
     "## Mitä koko osassa tapahtuu", "1. **Heti ensimmäisessä soinnussa G hankaa Fis:ää vasten.** Samat kaksi säveltä hankaavat osan kovimmassa iskussa 11:43 ja aivan lopussa 13:25.", "2. **Basso soi pitkään Fis:llä, noin kolmanneksen koko ajasta.** Vasta 13:30 se siirtyy H:lle, ja silloin osa kuulostaa ensi kertaa loppuun soitetulta.", "3. **Kolmen sävelen melodia Gis–E–D soi 0:08 hyvin hiljaa.** 2:49 sama melodia tulee koko orkesterilla.", "4. **Klarinetin tanssimelodia alkaa kaksi kertaa, 4:14 ja 8:48.** Kummallakin kerralla orkesteri on iskenyt juuri ennen sitä.", "5. **Kolme melodiaa katkeaa ennen loppuaan:** 3:46, 11:13 ja 13:27.", "6. **Viulujen laulu soi viisi kertaa eri tavalla:** 0:26 tummana, 1:16 oktaavia korkeammalta, 2:33 ja 8:11 täydellä orkesterilla, 12:29 ohuena.", ""]
def ajoiksi(x):
    """Sekunnit minuuteiksi: "57,35 s, 63,1 s ja 68,8 s" -> "0:57,4, 1:03,1 ja 1:08,8"."""
    return re.sub(r"\b(\d{1,3})(?:[.,](\d+))?(?= s\b|, \d{1,3}[.,]\d+ (?:s|ja)\b| ja \d{1,3}[.,]\d+ s\b)( s)?", lambda q: aika(float(f"{q[1]}.{q[2] or 0}")), x)


NIMI = {int(k): v for k, v in re.findall(r"^## (\d+)\. (.+?) \(", (D.parent / "KASIKIRJOITUS.md").read_text(encoding="utf8"), re.M)}; tarina = {}
for c in CUET: tarina.setdefault(c["tapahtuma"], []).append(c)
teko = lambda c: re.sub(r"^\W+", "", c["teko"]).split(". ")[0].rstrip(" ,.:")
for a, b, n, t in JAKSOT:
    R = [e for e in E if a - .05 <= e["t"] < b - .05]; o += [f"## {aika(a)[:-2]}–{aika(b)[:-2]} {n}", t, ""]
    for k in KOH:
        if a - .3 <= k["alku"] < b - .3: o += [f"**Mitä korva kuulee, kun kohta alkaa {aika(k['alku'])[:-2]}.** {ajoiksi(k['kuulokuva'])}", ""] + [f"- *{ajoiksi(x)}*" for x in k["tuntomerkit"]] + [""]
    o += [f"*{len(R)} tapahtumaa, tässä {sum(e['paino'] >= 2 or e['id'] in tarina for e in R)}. ▶ = tarinan hetki (kohtaus ja teko).*", ""]
    for e in R:
        if e["paino"] < 2 and e["id"] not in tarina: continue
        m = tx(e["mita"].strip()); so = (e.get("soitin") or "").strip(); su = tx((e.get("suhde") or "").strip()); o.append(f"- {aika(e['t'])} " + (f"**{m}**" if e["paino"] == 3 else m) + (f" *{so}*" if so else "") + (f" · {su}" if su else "") + ("" if e["varmuus"] == "varma" else " (?)") + "".join(f" ▶ **{c['kohtaus']}:** {teko(c)}" for c in tarina.get(e["id"], [])))
    o.append("")
o += ["## Tarinan hetket ja musiikki", "Jokainen käsiksen aika tulee tästä luettelosta (`cuet.json`), ja tarkistin `cuet.py` vertaa sen käsikseen, tapahtumiin ja ääneen.", ""]
import cuet
import levy
for k, v in NIMI.items(): o += [f"**{k}. {v}:** " + "".join(f"\n- {aika(cuet.aika_cuelle(c))} {teko(c)[:1].lower() + teko(c)[1:]}" for c in CUET if c["kohtaus"] == k), ""]
open(D / "kuunteluopas.md", "w", encoding="utf8", newline="\n").write("\n".join(o)); print(len(o), "riviä", sum(len(x) for x in o) // 1000, "kt")
