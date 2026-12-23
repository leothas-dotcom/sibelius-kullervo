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
if __name__ == "__main__":
    tee()
