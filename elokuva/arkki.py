"""Kuva-arkki: arkki.py kansio|tiedostot ulos.jpg [sarakkeita] [leveys]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
k, ulos = Path(sys.argv[1]), sys.argv[2]
sar = int(sys.argv[3]) if len(sys.argv) > 3 else 4
lev = int(sys.argv[4]) if len(sys.argv) > 4 else 480
f = sorted(p for p in k.glob("*.png")) or sorted(k.glob("*.jpg"))
kk = [Image.open(p).convert("RGB") for p in f]
kor = int(lev * kk[0].height / kk[0].width)
A = Image.new("RGB", (sar * lev, -(-len(kk) // sar) * kor))
for i, (p, im) in enumerate(zip(f, kk)):
    im = im.resize((lev, kor), Image.LANCZOS)
    ImageDraw.Draw(im).text((6, 4), p.stem, fill=(255, 220, 120))
    A.paste(im, (i % sar * lev, i // sar * kor))
A.save(ulos, quality=90)
