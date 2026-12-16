// kyla3d.js – 3D-PILOTTI (Niko 16.12.2026, tuotanto P70–P72): K18:n alku oikeana 3D-maailmana Three.js:llä.
// Käyttö: visual/index.html?kohtaus=kyla3d ; vertailuväli 614,87 (pudotus_004) .. 641 (aksentti_A_051 + 4,8 s).
// Samat cuet ja sama nukke kuin k18.js (teeV = kävely, katse, ikkunoiden syttyminen; asento = rigin asento). Vain maailma on uusi:
// perspektiivikamera, yksi valonlähde (kuu) ja sen varjokartta, toon-sävytys (valosävy + varjosävy, tyyli §3.1), mittakaava metreinä.
// Kullervo on 2D-nukke kanvastekstuurina pystytasossa maailmassa: oikea koko (1,8 m), talot peittävät hänet oikein, hänen varjonsa
// lasketaan samasta kuusta kuin talojen.
//
// MUSIIKKI ENSIN (P72): jokainen cue saa yhden näkyvän, rauhallisen vastaanottajan maailmassa; mikään ei hytky tahdissa.
// ANKKURITAULUKKO (näkyvä asia | cue / kanava | aikavakio)
//   kuva alkaa (leikkaus kylään)                                  | pudotus_004 614,87                           | kova leikkaus
//   askeleet ja jalanjäljet lumessa                               | S.ev.iskut (k18 teeV: kontakti = isku)       | jälki syntyy kontaktissa 0,15 s
//   katse kortti <-> talot                                        | fraasi_alku_140.. (k18 asento)               | 0,7 s
//   ensimmäinen ikkuna syttyy (kaksi kynttilää)                   | aksentti_A_050 617,63 (katu.js aikataulu)     | 0,5 s
//   ikkunat syttyvät yksi kerrallaan lähirivissä                  | kooda_aihe_1:n voimakkaimmat aksentti_B (aikataulu) | 0,5 s
//   rinteen takarivin ikkunat syttyvät yksi kerrallaan           | aksentti_B 622..634 (loput B:t, yksi ikkuna/aksentti) | 0,8 s
//   ikkunoiden lämmin valo lumella kasvaa                         | cresc_aalto_050 617,2–629,1 (pehmeä)          | integraali
//   lumikuorma putoaa kuusen oksalta                              | pizz_ehdokas_023 621,08 ja _024 640,90       | painovoima
//   kuun valo himmenee hieman, kylä hiljenee                      | dim_aalto_042 629,1–636,0                    | pehmeä
//   kamera kääntyy näyttämään pimeän talon                        | harmonia_vaihto 634,18                        | 2,2 s smoothstep
//   pysähdys; lumi luisuu pimeän talon räystäältä                 | aksentti_A_051 636,25                         | painovoima 1,4 s
//   lumisateen tiheys (jouset = maa, tyyli §5)                    | soitin: jouset_arco (S.pehmea)                | nousu 1,5 s, lasku 3 s
//   ikkunoiden lämmön voimakkuus (vasket = valo)                  | soitin: muut_vasket (S.pehmea) + cresc_aalto_050 | nousu 0,8 s, lasku 2,5 s
//   tuuli lumisateessa                                            | orkesteri_aanekkyys (k18 V.lumiAika, S.voima) | inertia
import * as THREE from 'three';
import { teeV, asento as asento18 } from './k18.js';
import { hahmo as piirraHahmo } from './katu.js';
import { korttiKuvaKehoon } from './kortti_esine.js';
import { clamp, lerp, smooth, hash } from '../kortti.js';

export const id = 'kyla3d';
export const frag = `
uniform sampler2D uKyla;
vec3 kohtaus(vec2 p, vec2 uv){ vec4 c = kerrosTeksel(uKyla, pUv(p)); return c.rgb + hex(0x0F1838) * (1.0 - c.a); }`;
export function uniformit() { return {}; }

// ---------------- mittakaava: k18:n hahmotason pikselit -> metrit ----------------
const M = 1.8 / 184;                 // HAHMO.korkeus 184 px = 1,8 m
const Z_HAHMO = 0.6;                 // kävelykaista (kadun keskellä)

// ---------------- värit (paletti katu.js + korttien lämmin puutalo; ei punaista ennen K19:ää) ----------------
const C = {
  lumi: '#C9D5EA', lumiKatu: '#B3C0DA', jalki: '#8C9DC4',
  okra: '#C29A55', keltainen: '#CDAE66', ruskea: '#9A7B57', harmaa: '#9C9688', valkoinen: '#C8CCD4', sininen: '#7189B3',
  nurkka: '#E3E2DA', katto: '#2A3050', ovi: '#3B4466', lasiPimea: '#141D3A', lasiValo: '#F6C56E', liekki: '#FFF2C4',
  kuusi: '#1D3A3A', kuusiV: '#16302F', kirkko: '#D8DAE0', kirkkoKatto: '#3A4262',
  taivasYla: '#0C1433', taivasKeski: '#1B2B5C', taivasAla: '#4A6198', harju1: '#22335F', harju2: '#2C4170', harju3: '#3A5285',
  kuu: '#C9D8F0', ymparisto: '#3A4E8A', maa: '#16203F', lampo: '#FFB45A',
};

let R = null;   // Three-tila (luodaan kerran)

function toon(color, opts = {}) {
  return new THREE.MeshToonMaterial({ color: new THREE.Color(color), gradientMap: R.grad, ...opts });
}

// harjanne: kuusireunainen siluetti (kansallismaisema), litteä ja valaisematon kuten julisteessa
function harjanne(z, korkeus, vari, siemen) {
  const s = new THREE.Shape(); const W = 700, N = 260;
  s.moveTo(-W / 2, -20);
  for (let i = 0; i <= N; i++) {
    const x = -W / 2 + (W * i) / N, u = i / N;
    const runko = korkeus * (0.55 + 0.25 * Math.sin(u * 7.1 + siemen) + 0.2 * Math.sin(u * 17.3 + 2 * siemen));
    const piikki = (i % 2 === 0 ? 1 : 0) * korkeus * 0.06 * (0.5 + hash(siemen + i));
    s.lineTo(x, runko + piikki);
  }
  s.lineTo(W / 2, -20); s.closePath();
  const m = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: new THREE.Color(vari), fog: false }));
  m.position.set(0, 0, z); return m;
}

function maastoY(x, z) {   // katu tasainen, rinne nousee talojen takana (kylä mäellä kuten kortti 15)
  const rinne = z > 10 ? 0.16 * Math.pow(z - 10, 1.25) : 0;
  const valli = 0.22 * Math.exp(-((z + 1.6) ** 2) / 0.5) + 0.18 * Math.exp(-((z - 2.9) ** 2) / 0.4);   // aurattu lumivalli kadun reunoilla
  return rinne + valli + 0.12 * Math.sin(x * 0.21 + z * 0.13) * smooth(7, 13, z);
}

function talo(o) {
  // o: x, z, kierto (rad), w, d, h, katto (harjan korkeus), vari, ikkunat [{id, u}], ovi u (-0.5..0.5), portaat
  const g = new THREE.Group();
  const seina = new THREE.Mesh(new THREE.BoxGeometry(o.w, o.h, o.d), toon(o.vari));
  seina.position.y = o.h / 2; seina.castShadow = seina.receiveShadow = true; g.add(seina);
  // kivijalka
  const kivi = new THREE.Mesh(new THREE.BoxGeometry(o.w + 0.08, 0.35, o.d + 0.08), toon('#4A5070')); kivi.position.y = 0.17; kivi.receiveShadow = true; g.add(kivi);
  // nurkkalaudat
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const n = new THREE.Mesh(new THREE.BoxGeometry(0.14, o.h, 0.14), toon(C.nurkka)); n.position.set(sx * (o.w / 2), o.h / 2, sz * (o.d / 2)); n.castShadow = true; g.add(n);
  }
  // harjakatto: kolmioprofiili pursotettuna talon leveyden suuntaan; lumi päällä (paksu kerros), tumma räystään reuna
  const yli = 0.35, pr = new THREE.Shape();
  pr.moveTo(-o.d / 2 - yli, 0); pr.lineTo(0, o.katto); pr.lineTo(o.d / 2 + yli, 0); pr.lineTo(-o.d / 2 - yli, 0);
  const katto = new THREE.Mesh(new THREE.ExtrudeGeometry(pr, { depth: o.w + 2 * yli, bevelEnabled: false }), toon(C.katto));
  katto.rotation.y = Math.PI / 2; katto.position.set(-o.w / 2 - yli, o.h, 0); katto.castShadow = true; g.add(katto);
  const ls = new THREE.Shape(), lp = 0.16;
  ls.moveTo(-o.d / 2 - yli + 0.05, lp * 0.5); ls.lineTo(0, o.katto + lp); ls.lineTo(o.d / 2 + yli - 0.05, lp * 0.5); ls.lineTo(0, o.katto + 0.02); ls.closePath();
  const lumi = new THREE.Mesh(new THREE.ExtrudeGeometry(ls, { depth: o.w + 2 * yli - 0.1, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.06, bevelSegments: 2 }), toon(C.lumi));
  lumi.rotation.y = Math.PI / 2; lumi.position.set(-o.w / 2 - yli + 0.05, o.h + 0.02, 0); lumi.castShadow = true; lumi.receiveShadow = true; g.add(lumi);
  if (o.savupiippu !== false) {
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.2, 0.5), toon('#59607A')); p.position.set(o.w * 0.22, o.h + o.katto * 0.75, o.d * 0.1); p.castShadow = true; g.add(p);
    const pl = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.14, 0.62), toon(C.lumi)); pl.position.set(o.w * 0.22, o.h + o.katto * 0.75 + 0.62, o.d * 0.1); g.add(pl);
  }
  // ikkunat etuseinällä (kadun puoli = -z): karmi, lasi, kaksi kynttilää (vain palavissa)
  const ikk = [];
  for (const w of o.ikkunat || []) {
    const ig = new THREE.Group(); const IW = 0.9, IH = 1.25;
    const karmi = new THREE.Mesh(new THREE.BoxGeometry(IW + 0.22, IH + 0.22, 0.06), toon(C.nurkka)); ig.add(karmi);
    const lasiM = new THREE.MeshBasicMaterial({ color: new THREE.Color(C.lasiPimea), side: THREE.DoubleSide });
    const lasi = new THREE.Mesh(new THREE.PlaneGeometry(IW, IH), lasiM); lasi.position.z = -0.06; ig.add(lasi);
    const ristiM = toon(C.nurkka);
    const r1 = new THREE.Mesh(new THREE.BoxGeometry(0.06, IH, 0.04), ristiM); r1.position.z = -0.075; ig.add(r1);
    const r2 = new THREE.Mesh(new THREE.BoxGeometry(IW, 0.06, 0.04), ristiM); r2.position.set(0, 0.12, -0.075); ig.add(r2);
    const kynt = [];
    for (const kx of [-0.22, 0.22]) {
      const k = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.26, 10), new THREE.MeshBasicMaterial({ color: new THREE.Color('#F4EEE0') }));
      k.position.set(kx, -IH / 2 + 0.2, -0.1); ig.add(k);
      const f = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(C.liekki) }));
      f.scale.set(1, 1.9, 1); f.position.set(kx, -IH / 2 + 0.38, -0.1); ig.add(f); kynt.push(k, f);
    }
    ig.position.set(w.u * o.w, o.h * 0.52, -o.d / 2 - 0.02);
    const valo = new THREE.PointLight(new THREE.Color(C.lampo), 0, 9, 1.6); valo.position.set(w.u * o.w, o.h * 0.45, -o.d / 2 - 0.9);
    g.add(ig); g.add(valo);
    ikk.push({ id: w.id, lasiM, kynt, valo });
  }
  if (o.ovi !== undefined) {
    const ovi = new THREE.Mesh(new THREE.BoxGeometry(1.0, 2.05, 0.08), toon(C.ovi)); ovi.position.set(o.ovi * o.w, 0.35 + 1.03, -o.d / 2 - 0.03); g.add(ovi);
    const kar = new THREE.Mesh(new THREE.BoxGeometry(1.2, 2.2, 0.05), toon(C.nurkka)); kar.position.set(o.ovi * o.w, 0.35 + 1.08, -o.d / 2 - 0.01); g.add(kar);
    for (let i = 0; i < 3; i++) {   // kolme porrasta (koskematon lumi päällä)
      const p = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 0.38), toon(C.lumi)); p.position.set(o.ovi * o.w, 0.06 + i * 0.12, -o.d / 2 - 0.2 - 0.38 * (2 - i) - 0.1); p.castShadow = p.receiveShadow = true; g.add(p);
    }
  }
  g.position.set(o.x, maastoY(o.x, o.z), o.z); g.rotation.y = o.kierto || 0;
  return { g, ikk, o };
}

function kuusi(x, z, s, siemen) {
  const g = new THREE.Group(), tiers = 4;
  for (let i = 0; i < tiers; i++) {
    const r = s * (0.95 - i * 0.2), h = s * 1.1, y = s * (0.4 + i * 0.72);
    const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 9), toon(i % 2 ? C.kuusiV : C.kuusi)); c.position.y = y + h / 2; c.castShadow = true; c.receiveShadow = true; g.add(c);
    const l = new THREE.Mesh(new THREE.ConeGeometry(r * 0.78, h * 0.42, 9), toon(C.lumi)); l.position.y = y + h * 0.83; l.castShadow = true; g.add(l);
  }
  const runko = new THREE.Mesh(new THREE.CylinderGeometry(s * 0.08, s * 0.1, s * 0.6, 6), toon('#3A3040')); runko.position.y = s * 0.3; g.add(runko);
  g.position.set(x, maastoY(x, z), z); g.rotation.y = hash(siemen) * 6.28; return g;
}

function rakenna(S, V) {
  R = { grad: null };
  const gd = new Uint8Array([90, 90, 90, 255, 255, 255, 255, 255]);   // kaksi sävyä: varjo 35 %, valo 100 % (kova raja, tyyli §3.1)
  R.grad = new THREE.DataTexture(gd, 2, 1, THREE.RGBAFormat); R.grad.minFilter = R.grad.magFilter = THREE.NearestFilter; R.grad.needsUpdate = true;
  const sc = new THREE.Scene(); R.scene = sc;
  sc.fog = new THREE.Fog(new THREE.Color('#2E4279'), 35, 190);
  // taivas: litteät julistekaistat (ei liukuvärimössöä): kolme kaistaa kovalla rajalla
  const taivas = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, fog: false, depthWrite: false,
    uniforms: { a: { value: new THREE.Color(C.taivasYla) }, b: { value: new THREE.Color(C.taivasKeski) }, c: { value: new THREE.Color(C.taivasAla) } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform vec3 a,b,c; varying vec3 vP; void main(){ float y = vP.y; vec3 col = y > 0.22 ? a : (y > 0.08 ? b : c); gl_FragColor = vec4(col, 1.0);\n#include <colorspace_fragment>\n}',
  }));
  sc.add(taivas);
  // tähdet (kiinteät, siemenellä)
  { const n = 260, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = hash(i * 3.1) * 6.28, e = 0.25 + 0.7 * hash(i * 7.7); p.set([Math.cos(a) * Math.cos(e) * 380, Math.sin(e) * 380, Math.sin(a) * Math.cos(e) * 380], i * 3); }
    const gq = new THREE.BufferGeometry(); gq.setAttribute('position', new THREE.BufferAttribute(p, 3));
    sc.add(new THREE.Points(gq, new THREE.PointsMaterial({ color: new THREE.Color('#DCE4F2'), size: 1.6, sizeAttenuation: false, fog: false }))); }
  // kansallismaisema: kolme kuusiharjannetta kaukana (kortit 7, 18: vaarat kerroksittain)
  sc.add(harjanne(260, 46, C.harju3, 1.3), harjanne(200, 34, C.harju2, 4.1), harjanne(150, 22, C.harju1, 2.2));
  // maasto
  const mg = new THREE.PlaneGeometry(320, 200, 320, 200); mg.rotateX(-Math.PI / 2);
  const pos = mg.attributes.position, col = new Float32Array(pos.count * 3), cK = new THREE.Color(C.lumiKatu), cL = new THREE.Color(C.lumi);
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i) + 90; pos.setZ(i, z - 90); pos.setY(i, maastoY(x, z)); const k = smooth(-1.3, -0.9, z) * (1 - smooth(2.3, 2.7, z)); const cc = cL.clone().lerp(cK, k); col.set([cc.r, cc.g, cc.b], i * 3); }
  mg.translate(0, 0, 90); mg.computeVertexNormals(); mg.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const maa = new THREE.Mesh(mg, new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: R.grad })); maa.receiveShadow = true; sc.add(maa);
  // valot: kuu (ainoa vahva valo, vasemmalta ylhäältä, matala -> pitkät varjot oikealle) + ympäristö (varjopuolen sininen sävy)
  const kuu = new THREE.DirectionalLight(new THREE.Color(C.kuu), 2.6); kuu.castShadow = true;
  kuu.shadow.mapSize.set(4096, 4096); Object.assign(kuu.shadow.camera, { left: -32, right: 32, top: 24, bottom: -24, near: 1, far: 160 }); kuu.shadow.bias = -0.0004; kuu.shadow.normalBias = 0.02;
  sc.add(kuu, kuu.target); R.kuu = kuu;
  R.ymp = new THREE.HemisphereLight(new THREE.Color(C.ymparisto), new THREE.Color(C.maa), 1.1); sc.add(R.ymp);
  // kylä: lähirivi kadun varressa (pysähdyspaikka xs = pimeä talo) + takarivi rinteessä, talot eri kulmissa ja korkeuksilla (korttien 15, 16 tunnelma)
  const xs = (V.X(V.tA051) - 1335) * M + 1.1;
  const lahi = [
    { x: xs - 34, z: 9.2, kierto: 0.10, w: 9, d: 6.5, h: 3.4, katto: 2.6, vari: C.okra, ikkunat: [{ id: 'W0', u: -0.25 }, { id: 'W1', u: 0.22 }], ovi: 0.0 },
    { x: xs - 24.5, z: 8.0, kierto: -0.06, w: 8, d: 6, h: 3.1, katto: 2.4, vari: C.valkoinen, ikkunat: [{ id: 'W2', u: -0.22 }, { id: 'W3', u: 0.24 }] },
    { x: xs - 14.5, z: 8.6, kierto: 0.05, w: 8.5, d: 6.4, h: 3.5, katto: 2.7, vari: C.keltainen, ikkunat: [{ id: 'W4', u: -0.2 }], ovi: 0.22 },
    { x: xs + 1.2, z: 7.6, kierto: -0.03, w: 9.5, d: 7, h: 3.6, katto: 2.8, vari: C.harmaa, ikkunat: [{ id: 'Wk', u: -0.24 }], ovi: 0.1, portaat: true, savupiippu: true, pimea: true },
    { x: xs + 13, z: 8.4, kierto: 0.08, w: 9, d: 6.6, h: 3.3, katto: 2.5, vari: C.okra, ikkunat: [{ id: 'W5', u: -0.26 }, { id: 'W6', u: 0.0 }, { id: 'W7', u: 0.26 }] },
    { x: xs + 24, z: 9.6, kierto: -0.12, w: 7, d: 6, h: 2.9, katto: 2.2, vari: C.ruskea, ikkunat: [] },
  ];
  const taka = [];
  for (let i = 0; i < 14; i++) {
    const x = xs - 46 + i * 7.2 + 2.5 * (hash(i * 5.3) - 0.5), z = 18 + 9 * hash(i * 2.7) + (i % 2) * 5;
    const vv = [C.okra, C.valkoinen, C.keltainen, C.harmaa, C.ruskea, C.sininen][Math.floor(hash(i * 9.1) * 6)];
    taka.push({ x, z, kierto: (hash(i * 4.4) - 0.5) * 0.9, w: 6 + 3 * hash(i), d: 5.5, h: 2.8 + 0.8 * hash(i * 1.9), katto: 2.1 + 0.6 * hash(i * 3.3), vari: vv, ikkunat: [{ id: 'B' + i, u: (hash(i * 6.6) - 0.5) * 0.4 }] });
  }
  R.talot = [...lahi, ...taka].map((o) => { const T = talo(o); sc.add(T.g); return T; });
  // kirkko rinteen päällä (valkoinen, tumma katto; ei punaista)
  { const g = new THREE.Group(), bx = xs + 6, bz = 46;
    const r = new THREE.Mesh(new THREE.BoxGeometry(12, 7, 7), toon(C.kirkko)); r.position.y = 3.5; r.castShadow = true; g.add(r);
    const tr = new THREE.Mesh(new THREE.BoxGeometry(3.4, 13, 3.4), toon(C.kirkko)); tr.position.set(-7.5, 6.5, 0); tr.castShadow = true; g.add(tr);
    const sp = new THREE.Mesh(new THREE.ConeGeometry(2.6, 10, 4), toon(C.kirkkoKatto)); sp.position.set(-7.5, 18, 0); sp.rotation.y = Math.PI / 4; g.add(sp);
    const pr = new THREE.Shape(); pr.moveTo(-3.8, 0); pr.lineTo(0, 4); pr.lineTo(3.8, 0); pr.closePath();
    const k = new THREE.Mesh(new THREE.ExtrudeGeometry(pr, { depth: 12.4, bevelEnabled: false }), toon(C.lumi)); k.rotation.y = Math.PI / 2; k.position.set(-6.2, 7, 0); g.add(k);
    g.position.set(bx, maastoY(bx, bz), bz); g.rotation.y = 0.2; sc.add(g); }
  // kuuset: kadun takana ja rinteessä ryhminä (ei kadulla eikä hänen reitillään)
  R.kuuset = [];
  for (let i = 0; i < 46; i++) {
    const x = xs - 60 + 120 * hash(i * 1.71), z = 12 + 45 * hash(i * 3.97); if (Math.abs(z - 18) < 1.5 && hash(i) > 0.5) continue;
    const s = 1.6 + 1.6 * hash(i * 8.3), k = kuusi(x, z, s, i); sc.add(k); R.kuuset.push(k);
  }
  // kuusi lähellä hänen reittiään: sen oksalta putoaa lumikuorma (pizzicatot)
  R.oksaKuusi = kuusi(xs - 9.5, 4.2, 2.3, 99); sc.add(R.oksaKuusi);
  // jalanjäljet (instanssit): soikea painuma, syntyy kontaktissa
  R.jalkM = new THREE.InstancedMesh(new THREE.CircleGeometry(0.5, 14).rotateX(-Math.PI / 2), toon(C.jalki), 160); R.jalkM.receiveShadow = true; sc.add(R.jalkM);
  // putoava lumi (oksalta ja räystäältä): pehmeät möhkäleet
  R.mohkaleet = []; for (let i = 0; i < 10; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.18, 1), toon(C.lumi)); m.castShadow = true; m.visible = false; sc.add(m); R.mohkaleet.push(m); }
  // lumisade (Points, siemenellä)
  { const n = 2600, p = new Float32Array(n * 3); const gq = new THREE.BufferGeometry(); gq.setAttribute('position', new THREE.BufferAttribute(p, 3));
    R.lumiP = new THREE.Points(gq, new THREE.PointsMaterial({ color: new THREE.Color('#DCE6F5'), size: 0.05, transparent: true, opacity: 0.85 })); R.lumiN = n; sc.add(R.lumiP); }
  // Kullervo: 2D-nukke kanvastekstuurina pystytasossa (koko 1,3 m x 2,6 m, jalat 0,1 m tason alareunasta)
  R.hc = new OffscreenCanvas(512, 1024); R.hctx = R.hc.getContext('2d');
  R.htex = new THREE.CanvasTexture(R.hc); R.htex.colorSpace = THREE.SRGBColorSpace; R.htex.minFilter = THREE.LinearMipmapLinearFilter; R.htex.anisotropy = 8;
  const hm = new THREE.MeshBasicMaterial({ map: R.htex, transparent: true, alphaTest: 0.04, depthWrite: true, fog: true });
  R.hahmo = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 2.6).translate(0, 1.2, 0), hm); R.hahmo.castShadow = true;
  R.hahmo.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: R.htex, alphaTest: 0.5 });
  sc.add(R.hahmo);
  R.kam = new THREE.PerspectiveCamera(36, 16 / 9, 0.1, 900);
  R.xs = xs;
  R.korttiKuva = korttiKuvaKehoon({ valittu: 0, kaydyt: [1, 2, 3, 4, 5, 6, 7], kuluma: 0.7, vari: 'talvi' });
}

// ---------------- musiikin vastaanottajat (laskettu kerran cueista) ----------------
function musiikki(S, V) {
  const ta = (id) => { const q = S.cue(id); return q ? (q.t ?? q.alku) : null; };
  const B = S.cuet('aksentti_B').map((q) => q.t).filter((t) => t >= 622 && t <= 634.2);   // takarivin ikkunat: yksi per aksentti
  const kaytetty = new Set(Object.values(V.AT.syttyy).map((x) => Math.round(x * 100)));
  const vapaat = B.filter((t) => !kaytetty.has(Math.round(t * 100)));
  const takaSyttyy = {}; vapaat.forEach((t, i) => { takaSyttyy['B' + ((i * 5) % 14)] = t; });
  const cr = S.cue('cresc_aalto_050'), dm = S.cue('dim_aalto_042');
  return {
    takaSyttyy, tHarm: ta('harmonia_vaihto_001') ?? 634.18, tA051: V.tA051,
    pizz: [ta('pizz_ehdokas_023'), ta('pizz_ehdokas_024')].filter((x) => x != null),
    arco: S.pehmea('jouset_arco', 1.5, 3.0), vasket: S.pehmea('muut_vasket', 0.8, 2.5),
    lampo: (t) => 0.45 + 0.3 * smooth(cr.alku, cr.loppu, t) + 0.35 * clamp(MU.vasket(t), 0, 1),
    kuuTaso: (t) => 1 - 0.18 * smooth(dm.alku, dm.loppu, t),
  };
}

let VV = null, MU = null, SS = null;
export async function alusta(S) {
  SS = S; VV = teeV(S); MU = musiikki(S, VV);
  rakenna(S, VV);
  S.kerros('kyla', (ctx, t, w, h) => piirra(ctx, t, w, h), { tila: 'ruutu', skaala: 1 });
}

// putoava kappale painovoimalla: alku (x, y, z), hetki t0 -> paikka tai null (maassa: litistyy ja jää)
function putoa(p0, t0, t, vx = 0) {
  const u = t - t0; if (u < 0) return null;
  const g = 9.8, yMaa = maastoY(p0[0], p0[2]) + 0.08, tf = Math.sqrt(2 * Math.max(0.01, p0[1] - yMaa) / g);
  if (u < tf) return { p: [p0[0] + vx * u, p0[1] - 0.5 * g * u * u, p0[2]], maassa: 0 };
  return { p: [p0[0] + vx * tf, yMaa, p0[2]], maassa: Math.min(1, (u - tf) / 0.25) };
}

function paivita(t) {
  const V = VV, S = SS;
  const xh = (V.X(t) - 1335) * M + R.xs - 1.1 + 1.1;   // hänen x metreinä (pysähdys pimeän talon edessä)
  // kamera: kulkee hänen rinnallaan katsojan puolelta silmän korkeudelta; harmonia_vaihto: kääntyy näyttämään pimeän talon (ei pyöri: hidas)
  const xk = (V.X(t - 0.6) - 1335) * M + R.xs;
  const rev = smooth(MU.tHarm, MU.tHarm + 2.2, t);
  const pysahdys = smooth(MU.tA051 - 1.0, MU.tA051 + 1.5, t);
  const avaa = Math.max(rev, pysahdys);
  const kx = lerp(xk - 3.0, R.xs - 3.4, pysahdys), kz = lerp(-6.5, -9.5, avaa);
  R.kam.position.set(kx, 1.6 + 0.4 * avaa, kz);
  R.kam.lookAt(lerp(xk + 0.6, R.xs - 0.4, pysahdys), lerp(1.5, 2.4, avaa), lerp(Z_HAHMO + 1.5, 5.0, avaa));
  // kuu: matala, vasemmalta ja hieman katsojan puolelta; varjokamera seuraa häntä
  R.kuu.position.set(xh - 34, 20, -16); R.kuu.target.position.set(xh + 4, 0, 4); R.kuu.intensity = 2.6 * MU.kuuTaso(t);
  // ikkunat: kynttilät ja lämmin valo lumelle
  const pa = V.AT.ikkunat(t), lampo = MU.lampo(t);
  for (const T of R.talot) for (const I of T.ikk) {
    let p = 0;
    if (T.o.pimea) p = 0;
    else if (pa[I.id]) p = pa[I.id].pala;
    else if (MU.takaSyttyy[I.id] != null) p = smooth(MU.takaSyttyy[I.id], MU.takaSyttyy[I.id] + 0.8, t);
    else if (I.id.startsWith('B')) p = 0.85;   // jo valaistut takarivin talot (kylä elää kauempana)
    I.lasiM.color.set(C.lasiPimea).lerp(new THREE.Color(C.lasiValo), p);
    for (const k of I.kynt) k.visible = p > 0.15;
    I.valo.intensity = 7 * p * lampo * (I.id.startsWith('B') ? 0.4 : 1);
  }
  // jalanjäljet: k18:n kontaktit (iskut)
  const dm = new THREE.Object3D(); let n = 0;
  for (const a of V.askeleet) { if (a.t > t || n >= 160) continue; const u = clamp((t - a.t) / 0.15, 0, 1);
    const x = (a.x - 1335) * M + R.xs, z = Z_HAHMO + (a.puoli ? 0.13 : -0.13);
    dm.position.set(x, maastoY(x, z) + 0.004, z); dm.scale.set(0.13 * u, 1, 0.26 * u); dm.rotation.set(0, Math.PI / 2, 0); dm.updateMatrix(); R.jalkM.setMatrixAt(n++, dm.matrix); }
  R.jalkM.count = n; R.jalkM.instanceMatrix.needsUpdate = true;
  // putoava lumi: oksalta (pizzicatot) ja pimeän talon räystäältä (aksentti_A_051)
  let mi = 0; const ok = R.oksaKuusi.position;
  const pudotukset = [...MU.pizz.map((tp, i) => ({ t0: tp, p0: [ok.x + 0.9 + 0.4 * i, ok.y + 2.6 + 0.5 * i, ok.z - 0.6], n: 3, s: 0.6 })),
    { t0: MU.tA051, p0: [R.xs + 1.2 - 2.4, 3.6 + 0.3 + maastoY(R.xs, 7.6), 7.6 - 3.5 - 0.3], n: 6, s: 0.9 }];
  for (const P of pudotukset) for (let k = 0; k < P.n; k++) {
    const m = R.mohkaleet[mi++]; if (!m) break;
    const q = putoa([P.p0[0] + 0.35 * (k - (P.n - 1) / 2), P.p0[1] + 0.12 * hash(k + P.t0), P.p0[2] - 0.1 * hash(k * 3 + P.t0)], P.t0 + 0.04 * k, t, 0.25 * (k - (P.n - 1) / 2));
    if (!q) { m.visible = false; continue; }
    m.visible = true; m.position.set(...q.p); const s = P.s * (0.8 + 0.4 * hash(k * 7 + P.t0));
    m.scale.set(s * (1 + 0.3 * q.maassa), s * (1 - 0.7 * q.maassa), s * (1 + 0.3 * q.maassa)); m.position.y -= 0.1 * q.maassa;
  }
  for (; mi < R.mohkaleet.length; mi++) R.mohkaleet[mi].visible = false;
  // lumisade: putoaa tasaisesti, tuuli (orkesteri_aanekkyys, inertia: V.lumiAika) siirtää sivulle; laatikko kameran ympärillä
  { const p = R.lumiP.geometry.attributes.position.array, ph = V.lumiAika.paikka(t), B = 26;
    for (let i = 0; i < R.lumiN; i++) {
      const h1 = hash(i * 1.37), h2 = hash(i * 2.91 + 5), h3 = hash(i * 4.13 + 9);
      let x = h1 * B * 2 + 1.6 * ph + 0.25 * Math.sin(1.7 * ph + 6.28 * h3) - (R.kam.position.x % (2 * B));
      x = ((x % (2 * B)) + 2 * B) % (2 * B) - B + R.kam.position.x;
      let y = h2 * 14 - (0.9 + 0.5 * h3) * t; y = ((y % 14) + 14) % 14;
      p[i * 3] = x; p[i * 3 + 1] = y; p[i * 3 + 2] = -6 + 30 * h3;
    }
    R.lumiP.geometry.attributes.position.needsUpdate = true;
    R.lumiP.geometry.setDrawRange(0, Math.round(R.lumiN * (0.25 + 0.75 * clamp(MU.arco(t), 0, 1)))); }
  // Kullervo: rigin asento k18:sta, piirretään kanvakseen; taso kääntyy kameraa kohti pystyakselin ympäri
  const c = R.hctx; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 512, 1024);
  const PXM = 1024 / 2.6, wv = clamp(0.5 * (0.3 + 0.5 * V.taso(t)) - 0.5 * clamp(V.nopeus(t) / 2.0, 0, 1.2), -1, 1);
  piirraHahmo(c, { x: 256, y: 1024 - 0.1 * PXM, korkeus: 1.8 * PXM, suunta: 1, asento: asento18(t, V, S, [0, 0]), varjo: false, kontakti: 0,
    korttiKuva: R.korttiKuva, tuuli: wv, tuuliTukka: wv, tuuliHelma: wv, savyKohti: [-1, -0.45], savyValo: '#B4C8EE', savyVarjo: '#2C3A6A', savy: 0.3, jako: 0.12 },
  { valo: { kohti: [-0.85, -0.35], vari: '#C9D8F0', varjo: '#2A3560', heitto: [0.5, 0.1], reuna: 0.45, savy: 0.3 } });
  R.htex.needsUpdate = true;
  R.hahmo.position.set(xh, 0, Z_HAHMO);
  R.hahmo.rotation.y = Math.atan2(R.kam.position.x - xh, R.kam.position.z - Z_HAHMO);
}

function piirra(ctx, t, w, h) {
  const W = ctx.canvas.width, H = ctx.canvas.height;
  if (!R.ren) {
    R.ren = new THREE.WebGLRenderer({ canvas: new OffscreenCanvas(W, H), antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    R.ren.shadowMap.enabled = true; R.ren.shadowMap.type = THREE.PCFShadowMap; R.ren.outputColorSpace = THREE.SRGBColorSpace;
  }
  if (R.ren.domElement.width !== W || R.ren.domElement.height !== H) R.ren.setSize(W, H, false);
  R.kam.aspect = W / H; R.kam.updateProjectionMatrix();
  paivita(t);
  R.ren.render(R.scene, R.kam);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(R.ren.domElement, 0, 0, W, H); ctx.restore();
}
