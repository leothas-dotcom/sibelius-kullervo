"""Kohtauksen 1 paikat metreinä (y = järvelle päin, z ylös, vedenpinta z = 0). Kaikki moduulit lukevat ne täältä."""
HONKA = dict(x=-2.7, y=2.6)
POIKA = (.75, 4.1)                                                                      # jalkojen keskikohta; z = ranta.maa(x, y)
HEITTO = (10.75, 21.4)                                                                  # piste, jota kohti hän heittää: 30 astetta oikealle, jolloin heittokäsi näkyy ja renkaat erottuvat ketjuna
KAMERA_A = ((.55, -2.6, 2.75), (.75, 20.0, 4.0), 25)                                    # laaja ranta hänen takanaan
POMPUT = (5.2, 7.6, 9.8, 11.7, 13.3)                                                    # kiven viisi hyppyä, matka pojasta (m)
