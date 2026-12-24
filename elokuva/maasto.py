"""Kolin ja Pielisen oikea maasto (Maanmittauslaitos, korkeusmalli 10 m, CC BY 4.0) -> build/elokuva/maasto/koli.npz.
Koordinaatisto: origo jäällä Kolin edessä; +y osoittaa Kolille (länteen), +x pohjoiseen; z = 0 on järven pinta. Ajetaan projektin Pythonilla."""
from pathlib import Path
import numpy as np
from PIL import Image
D = Path(__file__).resolve().parent.parent / "build" / "elokuva" / "maasto"
E0, N0 = 643750.0, 6999190.0                       # katselupaikka jäällä (ETRS-TM35FIN)
LEHDET = {"P5324": (620000, 6990000), "P5342": (644000, 6990000), "P5413": (620000, 7002000), "P5431": (644000, 7002000)}
def lue():
    H = np.zeros((2400, 4800), np.float32)         # rivi 0 = pohjoisreuna N 7014000, sarake 0 = E 620000
    for n, (e, k) in LEHDET.items():
        a = np.asarray(Image.open(D / f"{n}.tif"))
        r, c = (7014000 - (k + 12000)) // 10, (e - 620000) // 10
        H[r:r + 1200, c:c + 2400] = a
    return H
def tee():
    H = lue()
    c0, r0 = int((E0 - 620000) / 10), int((7014000 - N0) / 10)
    v = H[r0 - 60:r0 + 60, c0 - 60:c0 + 60]
    taso = float(np.median(v))
    print("järven pinta", taso, "origo", H[r0, c0], "Koli max", H[r0 - 200:r0 + 200, c0 - 300:c0 - 100].max(), "huipun paikka", np.unravel_index(H[r0 - 100:r0 + 100, c0 - 300:c0 - 100].argmax(), (200, 200)))
    Z = H - taso
    # karttalehtien vedenkorkeus eroaa hieman: järvi = tasainen ja lähellä jommankumman lehden pintaa
    g = np.hypot(*np.gradient(Z))
    jarvi = (np.abs(Z) < 1.1) & (g < .035)
    from scipy.ndimage import binary_opening, distance_transform_edt, label
    from scipy.ndimage import binary_closing
    l, n = label(binary_opening(binary_closing(jarvi, iterations=2), iterations=2))
    jarvi = l == l[r0, c0]
    ranta = distance_transform_edt(~jarvi).astype(np.float32) * 10
    # y = länteen, x = pohjoiseen
    R = 1250
    ri, ci = slice(r0 - 1100, r0 + 940), slice(max(0, c0 - 2000), c0 + 700)
    z, j, d = Z[ri, ci], jarvi[ri, ci], ranta[ri, ci]
    x = (7014000 - 5 - 10 * np.arange(H.shape[0])[ri]) - N0
    y = E0 - (620000 + 5 + 10 * np.arange(H.shape[1])[ci])
    np.savez_compressed(D / "koli.npz", z=z.astype(np.float32), jarvi=j, ranta=d.astype(np.float32), x=x.astype(np.float32), y=y.astype(np.float32), taso=taso)
    gx, gy = np.gradient(z)
    s = np.clip(.55 + (gx - gy) * .10, 0, 1) * 200
    im = np.stack([np.where(j, 40, s), np.where(j, 70, s), np.where(j, 130, s)], -1).astype(np.uint8)
    im[abs(x).argmin() - 6:abs(x).argmin() + 6, abs(y).argmin() - 6:abs(y).argmin() + 6] = [255, 60, 0]
    Image.fromarray(im).resize((im.shape[1] // 2, im.shape[0] // 2)).save(D / "kartta.png")
    print("ruudukko", z.shape, "x", x.min(), x.max(), "y", y.min(), y.max(), "järveä", j.mean())
def lappi():
    """Kilpisjärvi ja Saana -> maasto/lappi/korkeus.npy (rivi 0 = N 7686000, sarake 0 = E 236000). Lehdet: mirrors.nic.funet.fi/index/geodata/mml/dem10m/2019/W3.
    Norjan ja Ruotsin puoli puuttuu aineistosta: reunan korkeus jatkuu sinne ja muuttuu pehmeiksi tuntureiksi."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    H = np.full((2400, 4800), np.nan, np.float32)
    for n, (e, k) in {"W3324": (236000, 7662000), "W3413": (236000, 7674000), "W3342": (260000, 7662000), "W3431": (260000, 7674000)}.items():
        a = np.asarray(Image.open(D / "lappi" / f"{n}.tif")).astype(np.float32)
        r, c = (7686000 - (k + 12000)) // 10, (e - 236000) // 10
        H[r:r + 1200, c:c + 2400] = np.where(a < -100, np.nan, a)
    n = np.isnan(H)
    d, i = distance_transform_edt(n, return_indices=True)
    F, r = H[tuple(i)], np.random.default_rng(3)
    k = sum(gaussian_filter(r.standard_normal(H.shape), s) * s * a for s, a in ((90, 260), (40, 110), (16, 40)))
    w = np.clip(d / 60, 0, 1)
    F = np.where(n, F * (1 - w) + w * (np.clip(gaussian_filter(F, 40), 480, 900) + k), F).astype(np.float32)
    np.save(D / "lappi" / "korkeus.npy", F)
    print("lappi", F.shape, F.min(), F.max())
def harju():
    """Punkaharju -> maasto/harju.npz. Lehdet: funet .../dem10m/2019/M5/M54/M5423, M5424 ja N5/N53/N5313. Origo harjutiellä E 625400, N 6850200; +x itään, +y pohjoiseen; z = 0 on järven pinta (Puruvesi ja Pihlajavesi, 76,3 m)."""
    H = np.zeros((3600, 2400), np.float32)          # rivi 0 = N 6870000, sarake 0 = E 620000
    for n, (e, k) in {"M5423": (620000, 6834000), "M5424": (620000, 6846000), "N5313": (620000, 6858000)}.items():
        r = (6870000 - (k + 12000)) // 10
        H[r:r + 1200] = np.asarray(Image.open(D / "harju" / f"{n}.tif")).astype(np.float32)
    g = np.hypot(*np.gradient(H))
    from scipy.ndimage import binary_opening
    j = binary_opening((np.abs(H - 76.35) < .35) & (g < .05), iterations=2)
    r0, c0 = (6870000 - 6850200) // 10, (625400 - 620000) // 10
    r, c = slice(r0 - 700, r0 + 701), slice(c0 - 540, c0 + 701)
    z, j = (H - 76.3)[r, c][::-1].T, j[r, c][::-1].T                        # [x, y]
    x, y = 10.0 * np.arange(-540, 701), 10.0 * np.arange(-700, 701)
    np.savez_compressed(D / "harju.npz", z=np.where(j, 0, z).astype(np.float32), jarvi=j, x=x.astype(np.float32), y=y.astype(np.float32))
    print("harju", z.shape, "korkein", z.max(), "vettä", j.mean().round(2), "origo", z[540, 700])
if __name__ == "__main__":
    import sys
    lappi() if "lappi" in sys.argv else harju() if "harju" in sys.argv else tee()
