"""Yhden heiton ajoitus musiikkiin. Kaikki ajat mitatusta datasta (otokset1): toinen viisikko, pitkä ääni 5,6 s ja viisi lyöntiä 6,6-7,2 s."""
import math

import otokset1 as O

PITKA, LYONNIT = O.VIISIKOT[1]; T0, T1 = 4.5, 10.0
LIIKE, IRTI_LIIKE = "111_33", 6.72                                                       # tallenteen heitto; hetki, jolloin käsi on nopein eli kivi irtoaa
IRTI = LYONNIT[0] - .335; SIIRTO = IRTI_LIIKE - IRTI                                      # liike kulkee omaa vauhtiaan
SUUNTA, PAIKKA = math.radians(143), (-.32, .15)                                         # heittosuunta järvelle oikealle; jalkojen paikka
KIVI = math.radians(157); U = (math.sin(KIVI), -math.cos(KIVI));                    # kivi lähtee vähän enemmän järvelle päin, jotta koko lento mahtuu tauluun
MATKAT = (5.2, 7.5, 9.6, 11.4, 12.9)
KAMERA = ((.10, -4.10, 1.22), (.46, .59, .70), 41)


def pomput(irti): return [(t, irti[0] + U[0] * m, irti[1] + U[1] * m) for t, m in zip(LYONNIT, MATKAT)]
