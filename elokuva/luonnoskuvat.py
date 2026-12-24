"""luonnoskuvat.py moduuli: tekee jokaisesta otoksesta kuvat 1,7 s välein kansioon build/elokuva/kuvat/<moduuli>. Skripti tulostaa jonot, jotka luonnoskuvat.sh ajaa."""
import json, math, sys
from pathlib import Path
m, osia, mitta = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 1.7
D = Path("build/elokuva/kuvat") / m
L = json.load(open(D / "otokset.json"))
J = [[0, []] for _ in range(osia)]
for n, a, b in sorted(L, key=lambda q: q[1] - q[2]):
    k = min(9, max(2, math.ceil((b - a) / mitta)))
    q = [f"{(i + .5) / k:.2f}" for i in range(k)]
    q = [x for x in q if not list(D.glob(f"osa*/{n}_{int(float(x) * 100):02d}.jpg"))]
    if q:
        j = min(J, key=lambda x: x[0]); j[0] += 8 + 3 * len(q); j[1].append(f"{n}@{':'.join(q)}")
print("\n".join(",".join(j[1]) for j in J if j[1]))
