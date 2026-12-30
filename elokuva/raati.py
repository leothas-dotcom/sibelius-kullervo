"""Sokkoraati YouTube-paketeille (Niko 30.12.2026: "raati, joka koostuu erilaisista ihmisistä, ja iteroi, kunnes useammat klikkaisivat").
Raatilainen näkee aidon näköisen YouTube-ruudun: seitsemän oikeaa kilpailijaa hänen omasta syötteestään ja yksi oma paketti, eikä tiedä, mikä niistä on testissä.

    python elokuva/raati.py syote paketit.json maija,robert,...     kuvat build/raati/syotteet/<paketti>/<nimi>.png
        paketit.json: {"a": {"kuva": "F:/.../x.jpg", "en": "otsikko", "fi": "...", "ja": "..."}}
    Workflow(scriptPath="elokuva/raati.js", args={"dir": "F:/.../build/raati/syotteet", "packs": ["a"], "ketka": ["maija", ...]})
    python elokuva/raati.py tulos <workflown tulostiedosto>          klikkaukset ja perustelut
    python elokuva/raati.py liuska runs/shorts_v3/hiljaa.mp4 [nimi=polku.mp4 ...]   valmis Short liuskana build/raati/liuskat/<nimi>.jpg

Pyyhkäisytesti: sama raati.js, args={"laji": "shorts", "dir": "F:/.../build/raati/liuskat", "shorts": {"tuuba": ["12.9 s", "mitä kuuluu", "otsikko"], ...}, "ketka": [...]}.
Mukaan aina jokin vanha, jonka oikea luku tiedetään. Kalibrointi 30.12.2026: vanha pikkukuva oikeasti 0,8 % -> raati 0/10; vanhat Shortsit oikeasti 15-23 % jäi -> raati 0-62 %, loppuun 0 %.
Shorteista luetaan ensin, osaako katsoja kertoa jutun ja mitä hän haluaa tietää, vasta sitten sekunnit: tuuban katsoi yli 2 s 24/26, mutta kukaan ei olisi avannut elokuvaa.
Raati on tekoäly, ei yleisö: se löytää vian ja järjestyksen, ei oikeaa prosenttia. Raadissa istuvat ne, joille video on tehty."""
import html
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

J = os.path.abspath("build/raati").replace("\\", "/")
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
LUVUT = False                                                                          # katseluluvut piiloon kaikilta: mitataan pakettia, ei kanavan ikää
# Oikeat kilpailijat 30.12.2026: id|katselut|kesto|ikä|kanava|otsikko. Kerätään uudestaan, kun testataan uutta videota.
VIDEOT = '''osxzplQ5_Vs|29 t.|0.31|1 pv sitten|Suomen riistakeskus|Kotka nappasi supikoiran
W2vaCpEnDYM|53 t.|1.00.56|11 pv sitten|KasettiTV|Joulukonsertti MTV 24.12.1982
EnkRLHaWchQ|2,2 t.|27.53|1 v sitten|Villaa ja vihreää teetä|Alasuq polar neule - langasta valmiiksi neuleeksi
99Jf7n5N-f8|100 t.|37.12|2 kk sitten|Petteri Mikkonen|TOTUUS SUOMEN MUINAISUSKOSTA - Mitä Kalevala ei kerro
ECis41K5VOQ|2,8 milj.|4.21|15 v sitten|jorkale|Jarkko Ahola - Sylvian joululaulu
c_RUgrYofnc|23 t.|35.28|3 v sitten|Arttu Kotisara|Elämää Korvatunturin maassa. Luontoelokuva Savukoskelta. Videosara.
EtTphEeklKY|65 t.|29.31|1 v sitten|Janita K|Jouluaatto 2025 ✨ + joulupäivä & tapsa
YNP7hi9GzZ8|69 t.|23.36|2 vk sitten|Karu & Siiri 北欧暮らし|12月の北欧暮らし🌿 冬本番の日常 / クリスマスマーケットとスーパーへ
pcsk9KOgLxk|584 t.|9.40|1 kk sitten|ブレーンYouTubeチャンネル|《全国金賞》高等学校：第74回（2026）全日本吹奏楽コンクール全国大会 金賞団体の自由曲演奏
XAhHxn1eS10|4,2 milj.|4.48|6 v sitten|stage team bellkiss|習志野市立習志野高等学校吹奏楽部 第50回定期演奏会 さくらのうた
tIYCBxmnWXY|590 t.|8.26|13 v sitten|kbasser|Sibelius Finlandia NHK Symphony
0BZOl07czVI|4,6 milj.|3.23.34|4 v sitten|癒しの映像館|【癒し・4K映像】心安らぐ夜空（天の川・オーロラ・星空と流れ星）と瞑想音楽！
TOKvJmM8uMk|482 t.|7.58|11 v sitten|みゅーじっくぱんだ|【吹奏楽名演】カルミナ•ブラーナ〔大阪桐蔭 : 2009年全日本吹奏楽コンクール〕
gtq24qEkAco|58 t.|22.48|1 kk sitten|Karu & Siiri 北欧暮らし|北欧の冬支度🌿 寒い日々を、ちょっと楽しむ
V5Ar0dKnl6Y|10 milj.|4.37|4 v sitten|SonySoundtracksVEVO|Bear McCreary - God of War Ragnarök | God of War Ragnarök (Original Soundtrack) ft. Eivør
DYDs_Inzkz4|13 milj.|29.06|4 v sitten|VaatiVidya|Elden Ring's Lore ► Explained!
-Soatt7TMaA|20 t.|2.07.12|2 kk sitten|Epic Music Mix|EPIC BATTLE MUSIC ⚔️ | Most Powerful Dark Fantasy Orchestral Music Mix 2026
PvoAJIrq0fc|5 milj.|32.24|3 v sitten|Jake Doubleyoo|Norse Mythology Explained (COMPILATION #1)
lkxSFvySVQU|2,5 milj.|22.05|2 v sitten|Erik Grankvist|Surviving -30° Winter Alone In Wilderness Log Cabin
-32-6FqGW2E|12 milj.|4.46|4 v sitten|SonySoundtracksVEVO|Hozier and Bear McCreary - Blood Upon the Snow (from God of War Ragnarök) - Lyric Video
JsCDpUdN6jw|209 t.|1.30.58|1 v sitten|EthanOnEverything|Elden Ring Lore EXPLAINED In The Simplest Way Possible
bKafHwTV0HU|274 t.|10.48|7 pv sitten|GOBELINS Paris|LE CHAT BLEU - Animation Short Film 2026 - GOBELINS
AK__CEtRyQ0|51 t.|6.46|3 pv sitten|MPZ|Exploration - Blender Short Film
pW5RUqODq44|341 t.|9.58|13 pv sitten|BANG BANG - A shot of shorts|Saba - A Poetic Animated Short Film About Grief, Memory and the Search for Closure by Liron Topaz
39h7ZJbRcsw|449 t.|1.22|3 kk sitten|Blender Studio|OVERGROWN - Blender Feature Film (Teaser)
kP_3FNa3FT4|351 t.|7.27|3 vk sitten|GOBELINS Paris|WHILE WATCHING WHALES - Animation Short Film 2026 - GOBELINS
a1MbaxIdTQY|18 t.|11.29|9 kk sitten|Toniko Pantoja|Everyone is starting their own indie animation studio..
xOXolSQcEb4|13 milj.|11.46|1 v sitten|The Art of Aaron Blaise|SNOW BEAR - A Hand-Drawn Animated Short Film (4K) by Aaron Blaise
jjhiTyF0MvY|2,7 milj.|51.35|1 v sitten|Peter Santenello|Inside Michigan's Upper Peninsula (Finnish Community)
tRkuVSfhvGo|372 t.|1.13.40|3 vk sitten|BBC Earth|Extraordinary Winter Wildlife Moments | BBC Earth
fd16sNr9T2Q|75 milj.|4.05|6 v sitten|André Rieu|André Rieu - The Second Waltz (official video 2020)
LqWHKjCiGRo|12 milj.|40.11|8 v sitten|My Self Reliance|Off Grid Log Cabin: Alone with my Dog in an Ice Storm
jA2Y-lWHxKI|250|15.04|7 pv sitten|The Quiet History|Why Is Michigan's Upper Peninsula So Finnish?
se2Fn-y3B6A|2,9 milj.|44.25|5 v sitten|Nat Geo Animals|Land of Ice and Snow (Full Episode) | Wild Nordic
cTQ3Ko9ZKg8|48 milj.|53.32|6 v sitten|Netflix|Our Planet | Frozen Worlds | FULL EPISODE | Netflix
EcjvvBbZhn4|497 t.|34.07|10 v sitten|hr-Sinfonieorchester – Frankfurt Radio Symphony|Sibelius: 5. Sinfonie ∙ hr-Sinfonieorchester ∙ Hugh Wolff
fE0RbPsC9uE|4 milj.|8.12|9 v sitten|BBC Music|Sibelius: Finlandia (Prom 75)
HERuqBLAyEo|434 t.|1.37.35|1 v sitten|VOCES8|VOCES8 – over 90 minutes of timeless choral favourites
hDzor0VXy0M|235 t.|1.12.57|11 v sitten|Jukka-Pekka Saraste|Sibelius: Kullervo - Jukka-Pekka Saraste & Finnish Radio Symphony Orchestra
IX1zicNRLmY|16 milj.|5.44|11 v sitten|KingsCollegeChoir|Allegri | Miserere mei | King's College, Cambridge
RRS6dIgn_QI|496 t.|32.03|15 v sitten|Oslo Philharmonic|Jean Sibelius: Symphony No. 5
fRL447oDId4|16 milj.|7.37|11 v sitten|Vlaams Radiokoor|Agnus Dei - Samuel Barber LIVE
w7brpxPmvhU|3,3 milj.|10.51|1 v sitten|Nina Podlesnyak|Foundling | Award Winning Animated Short Movie
GXnfBYPsAuE|9,3 milj.|2.11.38|2 v sitten|BBC Earth|A Winter Wildlife Wonderland | BBC Earth
WIPV1iwzrzg|5,7 milj.|3.21|8 v sitten|E4 IMAGINATION|Disney-Pixar "PIPER" - Cute Motivational short movie.
B4EPW7JUMTM|15 milj.|13.06|1 v sitten|Forevergreen Film|FOREVERGREEN — Academy Award®–Nominated Animated Short Film
07d2dXHYb94|558 milj.|4.05|8 v sitten|Dogs Inc|Pip | A Short Animated Film by Dogs Inc
aiQC-8E_7lE|299 t.|8.57|2 v sitten|GOBELINS Paris|THE SHYNESS OF TREES - Animation Short Film 2024 - GOBELINS
d9glQ79ffXE|584 t.|3.03.39|2 vk sitten|Cozy Cabin Ambience|A Quiet Night in a Cozy Cabin ❄️ Smooth Jazz, Warm Fireplace Sounds & Falling Snow
UCPZzEbhNJw|2,5 milj.|25.02|2 v sitten|Paolo fromTOKYO|Day in the Life of a Japanese Anime Director
HJzZREoEBMo|404 t.|3.49|6 v sitten|Victor Vision|Bloom: A Touching Animated Short Film about Depression and What It Takes to Recover
ofnCdC8P70g|16 milj.|5.00|10 v sitten|Marsha Onderstijn|The Life of Death
Fc7XWW_Ehb8|56 milj.|4.29|11 v sitten|Nobel Peace Prize Concert|AURORA - RUNAWAY - The 2015 Nobel Peace Prize Concert
hShR6rCGsAA|887 t.|22.41|9 kk sitten|Erik Grankvist|How I Live Alone Without Power -30°C Winter
60YxSMN-Hxo|607 t.|4.20|6 v sitten|TwoSetViolin|Professional Orchestral Musician: Expectation vs Reality
IizUHzmcPGA|644 t.|21.58|11 v sitten|Southeast Trombone Symposium|STS 2015 Faculty Orchestral Excerpts masterclass
QQwT9o2iINI|816 t.|5.10|13 v sitten|Göteborgs Symfoniker|A day in the life - Gothenburg Symphony
WuSAQ0xtk7I|81 t.|0.30|6 v sitten|Wum|Mahler 7 - Bass Trombone Solo - Christoph Schwarz - 1989 Tokyo Summer Festival
FAFouzo3ZHQ|406 t.|32.36|8 v sitten|greatclassicrecords|Sibelius : Symphony 5 (Full) - Karajan
PiwIdg3QnX4|1,1 milj.|22.44|1 v sitten|Asbjorn Olsen-Berg Bushcraft|Winter Overnight in a Bushcraft Log Cabin - Off Grid - Blizzard
Vhu0K5c3dvI|10 t.|31.53|2 pv sitten|Koillismaan kutsu|Joulu toi uuden suru uutisen 💔
aeuIULIpo4w|38 t.|35.58|2 pv sitten|Annukka Lascelles|Äiti ja puoliso epäiltyinä: Hannah Petteyn myrkytys
v_UwWbC08xo|2,5 t.|23.22|2 pv sitten|PAULAVANAMO|MEIDÄN JOULUVIIKKO: Vika vlogi Suomesta ja saatiin asunto Ruotsista! 😍🎄💃
HVS95tAbJ3I|14 t.|2.34.37|3 pv sitten|Podimo Suomi: True crime|3 Suomen kylmäävintä mysteeriä, joiden ratkaiseminen vei vuosia | True crime -maraton
KfZBjEs_NcI|358 t.|2.13|1 v sitten|Leffat / SF Studios|Kalevala: Kullervon tarina I Virallinen traileri (16.1.)'''
PIENI = {"IX1zicNRLmY", "WIPV1iwzrzg", "hDzor0VXy0M", "tIYCBxmnWXY"}                      # näillä ei ole isoa pikkukuvaa
D = {r.split("|", 1)[0]: r.split("|", 5) for r in VIDEOT.split("\n")}
# raatilainen: (laite puh/kone/tv, kieli, oman videon paikka, kilpailijat). Ihmisten kuvaukset ovat tiedostossa raati.js.
RAATI = {
 'maija': ('puh', 'fi', 3, 'osxzplQ5_Vs W2vaCpEnDYM EnkRLHaWchQ 99Jf7n5N-f8 ECis41K5VOQ c_RUgrYofnc EtTphEeklKY'),
 'kenji': ('puh', 'ja', 4, 'YNP7hi9GzZ8 pcsk9KOgLxk XAhHxn1eS10 tIYCBxmnWXY 0BZOl07czVI TOKvJmM8uMk gtq24qEkAco'),
 'daniel': ('puh', 'en', 3, 'V5Ar0dKnl6Y DYDs_Inzkz4 -Soatt7TMaA PvoAJIrq0fc lkxSFvySVQU -32-6FqGW2E JsCDpUdN6jw'),
 'lucia': ('kone', 'en', 5, 'bKafHwTV0HU AK__CEtRyQ0 pW5RUqODq44 39h7ZJbRcsw kP_3FNa3FT4 a1MbaxIdTQY xOXolSQcEb4'),
 'robert': ('tv', 'en', 4, 'jjhiTyF0MvY tRkuVSfhvGo fd16sNr9T2Q LqWHKjCiGRo jA2Y-lWHxKI se2Fn-y3B6A cTQ3Ko9ZKg8'),
 'helen': ('kone', 'en', 3, 'EcjvvBbZhn4 fE0RbPsC9uE HERuqBLAyEo hDzor0VXy0M IX1zicNRLmY RRS6dIgn_QI fRL447oDId4'),
 'tom': ('tv', 'en', 2, 'w7brpxPmvhU xOXolSQcEb4 GXnfBYPsAuE WIPV1iwzrzg B4EPW7JUMTM 07d2dXHYb94 LqWHKjCiGRo'),
 'amira': ('puh', 'en', 4, 'aiQC-8E_7lE d9glQ79ffXE UCPZzEbhNJw HJzZREoEBMo ofnCdC8P70g Fc7XWW_Ehb8 hShR6rCGsAA'),
 'viktor': ('puh', 'en', 2, '60YxSMN-Hxo IizUHzmcPGA QQwT9o2iINI WuSAQ0xtk7I FAFouzo3ZHQ PiwIdg3QnX4 fd16sNr9T2Q'),
 'aino': ('puh', 'fi', 4, 'KfZBjEs_NcI osxzplQ5_Vs ECis41K5VOQ Vhu0K5c3dvI d9glQ79ffXE UCPZzEbhNJw c_RUgrYofnc'),
 'hiroshi': ('puh', 'ja', 3, 'tIYCBxmnWXY EcjvvBbZhn4 0BZOl07czVI RRS6dIgn_QI YNP7hi9GzZ8 fRL447oDId4 XAhHxn1eS10'),
 'paolo': ('tv', 'en', 5, 'pW5RUqODq44 ofnCdC8P70g w7brpxPmvhU IX1zicNRLmY cTQ3Ko9ZKg8 B4EPW7JUMTM Fc7XWW_Ehb8'),
 'grace': ('puh', 'en', 2, 'aiQC-8E_7lE HJzZREoEBMo hShR6rCGsAA xOXolSQcEb4 07d2dXHYb94 d9glQ79ffXE UCPZzEbhNJw'),
 'linda': ('kone', 'en', 6, 'd9glQ79ffXE LqWHKjCiGRo GXnfBYPsAuE PiwIdg3QnX4 tRkuVSfhvGo fd16sNr9T2Q HERuqBLAyEo'),
 'erik': ('puh', 'en', 4, 'lkxSFvySVQU hShR6rCGsAA PiwIdg3QnX4 se2Fn-y3B6A cTQ3Ko9ZKg8 Fc7XWW_Ehb8 jjhiTyF0MvY'),
 'sanna': ('puh', 'fi', 5, 'Vhu0K5c3dvI aeuIULIpo4w v_UwWbC08xo HVS95tAbJ3I KfZBjEs_NcI osxzplQ5_Vs d9glQ79ffXE'),
 'jonas': ('puh', 'en', 5, 'V5Ar0dKnl6Y DYDs_Inzkz4 -Soatt7TMaA PvoAJIrq0fc lkxSFvySVQU xOXolSQcEb4 hShR6rCGsAA'),
 'emily': ('puh', 'en', 2, 'PvoAJIrq0fc DYDs_Inzkz4 V5Ar0dKnl6Y -32-6FqGW2E UCPZzEbhNJw JsCDpUdN6jw pW5RUqODq44'),
 'kasia': ('kone', 'en', 6, 'V5Ar0dKnl6Y -Soatt7TMaA PvoAJIrq0fc hShR6rCGsAA lkxSFvySVQU DYDs_Inzkz4 cTQ3Ko9ZKg8'),
 'ravi': ('puh', 'en', 4, 'V5Ar0dKnl6Y -32-6FqGW2E -Soatt7TMaA UCPZzEbhNJw PvoAJIrq0fc cTQ3Ko9ZKg8 pW5RUqODq44'),
 'ben': ('puh', 'en', 3, 'JsCDpUdN6jw V5Ar0dKnl6Y lkxSFvySVQU -Soatt7TMaA xOXolSQcEb4 PvoAJIrq0fc -32-6FqGW2E'),
}


def tiedot(k, i, kieli):
    if not LUVUT:
        return ""
    if kieli == "fi":
        return f"{k} katselukertaa · {i}"
    k = k.replace(",", ".").replace(" milj.", "M").replace(" t.", "K")
    a = re.match(r"(\d+) (pv|vk|kk|v|t) sitten", i)
    if kieli == "en":
        m = dict(pv="day", vk="week", kk="month", v="year", t="hour")
        return f"{k} views · " + (f"{a[1]} {m[a[2]]}{'s' if a[1] != '1' else ''} ago" if a else i)
    m = dict(pv="日前", vk="週間前", kk="か月前", v="年前", t="時間前")
    return f"{k} 回視聴 · {a[1]}{m[a[2]]}" if a else k


CSS = """@import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=block');
*{box-sizing:border-box;margin:0}body{background:#0f0f0f;color:#f1f1f1;font-family:Roboto,'Yu Gothic UI',Meiryo,Arial,sans-serif}
.k .kuva{position:relative;background:#222;aspect-ratio:16/9;overflow:hidden}.k img{width:100%;height:100%;object-fit:cover;display:block}
.d{position:absolute;right:6px;bottom:6px;background:rgba(0,0,0,.82);border-radius:4px;padding:1px 5px;font-weight:500}
.o{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-weight:500}.m{color:#aaa}
.av{border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;font-weight:700;width:36px;height:36px;font-size:16px}
.n{position:absolute;left:6px;top:6px;background:#fff;color:#000;font-weight:700;border-radius:50%;display:flex;align-items:center;justify-content:center;width:24px;height:24px;font-size:13px}"""
LAITE = {
    "puh": (""".w{display:flex;gap:22px;padding:14px;background:#000}.s{width:390px;height:985px;background:#0f0f0f;border-radius:26px;overflow:hidden;border:1px solid #333}.bar{height:46px;display:flex;align-items:center;padding:0 14px;font-weight:700;font-size:19px}.bar i{background:#f00;width:28px;height:20px;border-radius:5px;margin-right:5px}
.t{display:flex;gap:11px;padding:10px 12px 20px}.o{font-size:15.5px;line-height:21px;max-width:300px}.m{font-size:12.5px;line-height:18px;margin-top:2px;max-width:300px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.d{font-size:12px}""", 1242, 1014),
    "kone": (""".w{display:grid;grid-template-columns:repeat(4,1fr);gap:30px 16px;padding:18px 24px;width:1500px}.kuva{border-radius:12px}.t{display:flex;gap:12px;padding:12px 0 0}.o{font-size:16px;line-height:22px}.m{font-size:13.5px;line-height:19px;margin-top:4px}.d{font-size:12px}""", 1500, 690),
    "tv": (""".w{display:grid;grid-template-columns:repeat(4,1fr);gap:40px 22px;padding:30px 36px;width:1720px}.kuva{border-radius:14px}.t{padding:14px 4px 0}.av{display:none}.o{font-size:21px;line-height:28px}.m{font-size:16px;line-height:23px;margin-top:5px}.d{font-size:15px}""", 1720, 840)}


def kortti(v, i, kieli, laite, kuva):
    k, katselut, kesto, ika, kanava, otsikko = v
    src = f"file:///{kuva}" if k == "OMA" else f"https://i.ytimg.com/vi/{k}/{'hqdefault' if k in PIENI else 'hq720'}.jpg"
    m = tiedot(katselut, ika, kieli)
    vari = ("#7a3", "#37a", "#a53", "#648", "#386", "#955", "#558", "#767")[i % 8]
    return (f'<div class="k"><div class="kuva"><img src="{src}"><span class="n">{chr(65 + i)}</span><span class="d">{kesto.replace(".", ":")}</span></div><div class="t"><div class="av" style="background:{vari}">{html.escape(kanava[0])}</div>'
            f'<div><div class="o">{html.escape(otsikko)}</div><div class="m">{html.escape(kanava)}{(" · " if laite == "puh" else "<br>") + html.escape(m) if m else ""}</div></div></div></div>')


def kuvaa(tyo):
    kuka, nimi, pak, n = tyo
    laite, kieli, paikka, ids = RAATI[kuka]
    L = [D[i] for i in ids.split()]
    L.insert(paikka - 1, ["OMA", pak.get("katselut", "12"), pak.get("kesto", "13.56"), pak.get("ika", "6 t sitten"), "Niko Kilpi", pak.get(kieli) or pak["en"]])
    C = [kortti(v, i, kieli, laite, pak["kuva"]) for i, v in enumerate(L)]
    css, w, h = LAITE[laite]
    b = "".join(f'<div class="s"><div class="bar"><i></i>YouTube</div>{"".join(c)}</div>' for c in (C[:3], C[3:6], C[6:])) if laite == "puh" else "".join(C)
    p = f"{J}/syotteet/{nimi}/{kuka}"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p + ".html", "w", encoding="utf-8").write(f'<!doctype html><meta charset="utf-8"><style>{CSS}{css}</style><div class="w">{b}</div>')
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--allow-file-access-from-files", f"--user-data-dir={J}/chrome/{n}", f"--window-size={w},{h}", "--virtual-time-budget=6000",
                    "--run-all-compositor-stages-before-draw", f"--screenshot={p}.png", f"file:///{p}.html"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    return os.path.exists(p + ".png")


def syote(paketit, ketka):
    T = [(k, n, p) for n, p in paketit.items() for k in ketka]
    with ThreadPoolExecutor(6) as e:
        ok = list(e.map(kuvaa, [(*t, i) for i, t in enumerate(T)]))
    shutil.rmtree(f"{J}/chrome", ignore_errors=True)
    print(sum(ok), "/", len(ok))


def tulos(tiedosto):
    r = json.load(open(tiedosto, encoding="utf-8"))
    r = r.get("result", r) if isinstance(r, dict) else r
    r = json.loads(r) if isinstance(r, str) else r
    if r and "shorts" in r[0]:
        L = {}
        for x in r:
            for s in x["shorts"]:
                L.setdefault(x["order"][s["number"] - 1], []).append((x["k"], s["leaves_at"], s["open_film"], s["why"], s.get("what_was_it_about", ""), s.get("want_to_know", ""), s.get("weakest", "")))
        for n, q in sorted(L.items(), key=lambda a: -sum(b[1] > 2 for b in a[1]) / len(a[1])):
            print(f"== {n}: yli 2 s {sum(b[1] > 2 for b in q)}/{len(q)}, loppuun {sum(b[1] >= 90 for b in q)}, avaisi elokuvan {sum(b[2] for b in q)}")
            print("\n".join(f"   {b[0]:8s}{b[1]:5.1f}{' AVAA' if b[2] else ''}  KERTOI: {b[4]} | HALUAA TIETÄÄ: {b[5]} | {b[3]} | HEIKOIN: {b[6]}" for b in q))
        return
    for p in dict.fromkeys(x["pack"] for x in r):
        q = [(x, chr(64 + RAATI[x["k"]][2])) for x in r if x["pack"] == p and "first" in x]
        o = [next(y for y in x["reactions"] if y["letter"] == k) for x, k in q]
        print(f"== {p}: ensimmäinen {sum(x['first'] == k for x, k in q)}, klikkaa {sum(k in (x['first'], x['second']) for x, k in q)}/{len(q)}, ehkä myöhemmin {sum(y['verdict'] == 'maybe later' for y in o)}")
        print("\n".join(f"   {'1' if x['first'] == k else '2' if x['second'] == k else '-'} {x['k']:8s} {y['i_think_it_is']} || {y['gut']}" for (x, k), y in zip(q, o)))


def liuska(video, n=None):
    """Valmiista videosta liuska: ensimmäinen rivi = ensimmäiset 3,3 s, sitten kuva noin 1,1 s välein loppuun asti, jotta jokainen teksti näkyy."""
    import cv2
    import numpy as np
    n = n or os.path.splitext(os.path.basename(video))[0]
    W, H = 200, 356
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    F = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
    fps = 24
    kesto = len(F) / fps
    ajat = [0, .4, .8, 1.2, 1.7, 2.2, 2.7, 3.3]
    m = max(8, int(np.ceil((kesto - 3.4) / 1.1 / 8)) * 8)
    ajat += list(np.linspace(3.3, kesto - .08, m + 1)[1:])
    I = []
    for t in ajat:
        y = F[min(int(t * fps), len(F) - 1)].copy()
        cv2.putText(y, f"{t:.1f}s", (5, 17), 0, .52, (0, 0, 0), 4)
        cv2.putText(y, f"{t:.1f}s", (5, 17), 0, .52, (255, 255, 255), 1, cv2.LINE_AA)
        I.append(cv2.copyMakeBorder(y, 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=(18, 18, 18)))
    os.makedirs(f"{J}/liuskat", exist_ok=True)
    cv2.imwrite(f"{J}/liuskat/{n}.jpg", cv2.vconcat([cv2.hconcat(I[q:q + 8]) for q in range(0, len(I), 8)]), [1, 88])
    print(n, f"{kesto:.1f} s, {len(I)} kuvaa")


if __name__ == "__main__":
    if sys.argv[1] == "syote":
        syote(json.load(open(sys.argv[2], encoding="utf-8")), sys.argv[3].split(","))
    elif sys.argv[1] == "tulos":
        tulos(sys.argv[2])
    else:
        for v in sys.argv[2:]:
            liuska(*v.split("=")[::-1])
