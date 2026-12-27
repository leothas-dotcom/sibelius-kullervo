"""Piirretty liike: tallenteesta otetaan avainhetket, ja jokainen piirros pysyy paikallaan niin kuin Disneyn läpipiirretyssä animaatiossa. Välejä ei lasketa."""
import numpy as np


def pida(S, lyhin=2, pisin=6, kynnys=.05):
    """S = liikkeen mitta ruuduittain (n, k). Palauttaa indeksin: mikä ruutu on piirrettynä ruudussa i. Uusi piirros, kun asento on muuttunut kynnyksen verran tai edellinen on ollut esillä pisimmän ajan (ruutuja 24/s)."""
    S = np.asarray(S, float).reshape(len(S), -1); idx = np.zeros(len(S), int); a = 0
    for i in range(1, len(S)):
        if i % 2 == 0 and i - a >= lyhin and (np.abs(S[i] - S[a]).max() > kynnys or i - a >= pisin): a = i
        idx[i] = a
    return idx


def pida_esitys(e, pisin=6, kynnys=.035):
    """liike.Esitys piirroksiksi: mittana nivelten paikat metreinä. Palauttaa saman esityksen ja indeksin."""
    P = e.P(); S = np.concatenate([P[l] for l in ("head", "wrist.L", "wrist.R", "lowerarm01.L", "lowerarm01.R", "foot.L", "foot.R", "root") if l in P], 1); i = pida(S, 2, pisin, kynnys)
    e.G = {l: g[i] for l, g in e.G.items()}; e.L = e.L[i]; return e, i
