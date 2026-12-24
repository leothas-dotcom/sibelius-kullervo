"""puuttuu.py kansio osia: mitkä otokset ovat kesken, jaettuna tasan rinnakkaisille Blendereille (yksi rivi = yksi jono)."""
import json, sys
from pathlib import Path
D, osia = Path(sys.argv[1]), int(sys.argv[2])
def ehja(f):
    with open(f, "rb") as q:
        q.seek(-2, 2)
        return q.read() == b"\xff\xd9"
t = []
for n, a, b in json.load(open(D / "otokset.json")):
    p = round((b - a) * 24) - (sum(ehja(f) for f in (D / n).glob("[0-9]*.jpg")) if (D / n).exists() else 0)
    if p > 0:
        t.append((p, n))
J = [[0, []] for _ in range(osia)]
for p, n in sorted(t, reverse=True):
    j = min(J); j[0] += p + 5; j[1].append(n)
print(sum(p for p, _ in t), "ruutua puuttuu", file=sys.stderr)
print("\n".join(",".join(j[1]) for j in J if j[1]))
