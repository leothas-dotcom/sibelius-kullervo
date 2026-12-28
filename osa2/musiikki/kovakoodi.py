r"""Koodissa ei ole yhtään musiikin aikaa: kaikki haetaan cueista (Niko 23.12. ja 28.12.2026). Tämä tarkistaa sen, ja vaihtaa luvut cueiksi.
  .venv\Scripts\python.exe osa2\musiikki\kovakoodi.py            luettelee jokaisen kovakoodatun ajan (poistumiskoodi 1, jos niitä on); cuet.py ajaa tämän aina
  .venv\Scripts\python.exe osa2\musiikki\kovakoodi.py vaihda     kirjoittaa niiden tilalle cue("nimi"), cue("nimi", n=3) tai cue("nimi", .35)
Aika tunnistetaan paikasta, ei koosta: otoksen kentät (t, ajat, alku, katso, ajo, ...), nimetyt aikaluettelot (AJAT) ja vertailut muuttujaan t. Siirto cuesta (.35) on liikkeen omaa kestoa ja sallittu; musiikin hetki ei ole."""
import ast
import re
import sys
from pathlib import Path

D = Path(__file__).resolve().parent; OSA2 = D.parent; sys.path.insert(0, str(D))
TIEDOSTOT = [f for f in sorted(OSA2.rglob("*.py")) if not {"hylatyt", "kohtaus3", "naytteet", "tutkimus", "__pycache__", "musiikki"} & set(f.parts)] + [D / "opas.py"]
KAIKKI, YKSI, EKA, KAKSI = {"t", "kaarre", "vaihto"}, {"nakyy", "alku", "jatko"}, {"katso", "hengitys", "reitti", "ajo", "ilme", "kierto", "heijaste"}, {"alusta"}
# muut nimetyt aikaluettelot: tiedosto -> nimi -> missä luvut ovat ("kaikki", "eka" = jokaisen rivin ensimmäinen, "t" = vain dict(t=...))
AJAT = {"HUUDOT": "kaikki", "TYONNOT": "kaikki", "RYOPYT": "kaikki", "KVINTOLIT": "kaikki", "NAPPAYKSET": "kaikki", "VASTAUKSET": "kaikki", "KUMAHDUKSET": "kaikki", "PUOLISAVEL": "kaikki", "POTKUT": "kaikki", "PILVI": "kaikki", "TUULET": "t", "PUUSKA_REUNASSA": "t", "NIMI_AIKA": "kaikki", "AALLOT": "kaikki", "SAAPUU": "eka", "KULKU": "eka", "KAARTO": "eka", "KUROTUS": "eka", "KATSE": "eka", "LINNUT": "eka", "LOITSU": "eka", "VAIHTO": "kaikki", "ALKU": "kaikki", "AIKA": "kaikki", "T0": "kaikki", "T1": "kaikki", "JAKSOT": "kaksi"}
AINA = 1e3                                                                                # "loppuun asti": ei musiikin hetki


def luku(x):
    if isinstance(x, ast.UnaryOp) and isinstance(x.op, ast.USub) and luku(x.operand) is not None: return -luku(x.operand)
    return float(x.value) if isinstance(x, ast.Constant) and isinstance(x.value, (int, float)) and not isinstance(x.value, bool) else None


def poimi(puu):
    """Kaikki aikapaikoissa olevat luvut: [(solmu, laji)], laji "leikkaus" (otoksen alku ja loppu) tai "hetki"."""
    R = []
    def ota(x, laji="hetki"):
        if x is None: return
        if luku(x) is not None: R.append((x, laji))
        elif isinstance(x, ast.BinOp): [ota(q, laji) for q in (x.left, x.right) if abs(luku(q) or 9) > 2]      # pieni siirto (- .01) ei ole hetki
        elif isinstance(x, (ast.Tuple, ast.List)): [ota(e, laji) for e in x.elts]
        elif isinstance(x, ast.IfExp): ota(x.body, laji); ota(x.orelse, laji)
    def rivit(x, k=1):                                                                    # [(aika, ...), ...], [[(aika, ...)]] tai {..: [(aika, ...)]}
        if isinstance(x, ast.Dict): [rivit(v, k) for v in x.values]
        elif isinstance(x, ast.BinOp): rivit(x.left, k); rivit(x.right, k)
        elif isinstance(x, (ast.List, ast.Tuple)) and x.elts:
            if isinstance(x, ast.Tuple) and not isinstance(x.elts[0], (ast.List, ast.Tuple, ast.Dict)):
                lista = next((e for e in x.elts if isinstance(e, ast.List)), None)
                if lista is not None and len(x.elts) == 2 and not any(isinstance(e, ast.Constant) and e.value is None for e in x.elts): rivit(lista, k); return      # (siemen, [(aika, ...)])
                [ota(e) for e in x.elts[:k]]
            else: [rivit(e, k) for e in x.elts]
    def ajat(x):
        if isinstance(x, ast.Tuple) and x.elts and isinstance(x.elts[0], ast.Constant) and x.elts[0].value == "seisoo": ota(x.elts[3]); return
        if isinstance(x, (ast.List, ast.Tuple)):
            for e in x.elts:
                if isinstance(e, ast.Tuple): ota(e.elts[0]); isinstance(e.elts[1], ast.BinOp) and ota(e.elts[1])      # (musiikki, IRTI + musiikki - _h)
                elif not isinstance(e, ast.Starred): ota(e)
    def otos(c):
        for k in c.keywords:
            v = k.value
            if k.arg in KAIKKI: ota(v, "leikkaus" if k.arg == "t" else "hetki")
            elif k.arg in YKSI: ota(v, "leikkaus" if k.arg == "nakyy" else "hetki")
            elif k.arg in ("irti", "maassa"): ota(v)
            elif k.arg in EKA: rivit(v)
            elif k.arg in KAKSI: rivit(v, 2)
            elif k.arg == "ruudut": [R.append((e, "hetki")) for r in getattr(v, "elts", []) for e in r.elts[:2] if luku(e)]
            elif k.arg == "mita" and isinstance(v, ast.Constant) and re.search(r"\b\d{2,3},\d{1,2}\b|\b\d{1,2}:\d\d\b", v.value): R.append((v, "teksti"))
            elif k.arg == "ankkuri": ota(v.elts[0] if isinstance(v, ast.Tuple) else v)
            elif k.arg == "ajat": ajat(v)
            elif k.arg == "koivu" and isinstance(v, ast.Tuple): rivit(v.elts[2])
            elif k.arg == "lento" and isinstance(v, ast.Tuple): ota(v.elts[0]); ota(v.elts[1])
            elif k.arg == "kasi" and isinstance(v, ast.Tuple): ajat(v.elts[2]); ota(v.elts[3])
            elif k.arg in ("liike", "palat"):
                if isinstance(v, ast.Tuple): len(v.elts) > 1 and ajat(v.elts[1])
                else: [otos(e) if isinstance(e, ast.Call) else len(e.elts) > 1 and ajat(e.elts[1]) for e in getattr(v, "elts", []) if isinstance(e, (ast.Call, ast.Tuple))]
    for x in ast.walk(puu):
        if isinstance(x, ast.Assign) and len(x.targets) == 1:
            n = x.targets[0]; nimi = n.id if isinstance(n, ast.Name) else n.value.id if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) else None
            if isinstance(n, ast.Tuple) and isinstance(x.value, ast.Tuple) and len(n.elts) == len(x.value.elts): [ota(v) for a, v in zip(n.elts, x.value.elts) if isinstance(a, ast.Name) and AJAT.get(a.id) == "kaikki" and luku(v) is not None]; continue
            if nimi == "OTOKSET": [otos(v) for v in (x.value.values if isinstance(x.value, ast.Dict) else [x.value]) if isinstance(v, ast.Call)]; continue
            w = AJAT.get(nimi)
            if w == "kaikki" and isinstance(x.value, ast.Call): [ota(k.value) for k in x.value.keywords]
            elif w == "kaikki": ota(x.value)
            elif w == "eka": rivit(x.value)
            elif w == "kaksi": rivit(x.value, 2)
            elif w == "t": [ota(k.value) for c in ([x.value] if isinstance(x.value, ast.Call) else x.value.elts) if isinstance(c, ast.Call) for k in c.keywords if k.arg == "t"]
        elif isinstance(x, ast.Compare) and isinstance(x.left, ast.Name) and x.left.id == "t": [ota(c) for c in x.comparators if (luku(c) or 0) > 3]
        elif isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id in ("S_", "_p") and x.args and any(isinstance(a, ast.Name) and a.id == "t" for a in x.args): [ota(a) for a in x.args if (luku(a) or 0) > 3]
        elif isinstance(x, ast.BinOp) and isinstance(x.op, ast.Sub) and isinstance(x.left, ast.Name) and x.left.id == "t" and (luku(x.right) or 0) > 2: ota(x.right)
    ulos = {}
    for x, l in R:
        v = 1 if l == "teksti" else luku(x)
        if abs(v) < AINA and v != 0: ulos[(x.lineno, x.col_offset)] = (x, l if ulos.get((x.lineno, x.col_offset), (0, ""))[1] != "leikkaus" else "leikkaus")
    return list(ulos.values())


def etsi():
    R = []
    for f in TIEDOSTOT:
        s = f.read_text(encoding="utf8"); r = s.split("\n")
        for x, l in poimi(ast.parse(s)): R.append((f, x, l, r[x.lineno - 1].strip()[:90]))
    return R


def ankkuri(t, laji):
    """Ajalle cue: täsmälleen sama hetki (leikkaukselle 0,045 s, muille 0,012 s) tai lähin edeltävä juonen hetki ja siirto siitä."""
    import cuet as C
    C_ = [(C.aika_cuelle(c), c["nimi"], None) for c in C.CUET]; L_ = [(z, c["nimi"], i + 1) for c in C.CUET for i, z in enumerate(C.E[c["tapahtuma"]].get("lyonnit", ()))]; o = {c["tapahtuma"] for c in C.CUET}
    E_ = [(C.hetki(x), x["id"], None) for x in C.E.values() if x["id"] not in o] + [(z, x["id"], i + 1) for x in C.E.values() if x["id"] not in o for i, z in enumerate(x.get("lyonnit", ()))]; raja = .045 if laji == "leikkaus" else .012
    for J in (C_, L_, E_):
        a = min(J, key=lambda q: abs(q[0] - t))
        if abs(a[0] - t) <= raja: return f'cue("{a[1]}"' + (f", n={a[2]}" if a[2] else "") + ")"
    e = [q for q in C_ + E_ if -7 < q[0] - t <= 0 and q[2] is None]; omat = [q for q in e if any(q[1] == c["nimi"] for c in C.CUET)]; a = max(omat or e, default=None, key=lambda q: q[0]) or min(C_, key=lambda q: abs(q[0] - t)); d = f"{t - a[0]:.3f}".rstrip("0").rstrip("."); d = d.replace("-0.", "-.") if d.startswith("-0.") else d[1:] if d.startswith("0.") else d; return f'cue("{a[1]}", {d})'


def vaihda():
    n = 0
    for f in TIEDOSTOT:
        s = f.read_text(encoding="utf8"); P = [q for q in poimi(ast.parse(s)) if q[1] != "teksti"]
        if not P: continue
        r = [q.encode("utf8") for q in s.split("\n")]                                     # ast antaa sarakkeet tavuina
        for x, l in sorted(P, key=lambda q: (-q[0].lineno, -q[0].col_offset)): i = x.lineno - 1; r[i] = r[i][:x.col_offset] + ankkuri(luku(x), l).encode("utf8") + r[i][x.end_col_offset:]; n += 1
        s = "\n".join(q.decode("utf8") for q in r); t = ast.parse(s)
        if "from cuet import" not in s:
            alku = next((q for q in t.body if not (isinstance(q, ast.Expr) and isinstance(getattr(q, "value", None), ast.Constant))), t.body[0]); r = s.split("\n"); taso = "" if f.parent == D else f'import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1] / "musiikki"))\n'; r.insert(alku.lineno - 1, taso + "from cuet import cue                                                                      # kaikki ajat musiikista: cuet.json ja tapahtumat.json"); s = "\n".join(r)
        ast.parse(s); f.write_text(s, encoding="utf8", newline="\n"); print(f.relative_to(OSA2), len(P))
    return n


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["vaihda"]: print("vaihdettu", vaihda()); sys.exit()
    R = etsi(); [print(f"{f.relative_to(OSA2)}:{x.lineno} {luku(x) if l != 'teksti' else 'kellonaika tekstissä'} | {rivi}") for f, x, l, rivi in R[:40]]; print(f"kovakoodattuja aikoja {len(R)}"); sys.exit(1 if R else 0)
