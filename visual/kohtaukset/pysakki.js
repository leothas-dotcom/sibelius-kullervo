// pysakki.js – Lasikuula, T1 pysäkki (kaikki T1-tilat ja siirtymät ulos/sisään kuuliin).
// RUNKO (tuottaja 17.12.2026): tyhjä tumma kuva, jotta ?aikajana=lasikuula latautuu. Rakentaja kirjoittaa sisällön
//   runs/stillit/brief.md:n korttien mukaan (saannot.md F, tyyliopas §2.3, luonnos 7.1). Export kortti: muut kohtaukset
//   piirtävät tämän maailman lasikuulan sisään: kortti.piirraKuvaan(ctx, t, 1920, 1080, S, { x, y, zoom, esine: true }).
import { teeKortti } from '../kortti.js';

export const kortti = teeKortti({
  id: 'pysakki', paletti: { tausta: '#0B1220' }, valo: { kohti: [-0.6, -0.8] },
  kamera: () => ({ x: 960, y: 540, zoom: 1, kehys: 0 }),
  piirra(K) { K.taso(3, (c) => { c.fillStyle = '#0B1220'; c.fillRect(-3000, -3000, 9000, 9000); }); },
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
