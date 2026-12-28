"""Kahdeksanvuotiaan mitat: sama rekisteröinti Blenderille ja kasvosiirrolle. Kasvot (28.12.2026): lepokasvon korjaus tiedostosta poika8_kasvot.npz (kasvot.py lepo tekee sen), vain pää muuttuu, kaula ja vartalo pysyvät."""
import pathlib

import numpy as np

import keho as K

NIMI, KASVOT = "poika8", pathlib.Path(__file__).with_name("poika8_kasvot.npz")
K.MUODOT[NIMI] = {"caucasian-male-child": .95, "caucasian-male-young": .05, "universal-male-child-averagemuscle-minweight": .85, "universal-male-child-averagemuscle-averageweight": .10, "universal-male-young-averagemuscle-minweight": .05}


def _kasvoilla(vanha):
    def lue_keho(muoto="aikuinen"):
        d = vanha(muoto)
        if muoto != NIMI or "kasvot" in d or not KASVOT.exists(): return d
        q = np.load(KASVOT); v = d["v"].copy(); v[q["i"]] += q["d"]; return dict(d, v=v, kasvot=True)
    lue_keho.pohja = vanha; return lue_keho


if not hasattr(K.lue_keho, "pohja"): K.lue_keho = _kasvoilla(K.lue_keho)
