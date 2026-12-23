# Pilvimoottori: koko elokuva ilman näytönohjainta

Piirtää I osan (12:54) noin 0,3–0,5 sekunnissa ruutua kohti kahdella ytimellä. Samat aineistot kuin Blender-versiossa: `build/elokuva/keho`, `liike`, `vaate`, `maasto/koli.npz`, `build/kullervo1`.

- `m.c` piirtää: taivas, Koli, metsä, jää, hahmo, valoparvet, linnut, jälkikäsittely.
- `h.py` hahmo (MakeHuman + CMU-liike), `w.py` maailma, `s.py` kalusto ja **orkesteri maisemassa**.
- `f1.py` esittely, `f2.py` kehittely, `f3.py` kertaus ja kooda: jokainen otos alkaa kuunteluoppaan ankkurista.
- **Vetovastuu on Blender-istunnolla** (Niko 23.12. klo 20). Kaari on `docs/VISIO.md`:ssä; tämä moottori jää varalle ja ideoiden lähteeksi.
- **`alku_v5.mp4` alkaa 3,5 sekunnin hiljaisuudella:** musiikin aika 0:00 on videon kohdassa 0:03,5. Polkaisut ja iskut ovat `annotations/iskut_kullervo1.json`:ssa.
- **`alku_v4.mp4` (Blender, 0:00–1:06, 1920×1080) sisältää jo musiikin valot** (`elokuva/soi.py`). Sille ei ajeta `alkuvalo.py`:tä, muuten valot tulevat kahteen kertaan.
- `alkuvalo.py`, `alku_aja.py`: Blenderillä tehty alku (0:00–1:01) saa musiikin mukaan elävät valot.
- `pk.py kuva.jpg 61.3 104.3`: koekuvat näistä hetkistä. `ohj.py aja`: koko renderi osiin.

## Orkesteri maisemassa (`s.py`, `orkesteri`)
Kuka soittaa, luetaan suoraan oppaan taulukosta (`kuka soittaa`), voima ja aksentit äänestä.

| Ryhmä | Näkyy näin |
|---|---|
| jouset | syaanit valosuonet jäässä, kultaiset korkeuskäyrät rinteillä |
| puupuhaltimet | pienet valot puiden latvoissa |
| käyrätorvet | kultainen rengas pojasta ulospäin |
| vasket | punainen hehku horisontin takaa |
| patarummut, iskut | paineaalto jäätä pitkin |
| pizzicato | yksittäiset kipinät |
| paisutus / aksentti | koko kuvan valo kasvaa / lyö |

Polut (`/home/claude/...`) ovat pilvi-istunnon omat; muuta ne, jos ajat muualla.
