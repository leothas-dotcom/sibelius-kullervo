"""Pitääkö README:n tiedostoluettelo paikkansa: .venv/Scripts/python.exe osa2/hakemisto.py   (cuet.py ajaa tämän aina)
Kertoo tiedostot, joita ei ole luettelossa, rivit, joiden tiedostoa ei ole, ja viittaukset dokumentteihin, joita ei enää ole. Kansio luettelossa ("vanhat/") kattaa kaiken sisältönsä."""
import re
import sys
from pathlib import Path

OSA2 = Path(__file__).resolve().parent; J = OSA2.parent
ELAVAT = {"README.md", "KASIKIRJOITUS.md", "KUVA.md"}                                      # vain näihin kirjoitetaan käsin; tutkimus/ on tausta ja kuunteluopas.md syntyy koneella
LUETAAN = [J / "CLAUDE.md", J / "docs/NIKO.md"]


def tarkista():
    s = (OSA2 / "README.md").read_text(encoding="utf8"); s = s[s.index("## Kaikki tiedostot"):]; s = s[:s.find("\n## ", 5)]; V = []
    L = {m for r in s.split("\n") if r.startswith("|") for m in re.findall(r"`([\w./-]+(?:\.\w+|/))`", r.split("|")[1])}; kansiot = tuple(x for x in L if x.endswith("/"))
    F = {p.relative_to(OSA2).as_posix() for p in OSA2.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    V += [f"ei luettelossa: {f}" for f in sorted(F - L) if not f.startswith(kansiot)] + [f"luettelossa, mutta puuttuu: {x}" for x in sorted(L) if not (OSA2 / x).exists()]
    V += [f"ylimääräinen dokumentti: {f} (sisältö kuuluu johonkin näistä: {', '.join(sorted(ELAVAT))})" for f in sorted(F) if f.endswith(".md") and f not in ELAVAT and f != "musiikki/kuunteluopas.md" and not f.startswith(("tutkimus/", "vanhat/"))]
    nimet = {p.name for p in J.rglob("*.md") if ".git" not in p.parts and "node_modules" not in p.parts and ".venv" not in p.parts} if not (J / "build").exists() else {p.name for q in (OSA2, J / "docs", J / "analysis", J / "pilvi", J / "build/osa2") if q.exists() for p in q.rglob("*.md")} | {"CLAUDE.md", "MEMORY.md"}
    elossa = {Path(f).name for f in F if not f.startswith("vanhat/")}; vanhat = {Path(f).name for f in F if f.startswith("vanhat/")} - elossa
    for p in [OSA2 / f for f in sorted(F) if f.endswith((".md", ".py", ".json", ".sh")) and not f.startswith("vanhat/")] + LUETAAN:
        for m in sorted(set(re.findall(r"([\w-]+\.md)\b", p.read_text(encoding="utf8")))):
            if m in vanhat or m not in nimet: V.append(f"{p.relative_to(J).as_posix()} viittaa tiedostoon {m}, joka {'on vanhoissa' if m in vanhat else 'puuttuu'}")
    print(f"osa2: {len(F)} tiedostoa, {len(V)} korjattavaa"); [print(" -", v) for v in V]; return not V


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); sys.exit(0 if tarkista() else 1)
