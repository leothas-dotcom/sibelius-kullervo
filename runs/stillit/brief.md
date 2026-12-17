# Tehtävä koneen tuottajalle: viisi stilliä Nikolle (17.12.2026)

Niko 15.38: "pyydä sitten rakentajia generoimaan nuo stillit ja mä arvioin ne, että miltä ne näyttää." Niko 15.39: renderit tehdään tällä koneella sen omilla työkaluilla.

## Lue ensin
- `docs/kasikirjoitus.md` (versio 4): osa 1 (kässäri) ja osa 2 §0 ja §A (kuulien ja pysäkin suunnitelma: jokainen esine, mittakaava, valo, varjo, hile).
- `docs/visuaalinen_tyyli.md` (versio 5).
- `docs/saannot.md`.
- `docs/tuotanto.md` P78 kaikkine jatkoineen (Nikon sanat 17.12.).

## Mitä tehdään
Viisi stilliä, joissa häntä ei ole kuvassa. Ne näyttävät maailmat ennen kuin mitään animoidaan.

| still | otos kuvakäsikirjoituksessa | aika | mitä näkyy |
|---|---|---|---|
| 1 | K01-a | 3,0 s | alkuruutu: myymälän ikkuna sateessa, hyllyllä kolme kuulaa, teksti "JEAN SIBELIUS · KULLERVO OP. 7 · I" |
| 2 | K03-b | 33,0 s | kesäharjun yleiskuva kuulan sisällä |
| 3 | K05-c | 94,5 s | saunan yleiskuva kuulan sisällä, syysilta |
| 4 | K07-a | 164,0 s | tunturin yleiskuva kuulan sisällä, ruska |
| 5 | K08-d | 216,0 s | pysäkin paljastus: taivaalla lasin kaari ja särö, leijuva sade, horisontin lämmin hehku |

## Kooditiedostot
Tuottaja on lisännyt nämä `CLAUDE.md`:n karttaan:
- `visual/kuula.js`: yhteinen lasi, kaari, hile ja särö.
- `visual/kohtaukset/pysakki.js`
- `visual/kohtaukset/kuula_harju.js`
- `visual/kohtaukset/kuula_sauna.js`
- `visual/kohtaukset/kuula_tunturi.js`

Vanhoista kohtaustiedostoista (k01–k21, katu, tunturi, kortti_esine) ei kopioida maisemia (Niko 13.38: "pallot suunnitellaan uusiksi").

## Työtapa (saannot.md)
- Jokaisella rakentajalla on yksi tiedosto, ja kerrallaan työn alla on enintään kaksi.
- Tuottaja katsoo jokaisen stillin itse.
- Tuore kriitikko tarkistaa stillit kuvakäsikirjoituksen §A:ta ja tyylioppaan v5:tä vasten: valo ja varjo, mittakaava, ei läpinäkyviä rakenteita, ei aaltoja kiinteän läpi, ei tekstiä paitsi alkuruudussa.
- Kun kriitikon lista on tyhjä, stillit menevät Nikolle.

Still-komento (`docs/tyokalut.md`):
`node render\lukittu.mjs --data build/kullervo1 --page "visual/index.html?kohtaus=<id>" --stills <aika> --dir runs/stillit`

## Valmis
Viisi kuvaa kansiossa `runs/stillit/`, kriitikon tyhjä lista ja commit. Sen jälkeen Niko arvioi kuvat.
