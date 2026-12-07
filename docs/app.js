/* YDS Kelime Defteri — aralıklı tekrar (FSRS-5), tek sayfa, çevrimdışı */
'use strict';

/* ───────────────────────── Sabitler ───────────────────────── */
const ANAHTAR = 'yds.v1';
const GUN = 864e5, DK = 6e4, SAAT = 36e5;
const TUR_BOYU = 20;                       // bir turdaki cevap sayısı
const CEKIRDEK = { k: 850, p: 250, b: 150 }; // grup başına çekirdek deste
const KARISIM = { k: 0.65, p: 0.23, b: 0.12 };
const VARSAYILAN = { theme: null, ex1: '2027-02-28', ex2: '2027-03-28', ad1: 'YÖKDİL', ad2: 'YDS', tts: true, hedef: 15, mod: 'klasik' };
// Çalışma modları: her birinin kendi tekrar takvimi (hafızası) var. Klasik → S.cards, Cümle içi → S.cm
const MODLAR = {
  klasik: { ad: 'Klasik', aciklama: 'Anlamını seç, İngilizcesini bul, gerçek YDS şıkları' },
  cumle: { ad: 'Cümle içi', aciklama: 'Kelime cümlede: bağlamdan tahmin, YDS biçiminde boşluk' },
};
const ALISTIRMALAR = { kaydir: 'Kaydırarak tekrar', usta: 'Bağlaç ustası', es: 'Eş anlam', eslestir: 'Eşleştirme', zor: 'Zorlandıklarım' };

const TEMALAR = [
  { id: 'kagit', ad: 'Kâğıt', bg: '#f4efe4', sf: '#fffdf7', ink: '#2a2520', ac: '#27467a', f: 'var(--serif)' },
  { id: 'kar', ad: 'Kar', bg: '#f2f4f7', sf: '#ffffff', ink: '#18202c', ac: '#0d7a70', f: 'var(--sans)' },
  { id: 'erik', ad: 'Erik', bg: '#f5eff2', sf: '#fffbfc', ink: '#2b2028', ac: '#7d3567', f: 'var(--rounded)' },
  { id: 'gece', ad: 'Gece', bg: '#0e131e', sf: '#161d2b', ink: '#e6eaf2', ac: '#93abff', f: 'var(--serif)' },
  { id: 'murekkep', ad: 'Mürekkep', bg: '#111111', sf: '#1b1b1d', ink: '#ececee', ac: '#5fd4a9', f: 'var(--sans)' },
  { id: 'ametist', ad: 'Ametist', bg: '#14111b', sf: '#1d1928', ink: '#ece8f5', ac: '#c7adff', f: 'var(--rounded)' },
];

const POS_AD = { i: 'isim', s: 'sıfat', z: 'zarf', f: 'fiil' };
const TABLO_AD = { 3: 'edatlı fiil', 4: 'phrasal verb', 5: 'edatlı kalıp', 6: 'edat', 7: 'bağlaç', 8: 'eşdizim', 9: 'fiil kalıbı' };
const ISLEVLER = ['Ekleme', 'Karşıtlık', 'Neden', 'Sonuç', 'Amaç', 'Koşul', 'Zaman', 'Karşılaştırma', 'Benzerlik', 'Örnek / açıklama', 'Vurgu', 'Seçenek', 'Özet', 'Sıralama', 'Yer'];
const YAPI = {
  c: { ad: 'Tam cümle (özne + fiil)', ornek: '<b>although</b> it was late' },
  n: { ad: 'İsim ya da -ing', ornek: '<b>despite</b> the rain' },
  z: { ad: 'Yeni cümleyi bağlar (nokta / noktalı virgülden sonra)', ornek: 'It rained. <b>However,</b> we went out.' },
  e: { ad: 'Eşit öğeleri bağlar (ve / ama / veya gibi)', ornek: 'cheap <b>and</b> useful' },
  v: { ad: 'Yalın fiil (do, learn…)', ornek: '<b>in order to</b> learn' },
};
const EDAT_HAVUZ = ['on', 'in', 'at', 'of', 'to', 'for', 'with', 'from', 'about', 'into', 'by', 'against'];
const PARCACIK_HAVUZ = ['out', 'up', 'down', 'off', 'on', 'in', 'away', 'back', 'over'];
const T9_HAVUZ = ['to do', 'doing', 'that', 'sb to do', 'sb do', 'sb from doing'];

/* ───────────────────────── Simgeler ───────────────────────── */
const SVG = {
  ayar: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>',
  kapat: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  ses: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H3v6h3l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13"/></svg>',
  eleme: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="5" width="12" height="15" rx="2.5"/><path d="M8 3h9.5A2.5 2.5 0 0 1 20 5.5V17"/></svg>',
  bag: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M9 15 15 9"/><path d="M10.5 6.5 12 5a4.2 4.2 0 0 1 6 6l-1.5 1.5M13.5 17.5 12 19a4.2 4.2 0 0 1-6-6l1.5-1.5"/></svg>',
  yaprak: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M20.5 3.5C11 3.5 4.5 8 4.5 15c0 1.6.4 3 1 4.2C7 15 10 12 14 10c-3.5 2.6-6 5.8-7.3 9.6.9.6 2.3.9 3.8.9 7 0 10-7 10-17z"/></svg>',
  yildiz: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="m12 3 2.7 5.6 6.1.8-4.5 4.3 1.1 6.1L12 17l-5.4 2.8 1.1-6.1-4.5-4.3 6.1-.8z"/></svg>',
  hedef: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3" fill="currentColor" stroke="none"/></svg>',
  yildizCizgi: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="m12 3.5 2.6 5.3 5.8.8-4.2 4.1 1 5.8L12 16.8l-5.2 2.7 1-5.8-4.2-4.1 5.8-.8z"/></svg>',
  modlar: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.8"/></svg>',
  esanlam: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M5 9.5c2.3-1.6 4.7-1.6 7 0s4.7 1.6 7 0M5 15c2.3-1.6 4.7-1.6 7 0s4.7 1.6 7 0"/></svg>',
  kaydir: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="7.5" y="4" width="9" height="14" rx="2.2" transform="rotate(8 12 11)"/><path d="M2.5 20h5M4.5 18l-2 2 2 2M16.5 20h5M19.5 18l2 2-2 2"/></svg>',
  eslestir: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="6" height="5" rx="1.5"/><rect x="3" y="14" width="6" height="5" rx="1.5"/><rect x="15" y="5" width="6" height="5" rx="1.5"/><rect x="15" y="14" width="6" height="5" rx="1.5"/><path d="M9 7.5h2.5l1 9H15M9 16.5h2.5l1-9H15"/></svg>',
  klasik: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="3.5" width="14" height="17" rx="2.5"/><path d="M9 9h6M9 13h4"/></svg>',
  cumle: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M4 7h16M4 12h9M4 17h12"/><path d="M15.5 12h4.5" stroke-dasharray="1.5 2.5"/></svg>',
  tik: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>',
  paylas: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3M8 7l4-4 4 4"/><path d="M5 11v8a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-8"/></svg>',
  kupa: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/></svg>',
  geri: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/></svg>',
};

/* ───────────────────────── Yardımcılar ───────────────────────── */
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const app = () => document.getElementById('app');
const kac = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const pad = n => String(n).padStart(2, '0');
const karistir = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const sayiTR = n => n.toLocaleString('tr-TR');
// %3'ü, %38'i, %40'ı, %6'sı… (sayının okunuşuna göre iyelik eki)
function yuzdeEki(n) {
  const birler = ['ı', 'i', 'si', 'ü', 'ü', 'i', 'sı', 'si', 'i', 'u'], onlar = ['', 'u', 'si', 'u', 'ı', 'si', 'ı', 'i', 'i', 'ı'];
  if (n === 0) return 'ı';
  if (n % 100 === 0) return 'ü';
  return n % 10 ? birler[n % 10] : onlar[(n / 10) % 10];
}

// Çalışma günü sabah 04:00'te başlar (gece yarısından sonra çalışmak önceki güne sayılır)
function gunAnahtari(ms = Date.now()) { const d = new Date(ms - 4 * SAAT); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; }
function gunBasi(ms = Date.now()) { const d = new Date(ms - 4 * SAAT); d.setHours(4, 0, 0, 0); return d.getTime(); }
function gunFarki(tarihStr) { // bugünden o tarihe kalan gün
  const [y, m, d] = tarihStr.split('-').map(Number);
  const hedef = new Date(y, m - 1, d, 12).getTime();
  const bugun = new Date(gunBasi() + 8 * SAAT).getTime();
  return Math.round((hedef - bugun) / GUN);
}

/* ───────────────────────── FSRS-5 ───────────────────────── */
const W = [0.40255, 1.18385, 3.173, 15.69105, 7.1949, 0.5345, 1.4604, 0.0046, 1.54575, 0.1192, 1.01925, 1.9395, 0.11, 0.29605, 2.2698, 0.2315, 2.9898, 0.51655, 0.6621];
const DECAY = -0.5, FACTOR = 19 / 81;
const fsrs = {
  R: (t, S) => Math.pow(1 + FACTOR * t / S, DECAY),
  D0: g => clamp(W[4] - Math.exp(W[5] * (g - 1)) + 1, 1, 10),
  S0: g => W[g - 1],
  nextD(D, g) { const d = D - W[6] * (g - 3) * (10 - D) / 9; return clamp(W[7] * this.D0(4) + (1 - W[7]) * d, 1, 10); },
  recall(D, S, R, g) { return S * (1 + Math.exp(W[8]) * (11 - D) * Math.pow(S, -W[9]) * (Math.exp((1 - R) * W[10]) - 1) * (g === 2 ? W[15] : 1) * (g === 4 ? W[16] : 1)); },
  forget(D, S, R) { return Math.min(S, W[11] * Math.pow(D, -W[12]) * (Math.pow(S + 1, W[13]) - 1) * Math.exp((1 - R) * W[14])); },
  short(S, g) { return S * Math.exp(W[17] * (g - 3 + W[18])); },
};

/** Bir kartı g notuyla (1 bilmiyorum, 2 zor, 3 biliyorum, 4 kolay) planlar. Saf fonksiyon. */
function planla(c, g, now = Date.now(), bulanik = true) {
  const n = { ...(c || {}) };
  const yeni = !n.s;
  if (yeni) { n.s = fsrs.S0(g); n.d = fsrs.D0(g); }
  else {
    if (gunAnahtari(n.last) === gunAnahtari(now)) n.s = fsrs.short(n.s, g);
    else {
      const R = fsrs.R(Math.max(0, (now - n.last) / GUN), n.s);
      if (g === 1) { n.s = fsrs.forget(n.d, n.s, R); n.lapses = (n.lapses || 0) + 1; }
      else n.s = fsrs.recall(n.d, n.s, R, g);
    }
    n.d = fsrs.nextD(n.d, g);
  }
  n.s = Math.max(0.1, n.s);
  n.reps = (n.reps || 0) + 1; n.last = now;
  if (g > 1) n.ok = (n.ok || 0) + 1;
  let etiket;
  if (g === 1) { n.st = 'l'; n.due = now + DK; etiket = '1 dk'; }
  else if (g === 2 && (yeni || n.st === 'l')) { n.st = 'l'; n.due = now + 10 * DK; etiket = '10 dk'; }
  else {
    n.st = 'r';
    let iv = Math.max(1, Math.round(n.s));
    if (g === 4) iv = Math.max(iv, 4);
    if (bulanik && iv > 2) iv = Math.round(iv * (0.95 + Math.random() * 0.1));
    iv = clamp(iv, 1, 365);
    n.due = gunBasi(now) + iv * GUN;
    etiket = iv < 30 ? `${iv} g` : iv < 365 ? `${Math.round(iv / 30)} ay` : '1 yıl';
  }
  delete n.pr; delete n.fl;
  n.u = now;
  return { n, etiket };
}

/* ───────────────────────── Durum ───────────────────────── */
let VERI = null, KARTLAR = [], KART = new Map(), EN_KART = new Map(), SET_IDX = new Map(), T8_FIIL = [], LISTELER = [];
let S = null;            // kalıcı durum
let OT = null;           // çalışma oturumu (bellekte)
let kaydetZaman = null;

function durumYukle() {
  try { S = JSON.parse(localStorage.getItem(ANAHTAR)) || {}; } catch { S = {}; }
  S.v = 1; S.cards ||= {}; S.cm ||= {}; S.yz ||= {}; S.days ||= {}; S.settings = { ...VARSAYILAN, ...(S.settings || {}) };
}
/* Etkin çalışma modu ve onun hafızası. Cümle içi, cümleleri hazır olmadan seçilemez. */
let CUMLE_SAY = 0;
const modAd = () => (S.settings.mod === 'cumle' && CUMLE_SAY ? 'cumle' : 'klasik');
const H = () => (modAd() === 'cumle' ? S.cm : S.cards);
const hafiza = m => (m === 'cumle' ? S.cm : S.cards);
// Günlük yeni kart sayacı moda göre ayrı tutulur (Klasik: n, Cümle içi: cn)
const yeniAnahtar = () => (modAd() === 'cumle' ? 'cn' : 'n');
const bugunYeni = () => bugun()[yeniAnahtar()] || 0;
function yeniArtir() { const b = bugun(), a = yeniAnahtar(); b[a] = (b[a] || 0) + 1; }
// Yıldız (iki modda ortak): {id: {v: 1|0, u}}; kaldırma da zamanıyla saklanır ki yedek birleştirmede geri gelmesin
const yildizli = id => S.yz[id]?.v === 1;
function yildizDegistir(id) { S.yz[id] = { v: yildizli(id) ? 0 : 1, u: Date.now() }; kaydet(); return yildizli(id); }
const yildizBtn = id => `<button class="ikon-btn yildiz-btn ${yildizli(id) ? 'acik' : ''}" data-yildiz="${kac(id)}" aria-label="Zorlandıklarıma ekle" aria-pressed="${yildizli(id)}">${SVG.yildizCizgi}</button>`;
function kaydet(hemen = false) {
  S.u = Date.now();
  clearTimeout(kaydetZaman);
  const yaz = () => { try { localStorage.setItem(ANAHTAR, JSON.stringify(S)); } catch (e) { toast('Kaydedilemedi: depolama dolu olabilir'); } };
  hemen ? yaz() : (kaydetZaman = setTimeout(yaz, 250));
}
// Alıştırma cevapları takvime yazılmaz ama serinin 40 cevap kuralına sayılır
function alistirmaSay() { const b = bugun(); b.a = (b.a || 0) + 1; }
function bugun() { const k = gunAnahtari(); return (S.days[k] ||= { sec: 0, n: 0, r: 0, ok: 0 }); }

/* Etkin çalışma süresi: etkileşimler arası en çok 45 sn sayılır */
let sonEtk = 0;
function etkilesim() {
  const now = Date.now();
  if (sonEtk && document.visibilityState === 'visible') bugun().sec += Math.min(45, (now - sonEtk) / 1000);
  sonEtk = now;
}

/* ───────────────────────── Veri ───────────────────────── */
async function veriYukle() {
  const r = await fetch('data.json');
  VERI = await r.json();
  KARTLAR = VERI.kartlar;
  for (const k of KARTLAR) { KART.set(k.id, k); const n = esNorm(k.en); EN_KART.has(n) ? EN_KART.get(n).push(k) : EN_KART.set(n, [k]); }
  for (const s of VERI.setler) for (const id of s.ids) if (!SET_IDX.has(id)) SET_IDX.set(id, s);
  T8_FIIL = [...new Set(KARTLAR.filter(x => x.t === 8 && x.gap).map(x => x.gap[1]))];
  CUMLE_SAY = KARTLAR.filter(k => k.ex).length;
  // Kuzenin listeleri: her karta hangi listelerde olduğu ve listedeki sırası
  LISTELER = VERI.listeler || [];
  LISTELER.forEach((L, li) => {
    let i = 0;
    for (const b of L.bolumler) for (const id of b.ids) {
      const k = KART.get(id); if (!k) continue;
      k.ls ||= []; k.lp ||= {};
      if (!k.ls.includes(L.id)) k.ls.push(L.id);
      k.lp[L.id] = li * 10000 + i++;
      if (k.lo === undefined) k.lo = k.lp[L.id];
    }
  });
}
const LISTE = id => LISTELER.find(L => L.id === id);
// Ekranda gösterilen anlam: listedeki anlam öncelikli (karar 1a), YDS tablosundaki farklıysa altta
const anlam = k => k.ltr || k.tr;
// Tablodaki anlamın, büyük yazılan anlamda olmayan öbekleri (listeden gelen yeni kartın tablo anlamı yoktur)
const ikinciAnlam = k => {
  if (!k.ltr || !k.n) return null;
  const a = anlamlar(k.ltr);
  const yeni = k.tr.split(/[;,]/).map(x => x.trim()).filter(x => x && ![...anlamlar(x)].every(y => a.has(y)));
  return yeni.length ? yeni.join(', ') : null;
};
const ikinciHtml = k => { const t = ikinciAnlam(k); return t ? `<div class="ipucu">Diğer anlamları: ${kac(t)}</div>` : ''; };
// Yakın anlamlılar: her duyu ayrı satır, satır başına en çok 4 kelime
const esHtml = k => {
  const gr = (k.es || []).filter(g => g && g.en).slice(0, 3);
  if (!gr.length) return '';
  const cok = gr.length > 1;
  return `<div class="es-satir"><span class="etiket">Yakın anlamlılar</span>${gr.map(g => `<div class="es-grup">${cok ? `<span class="es-tr">${kac(g.tr.split(/[,;]/)[0])}</span>` : ''}<span lang="en">${g.en.slice(0, 4).map(kac).join(' · ')}</span></div>`).join('')}</div>`;
};
// Eş anlam alıştırması: kartın bütün yakın anlamlıları (tekrarsız) ve karşılaştırma için sade biçimi
const esNorm = s => s.toLowerCase().replace(/\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();
// İpucu ve düz yönün doğru şıkkı: kelimenin kendisini içeren ya da onun içinde geçenler cevabı ele verir (consider ↔ take into consideration)
const esIpucu = k => { const h = esNorm(k.en); return esKelimeler(k).filter(e => { const n = esNorm(e); return !n.includes(h) && !h.includes(n); }); };
const esKelimeler = k => { const gor = new Set(), out = []; for (const g of k.es || []) for (const e of g.en || []) { const n = esNorm(e); if (n && n !== esNorm(k.en) && !gor.has(n)) { gor.add(n); out.push(e); } } return out; };
// Aynı eş anlam grubundaki kartlar birbirine çeldirici olmaz (grup numarasıyla; yazım farkı sorun olmaz)
const esMi = (k, x) => !!(k.eg && x.eg && k.eg.some(g => x.eg.includes(g)));
// Öğretmenin listede yan yana yazdığı kelimeler çoğu zaman eş anlamlıdır
const listedeYakin = (k, x) => { if (!k.lp || !x.lp) return false; for (const l in k.lp) if (x.lp[l] !== undefined && Math.abs(x.lp[l] - k.lp[l]) <= 6) return true; return false; };
const tumAnlam = k => (k.ltr ? k.tr + ', ' + k.ltr : k.tr);
const tur = k => POS_AD[k.pos] || TABLO_AD[k.t] || '';
const cekirdekMi = k => k.r < CEKIRDEK[k.g];
const ogrenildi = c => c && (c.st === 'k' || (c.st === 'r' && c.s >= 10));
const basladi = c => c && (c.st === 'l' || c.st === 'r' || c.st === 'k');
// Kelime basamağı (1–4): öğreniyor / tekrarda / oturdu (≥10 g) / sağlam (≥30 g ya da elendi)
function basamak(c) { if (!basladi(c)) return 0; if (c.st === 'k') return 4; if (c.st !== 'r') return 1; return c.s >= 30 ? 4 : c.s >= 10 ? 3 : 2; }
const basamakHtml = n => (n ? `<span class="basamak b${n}" role="img" title="${n}. basamak" aria-label="${n}. basamak"><i></i><i></i><i></i><i></i></span>` : '');
// Modun kart havuzu: Klasik çekirdek deste + listeler; Cümle içi cümlesi hazır kartlar
const havuzda = (k, m = modAd()) => (m === 'cumle' ? !!k.ex : cekirdekMi(k) || !!k.ls);

/* ───────────────────────── Planlama: bugün ne var? ───────────────────────── */
function bugunVadeli(h = H()) {
  const son = gunBasi() + GUN, cm = h === S.cm;
  const out = [];
  for (const k of KARTLAR) { const c = h[k.id]; if (basladi(c) && c.due < son && (!cm || k.ex)) out.push(k); }
  return out.sort((a, b) => h[a.id].due - h[b.id].due);
}
function vadeliSay(h) {
  const son = gunBasi() + GUN; let n = 0;
  for (const id in h) { const c = h[id]; if (basladi(c) && c.due < son && KART.has(id) && (h !== S.cm || KART.get(id).ex)) n++; }
  return n;
}
function siradakiSinav() {
  for (const k of ['ex1', 'ex2']) { const t = S.settings[k]; if (t && gunFarki(t) >= 0) return { k, gun: gunFarki(t) }; }
  return null;
}
function gunlukYeniLimit(yigin) {
  const h = H();
  const kalan = KARTLAR.filter(k => havuzda(k) && !basladi(h[k.id])).length;
  const s = siradakiSinav();
  let limit;
  if (kalan === 0) limit = modAd() === 'cumle' ? 0 : 10;
  else { const gun = s ? Math.max(7, s.gun - 5) : 45; limit = clamp(Math.ceil(kalan / gun), 6, 30); }
  // Tekrar yığını büyürse yeni kart gelişi yavaşlar (yığın: iki modun tekrarlarının toplamı)
  if (yigin > 110) limit = Math.min(limit, 3);
  else if (yigin > 75) limit = Math.round(limit * 0.5);
  return limit;
}
function yeniKartlar(adet, liste = null) {
  const aday = { k: [], p: [], b: [] }, sayi = { k: 0, p: 0, b: 0 }, listeAday = [];
  const h = H(), cumle = modAd() === 'cumle';
  const isaretli = k => (h[k.id]?.fl ? 1 : 0);
  for (const k of KARTLAR) {
    if (cumle && !k.ex) continue;
    const c = h[k.id];
    if (basladi(c)) sayi[k.g]++;
    else if (c?.tn) continue;
    else if (k.ls && (!liste || k.ls.includes(liste))) listeAday.push(k);
    else if (!liste) aday[k.g].push(k);
  }
  for (const g in aday) aday[g].sort((a, b) => (isaretli(b) - isaretli(a)) || a.r - b.r);
  listeAday.sort((a, b) => (isaretli(b) - isaretli(a)) || (liste ? a.lp[liste] - b.lp[liste] : a.lo - b.lo));
  const out = [];
  while (out.length < adet) {
    if (listeAday.length && (liste || out.length % 4 !== 3)) { out.push(listeAday.shift()); continue; }
    if (liste) break;
    let en = null;
    for (const g of ['k', 'p', 'b']) if (aday[g].length) { const o = sayi[g] / KARISIM[g]; if (!en || o < en.o) en = { g, o }; }
    if (!en) { if (listeAday.length) { out.push(listeAday.shift()); continue; } break; }
    out.push(aday[en.g].shift()); sayi[en.g]++;
  }
  return out;
}
function bugunOzet() {
  const vadeli = bugunVadeli();
  const diger = modAd() === 'cumle' ? S.cards : S.cm;
  const yigin = vadeli.length + vadeliSay(diger);
  const limit = gunlukYeniLimit(yigin);
  const yeniKalan = Math.max(0, limit - bugunYeni());
  return { vadeli, limit, yeniKalan, yigin };
}

/* ───────────────────────── Soru üretimi ───────────────────────── */
// Türkçe anlamı öbeklere ayırır: "büyük, geniş" → {büyük, geniş}; eş anlamlılar çeldirici olmasın diye
// "-e dönüşmek" ile "dönüşmek" aynı anlam sayılır
const anlamCache = new Map();
const ONEK = /^((-\S+|ile|birin[ie]?|birinden|bir( şey(i|e|den)?| konuya)?)\s+)+/;
function anlamlar(tr) {
  if (!anlamCache.has(tr)) anlamCache.set(tr, new Set(tr.toLocaleLowerCase('tr').replace(/\([^)]*\)/g, ' ').split(/[,;/]/).map(x => x.replace(/\.\.\.|…/g, '').replace(/\s+/g, ' ').trim().replace(ONEK, '')).filter(x => x.length > 1)));
  return anlamCache.get(tr);
}
const anlamOrtak = (a, b) => { const B = anlamlar(b); for (const x of anlamlar(a)) if (B.has(x)) return true; return false; };
function cevreden(k, adet, filtre) {
  // Aynı tablodan (ve aynı türden), öncelik sırası yakın, anlamı örtüşmeyen kartlar
  const havuz = KARTLAR.filter(x => x.t === k.t && x.id !== k.id && x.en !== k.en && x.tr !== k.tr && (!k.pos || x.pos === k.pos)
    && !anlamOrtak(tumAnlam(x), tumAnlam(k)) && !esMi(k, x) && !listedeYakin(k, x) && (!filtre || filtre(x)));
  havuz.sort((a, b) => Math.abs(a.r - k.r) - Math.abs(b.r - k.r));
  const secilen = [], gor = new Set([k.en.toLowerCase()]);
  for (const x of karistir(havuz.slice(0, 60))) {
    if (gor.has(x.en.toLowerCase()) || secilen.some(y => anlamOrtak(tumAnlam(y), tumAnlam(x)) || esMi(y, x))) continue;
    gor.add(x.en.toLowerCase()); secilen.push(x);
    if (secilen.length === adet) break;
  }
  return secilen;
}
function soruTipiSec(k, c, mod) {
  const yapiOlur = k.y && !k.ya;
  if (mod === 'kaydir') return cumleli(k) ? 'ccevir' : 'cevir';
  if (mod === 'usta') return k.fn && (!yapiOlur || Math.random() < 0.5) ? 'islev' : 'yapi';
  // Eş anlam: önce ters yön (yakın anlamlılar verilir, kelime bulunur); oturmuş kartta iki yön karışık
  if (mod === 'es') return c?.st === 'r' && (c.ok || 0) >= 2 && Math.random() < 0.5 ? 'es2' : 'es';
  if (mod === 'zor') {
    const r = Math.random();
    if (cumleli(k) && r < 0.35) return 'cbosluk';
    if (SET_IDX.has(k.id) && r < 0.3) return 'set';
    if ((k.gap || k.fn) && r < 0.5) return k.gap ? 'bosluk' : 'islev';
    return r < 0.75 ? 'en2tr' : 'tr2en';
  }
  if (cumleli(k)) {
    // Cümle içi: önce kelimenin cümledeki anlamı; oturdukça YDS biçiminde boşluk ve kendini puanlama
    const basari = c?.ok || 0, r = Math.random();
    if (c?.st === 'k') return 'canlam';
    if (!c?.reps) return 'canlam';
    if (basari < 3 || c?.st !== 'r') return basari >= 2 && r < 0.4 ? 'cbosluk' : 'canlam';
    return r < 0.25 ? 'ccevir' : r < 0.75 ? 'cbosluk' : 'canlam';
  }
  if (c?.st === 'k') return SET_IDX.has(k.id) ? 'set' : 'tr2en';
  const reps = c?.reps || 0, basari = c?.ok || 0;
  const ozel = [];
  if (k.gap) ozel.push('bosluk');
  if (k.fn) ozel.push('islev');
  if (yapiOlur) ozel.push('yapi');
  if (reps === 0) return 'en2tr';
  if (SET_IDX.has(k.id) && Math.random() < 0.45) return 'set';
  if (basari < 3 || c?.st !== 'r') return ozel.length && Math.random() < 0.6 ? ozel[Math.floor(Math.random() * ozel.length)] : 'tr2en';
  const r = Math.random();
  if (r < 0.4) return 'cevir';
  if (ozel.length && r < 0.7) return ozel[Math.floor(Math.random() * ozel.length)];
  return 'tr2en';
}
function soruKur(k, tip) {
  const s = { tip, k, harfli: false };
  // Şıkların kartı (x) saklanır: cevaptan sonra her şıkkın anlamı gösterilir
  if (tip === 'en2tr' || tip === 'canlam') {
    s.secenekler = karistir([{ m: anlam(k), d: true, x: k }, ...cevreden(k, 4).map(x => ({ m: anlam(x), x }))]);
  } else if (tip === 'cbosluk') {
    // Şıklar önceden seçilip denetlendi (veri/cumle_denetle.py + denetim ajanı); kartı olan çeldiricinin anlamı gösterilir
    const [, , a, d] = k.ex.s;
    s.harfli = true;
    s.secenekler = karistir([{ m: a, en: true, d: true, x: k }, ...d.map(([m, id]) => ({ m, en: true, x: (id && KART.get(id)) || null }))]);
  } else if (tip === 'tr2en') {
    s.secenekler = karistir([{ m: k.en, en: true, d: true, x: k }, ...cevreden(k, 4).map(x => ({ m: x.en, en: true, x }))]);
  } else if (tip === 'set') {
    const set = SET_IDX.get(k.id);
    s.set = set; s.harfli = true;
    s.harfler = set.L;
    s.secenekler = set.ids.map(id => ({ m: KART.get(id).en, en: true, d: id === k.id, x: KART.get(id) }));
  } else if (tip === 'es' || tip === 'es2') {
    const esler = esIpucu(k), tum = esKelimeler(k);
    const yasak = new Set([k.en, ...tum].map(esNorm));
    // İpucundaki kelimeler kart olarak da varsa onların anlamıyla örtüşen çeldirici de ikinci doğru olur (rise: increase ↔ boost)
    const esKart = tum.flatMap(e => EN_KART.get(esNorm(e)) || []);
    // Çeldirici: aynı türden, anlamı ve eş anlam grubu örtüşmeyen, kendisi ipucunda geçmeyen kartlar
    const cel = cevreden(k, 4, x => !yasak.has(esNorm(x.en)) && !esKelimeler(x).some(e => yasak.has(esNorm(e)))
      && !esKart.some(h => h.id !== x.id && (anlamOrtak(tumAnlam(h), tumAnlam(x)) || esMi(h, x))));
    if (tip === 'es') {
      s.ipucu = karistir(esler.slice()).slice(0, 4);
      s.secenekler = karistir([{ m: k.en, en: true, d: true, x: k }, ...cel.map(x => ({ m: x.en, en: true, x }))]);
    } else {
      const dogru = esler[Math.floor(Math.random() * Math.min(esler.length, 4))];
      s.secenekler = karistir([{ m: dogru, en: true, d: true }, ...cel.map(x => ({ m: x.en, en: true, x }))]);
    }
  } else if (tip === 'bosluk') {
    const [kok, cevap] = k.gap;
    const alt = new Set(k.alt || []);
    const havuz = k.t === 3 || k.t === 5 ? EDAT_HAVUZ : k.t === 4 ? PARCACIK_HAVUZ : k.t === 9 ? T9_HAVUZ : T8_FIIL;
    const cel = karistir(havuz.filter(h => h !== cevap && !alt.has(h))).slice(0, k.t === 9 ? 3 : 4);
    s.secenekler = karistir([{ m: cevap, en: true, d: true }, ...cel.map(m => ({ m, en: true }))]);
    s.kok = kok;
  } else if (tip === 'islev') {
    const gecerli = k.fa || k.fn;
    const cel = karistir(ISLEVLER.filter(f => !gecerli.includes(f))).slice(0, 3);
    s.secenekler = karistir([{ m: k.fn[0], d: true }, ...cel.map(m => ({ m }))]);
  } else if (tip === 'yapi') {
    const tipler = ['c', 'n', 'z', 'e'];
    if (k.y === 'v') tipler[3] = 'v';
    s.secenekler = tipler.map(y => ({ m: YAPI[y].ad, d: y === k.y, y }));
  }
  return s;
}

/* ───────────────────────── Sesli okuma ───────────────────────── */
let SES = null;
function sesHazirla() {
  if (!('speechSynthesis' in window)) return;
  const sec = () => {
    const v = speechSynthesis.getVoices();
    SES = v.find(x => x.lang === 'en-US' && /enhanced|premium|samantha/i.test(x.name)) || v.find(x => x.lang === 'en-US') || v.find(x => x.lang === 'en-GB') || v.find(x => /^en/.test(x.lang)) || null;
  };
  sec();
  speechSynthesis.addEventListener?.('voiceschanged', sec);
}
function oku(metin, btn) {
  if (!('speechSynthesis' in window)) return;
  const t = metin.replace(/\bsb\b/g, 'somebody').replace(/\bsth\b/g, 'something').replace(/\.\.\./g, ' ').replace(/[()]/g, '').replace(/\//g, ' or ');
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(t);
  u.lang = 'en-US'; if (SES) u.voice = SES; u.rate = 0.92;
  if (btn) { btn.classList.add('calıyor'); u.onend = u.onerror = () => btn.classList.remove('calıyor'); }
  speechSynthesis.speak(u);
}
const sesBtn = en => `<button class="ses" data-oku="${kac(en)}" aria-label="Sesli oku">${SVG.ses}</button>`;

/* ───────────────────────── Cümle içi ───────────────────────── */
// Cümle yalnız Cümle içi modunda ve cümlesi hazır kartta görünür (Klasik'te cümle yok)
const cumleli = k => modAd() === 'cumle' && !!k.ex;
const CUMLE_TIP = new Set(['canlam', 'cbosluk', 'ccevir']);
// {…} işaretli kısım vurgulanır; ---- boşluk olur, cevaptan sonra cevapla dolar (çift bağlaçta "x / y")
function cumleHtml(m, dolgu) {
  const p = dolgu ? dolgu.split(' / ') : null;
  let i = 0;
  return kac(m).replace(/\{([^}]*)\}/g, '<mark class="vurgu">$1</mark>')
    .replace(/----/g, () => (p ? `<mark class="vurgu">${kac(p[Math.min(i++, p.length - 1)])}</mark>` : '<span class="c-bosluk" role="img" lang="tr" aria-label="boşluk"></span>'));
}
const cumleDuz = (m, dolgu) => { const p = dolgu ? dolgu.split(' / ') : []; let i = 0; return m.replace(/[{}]/g, '').replace(/----/g, () => p[Math.min(i++, p.length - 1)] || '…'); };
const cumleSes = (m, dolgu) => `<button class="ses" data-oku="${kac(cumleDuz(m, dolgu))}" aria-label="Cümleyi sesli oku">${SVG.ses}</button>`;
const cumleBlok = m => `<div class="cumle-blok"><p class="cumle" lang="en">${cumleHtml(m)}</p>${cumleSes(m)}</div>`;
const cumleTr = m => `<p class="cumle-tr">${cumleHtml(m)}</p>`;
const cumleNot = k => (k.ex?.n ? `<div class="c-not"><span class="etiket">Not</span><span>${kac(k.ex.n)}</span></div>` : '');

/* ───────────────────────── Ekranlar ───────────────────────── */
let ekran = 'ana';
function goster(ad, ...arg) {
  ekran = ad; klavye = null;
  if (guncelleme && ad !== 'ana') $('#toast')?.classList.remove('acik'); // çalışırken alttaki düğmeleri örtmesin
  speechSynthesis?.cancel?.();
  ({ ana: anaEkran, calis: calisBasla, eleme: elemeEkran, kurulum: kurulumEkran, karsilama: karsilamaEkran, alistirma: alistirmaBasla, modlar: modlarEkran, liste: listeEkran })[ad](...arg);
  window.scrollTo(0, 0);
}

function halkaSvg(oran) {
  const r = 44, c = 2 * Math.PI * r;
  return `<svg viewBox="0 0 104 104"><circle class="iz" cx="52" cy="52" r="${r}"/><circle class="dolu" cx="52" cy="52" r="${r}" stroke-dasharray="${c}" stroke-dashoffset="${c * (1 - clamp(oran, 0, 1))}"/></svg>`;
}
function seriHesapla() {
  // Bir gün "tamam": 10 dk ya da 40 cevap. Her takvim haftasında 1 kaçırılan gün affedilir.
  const tamam = g => { const d = S.days[g]; return d && (d.sec >= 600 || d.ok + d.r + (d.a || 0) >= 40); };
  let seri = 0, gun = new Date(gunBasi() + 8 * SAAT), affedilen = new Set(), ilk = true;
  for (let i = 0; i < 400; i++) {
    const k = `${gun.getFullYear()}-${pad(gun.getMonth() + 1)}-${pad(gun.getDate())}`;
    if (tamam(k)) seri++;
    else if (!ilk) {
      const h = haftaNo(gun);
      if (affedilen.has(h) || !S.days[gunOnce(gun)]) break;
      affedilen.add(h);
    }
    ilk = false;
    gun = new Date(gun.getTime() - GUN);
  }
  return seri;
}
function haftaNo(d) { const t = new Date(d); t.setHours(0, 0, 0, 0); t.setDate(t.getDate() - ((t.getDay() + 6) % 7)); return t.toDateString(); }
function gunOnce(d) { const t = new Date(d.getTime() - GUN); return `${t.getFullYear()}-${pad(t.getMonth() + 1)}-${pad(t.getDate())}`; }
function kapsama() {
  let top = 0, bil = 0;
  for (const k of KARTLAR) { const w = Math.min(40, k.dc + k.c); top += w; if (ogrenildi(H()[k.id])) bil += w; }
  return top ? bil / top : 0;
}

function anaEkran() {
  const o = bugunOzet();
  const b = bugun();
  const dk = Math.floor(b.sec / 60), hedef = S.settings.hedef;
  const h = H(), mod = modAd();
  // Cümle içi modunda deste: cümlesi hazır kartlar
  const desteMi = mod === 'cumle' ? (k => !!k.ex) : cekirdekMi;
  const cekTop = KARTLAR.filter(desteMi).length;
  const cekBas = KARTLAR.filter(k => desteMi(k) && basladi(h[k.id])).length;
  const ogr = KARTLAR.filter(k => ogrenildi(h[k.id])).length;
  const elemeKalan = KARTLAR.filter(k => (mod !== 'cumle' || k.ex) && !h[k.id]).length;
  const seri = seriHesapla();
  const kap = Math.round(kapsama() * 100);
  const sinavlar = ['ex1', 'ex2'].map((k, i) => {
    const t = S.settings[k]; if (!t) return '';
    const g = gunFarki(t);
    if (g < 0) return '';
    const ad = S.settings['ad' + (i + 1)] || `${i + 1}. sınav`;
    return `<span class="cip ${i === 0 || !S.settings.ex1 || gunFarki(S.settings.ex1) < 0 ? 'vurgu' : ''}">${kac(ad)} · ${g === 0 ? 'bugün' : g + ' gün'}</span>`;
  }).join('');
  // son 7 gün
  const gunler = [];
  for (let i = 6; i >= 0; i--) {
    const d = new Date(gunBasi() + 8 * SAAT - i * GUN);
    const key = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
    gunler.push({ dk: Math.round((S.days[key]?.sec || 0) / 60), ad: d.toLocaleDateString('tr-TR', { weekday: 'short' }).slice(0, 3), bugun: i === 0 });
  }
  const enCok = Math.max(hedef, ...gunler.map(g => g.dk));
  const isBitti = o.vadeli.length === 0 && o.yeniKalan === 0;
  const yedekGun = S.backupAt ? Math.floor((Date.now() - S.backupAt) / GUN) : null;
  const yedekUyar = Object.keys(S.cards).length + Object.keys(S.cm).length > 30 && (yedekGun === null || yedekGun >= 7);

  app().innerHTML = `
  <div class="ana">
    <div class="ust-bar">
      <div class="logo">Kelime Defteri<small>YDS 2020–2026</small></div>
      <button class="ikon-btn" data-ayar aria-label="Ayarlar">${SVG.ayar}</button>
    </div>
    ${sinavlar ? `<div class="geri-sayim">${sinavlar}${seri ? `<span class="cip"><span class="seri">${SVG.yaprak}${seri}</span> gün seri</span>` : ''}</div>` : ''}
    <section class="yuzey kahraman">
      <div class="halka">${halkaSvg(dk / hedef)}<div class="ic"><b>${dk}</b><span>/ ${hedef} dk</span></div></div>
      <div class="bugun">
        <span class="etiket mod-etiket">${MODLAR[mod].ad}</span>
        <h2>${isBitti ? 'Bugünlük tamam' : selam()}</h2>
        <p>${isBitti ? 'Yarın yeni tekrarlar gelecek.' : 'Kısa turlar halinde çalış, kaldığın yerden devam edersin.'}</p>
        <div class="sayilar">
          <div><b>${o.vadeli.length}</b><span>tekrar</span></div>
          <div><b>${o.yeniKalan}</b><span>yeni</span></div>
        </div>
      </div>
      ${isBitti
        ? `<button class="btn ikincil tam" data-ekstra>10 yeni kart daha</button>`
        : `<button class="btn birincil tam" data-calis>Çalışmaya başla</button>`}
    </section>
    ${yedekUyar ? `<div class="uyari-serit">${yedekGun === null ? 'Henüz yedek almadın.' : `Son yedek ${yedekGun} gün önce.`}<button data-yedekle>Yedekle</button></div>` : ''}
    <div class="karolar">
      <button class="yuzey karo" data-eleme>
        <span class="k-ikon">${SVG.eleme}</span><b>Hızlı eleme</b>
        <span>${elemeKalan ? `Bildiklerini ayıkla · ${sayiTR(elemeKalan)} kart` : 'Bütün kartlar elendi'}</span>
      </button>
      <button class="yuzey karo" data-modlar>
        <span class="k-ikon">${SVG.modlar}</span><b>Modlar</b>
        <span>${MODLAR[mod].ad} · ${Object.keys(ALISTIRMALAR).length} alıştırma</span>
      </button>
    </div>
    ${LISTELER.length ? `<section class="yuzey listelerim">
      <div class="istat-satir"><b>Listelerim</b><span>Yeni kartlar önce buradan gelir</span></div>
      ${LISTELER.map(L => { const d = listeDurum(L.id); return `
      <button class="liste-satir" data-liste="${L.id}">
        <span class="ls-ad">${kac(L.ad)}</span>
        <span class="ls-say">${sayiTR(d.bas)} / ${sayiTR(d.top)} başlandı</span>
        <span class="cubuk ikili"><i style="width:${(d.bas / d.top) * 100}%"></i><i class="oturan" style="width:${((d.oturdu + d.bil) / d.top) * 100}%"></i></span>
      </button>`; }).join('')}
    </section>` : ''}
    <section class="yuzey istat">
      <div>
        <div class="istat-satir"><b>${mod === 'cumle' ? 'Cümleli kartlar' : 'Çekirdek deste'}</b><span>${sayiTR(cekBas)} / ${sayiTR(cekTop)}</span></div>
        <div class="cubuk"><i style="width:${(cekBas / cekTop) * 100}%"></i></div>
      </div>
      <div>
        <div class="istat-satir"><b>YDS şıklarının %${kap}'${yuzdeEki(kap)}</b><span>${sayiTR(ogr)} kelime oturdu</span></div>
        <div class="cubuk"><i style="width:${kap}%"></i></div>
      </div>
      <div>
        <div class="istat-satir"><b>Son 7 gün</b><span>dakika</span></div>
        <div class="hafta">${gunler.map(g => `<div class="${g.bugun ? 'bugun-g' : ''}"><i class="${g.dk ? '' : 'bos'}" style="height:${g.dk ? Math.max(8, (g.dk / enCok) * 100) : 4}%"></i><span>${g.ad}</span></div>`).join('')}</div>
      </div>
    </section>
    <p class="kaynak-not">Kelimeler ve sıklıklar: Enes Özdemir, <i>YDS İngilizce 2020–2026 Kelime ve Kalıp Tabloları</i> (12 oturum, 960 soru).</p>
  </div>`;
  const a = app();
  $('[data-ayar]', a).onclick = ayarlarAc;
  $('[data-calis]', a)?.addEventListener('click', () => goster('calis'));
  $('[data-ekstra]', a)?.addEventListener('click', () => goster('calis', { ekstra: 10 }));
  $('[data-eleme]', a).onclick = () => goster('eleme');
  $('[data-modlar]', a).onclick = () => goster('modlar');
  $('[data-yedekle]', a)?.addEventListener('click', yedekPaylas);
  $$('[data-liste]', a).forEach(b => b.onclick = () => goster('liste', b.dataset.liste));
  guncellemeGoster();
}
function listeKartlari(id) { return LISTE(id).bolumler.flatMap(b => b.ids).map(i => KART.get(i)).filter(Boolean); }
function listeDurum(id) {
  // Her kart tek bir duruma sayılır: yeni / öğreniliyor / oturdu / biliyorum
  const ks = listeKartlari(id);
  const vadeli = new Set(bugunVadeli().map(k => k.id));
  const d = { top: ks.length, yeni: 0, ogr: 0, oturdu: 0, bil: 0, elenmemis: 0, vade: 0 };
  for (const k of ks) {
    const c = H()[k.id];
    d[kartDurumu(c).s]++;
    if (!c) d.elenmemis++;
    if (vadeli.has(k.id)) d.vade++;
  }
  d.bas = d.ogr + d.oturdu + d.bil;
  return d;
}
function kartDurumu(c) {
  if (!c || c.st === 'n') return { s: 'yeni', ad: 'Yeni' };
  if (c.st === 'k') return { s: 'bil', ad: 'Elendi' };
  if (ogrenildi(c)) return { s: 'oturdu', ad: 'Oturdu' };
  return { s: 'ogr', ad: 'Öğreniliyor' };
}

/* ───────────────────────── Liste ekranı ───────────────────────── */
function listeEkran(id) {
  const L = LISTE(id); if (!L) { goster('ana'); return; }
  const d = listeDurum(id);
  app().innerHTML = `
  <div class="ana liste-ekran">
    <div class="ust-bar">
      <button class="ikon-btn" data-geri-ana aria-label="Geri">${SVG.kapat}</button>
      <div class="logo" style="flex:1">${kac(L.ad)}<small>${sayiTR(d.top)} kelime</small></div>
    </div>
    <div class="geri-sayim filtreler">
      ${[['yeni', 'yeni'], ['ogr', 'öğreniliyor'], ['oturdu', 'oturdu'], ['bil', 'elendi']].map(([s, ad]) =>
        `<button class="cip" data-filtre="${s}" ${d[s] ? '' : 'disabled'}><i class="nokta ${s}"></i>${sayiTR(d[s])} ${ad}</button>`).join('')}
    </div>
    <div class="iki">
      <button class="btn ikincil" data-l-eleme ${d.elenmemis ? '' : 'disabled style="opacity:.5"'}>Hızlı eleme</button>
      <button class="btn birincil" data-l-calis>${d.vade ? `Çalış · ${d.vade} tekrar` : 'Bu listeyi çalış'}</button>
    </div>
    <div class="arama-kutu">
      <input class="arama" type="search" placeholder="Listede ara (İngilizce ya da Türkçe)" data-ara autocomplete="off" autocapitalize="off" spellcheck="false">
      <p class="kucuk-not">Kelimeye dokununca sesli okunur. Yukarıdaki sayılara dokunarak süzebilirsin.</p>
    </div>
    <p class="kucuk-not gizli sonuc-yok" data-sonuc-yok>Sonuç yok.</p>
    <div class="liste-govde" data-govde>
      ${L.bolumler.map(b => `<section class="bolum">
        <div class="etiket bolum-ad">${kac(b.ad)}</div>
        <div class="liste">${b.ids.map(i => { const k = KART.get(i); if (!k) return ''; const ds = kartDurumu(H()[k.id]); return `
          <button class="kelime-satir" data-oku="${kac(k.en)}" data-d="${ds.s}" data-ara-metin="${kac((k.en + ' ' + anlam(k) + ' ' + k.tr).toLocaleLowerCase('tr'))}">
            <i class="nokta ${ds.s}" title="${ds.ad}"></i>
            <span class="ks-en" lang="en">${kac(k.en)}</span>
            <span class="ks-tr">${kac(anlam(k))}</span>
          </button>`; }).join('')}</div>
      </section>`).join('')}
    </div>
  </div>`;
  const a = app();
  $('[data-geri-ana]', a).onclick = () => goster('ana');
  $('[data-l-calis]', a).onclick = () => goster('calis', { liste: id });
  $('[data-l-eleme]', a).onclick = () => d.elenmemis && goster('eleme', id);
  let filtre = null;
  const suz = () => {
    const q = $('[data-ara]', a).value.trim().toLocaleLowerCase('tr');
    let gorunen = 0;
    $$('.kelime-satir', a).forEach(r => {
      const g = (!q || r.dataset.araMetin.includes(q)) && (!filtre || r.dataset.d === filtre);
      r.classList.toggle('gizli', !g); if (g) gorunen++;
    });
    $$('.bolum', a).forEach(b => b.classList.toggle('gizli', !$('.kelime-satir:not(.gizli)', b)));
    $('[data-sonuc-yok]', a).classList.toggle('gizli', gorunen > 0);
  };
  $('[data-ara]', a).oninput = suz;
  $$('[data-filtre]', a).forEach(b => b.onclick = () => {
    filtre = filtre === b.dataset.filtre ? null : b.dataset.filtre;
    $$('[data-filtre]', a).forEach(x => x.classList.toggle('secili', x.dataset.filtre === filtre));
    suz();
  });
}
function selam() {
  const s = new Date().getHours();
  return s < 6 ? 'İyi geceler' : s < 12 ? 'Günaydın' : s < 18 ? 'İyi çalışmalar' : 'İyi akşamlar';
}

/* ───────────────────────── Çalışma oturumu ───────────────────────── */
function kuyrukKur(ekstra = 0, liste = null) {
  const o = bugunOzet();
  // Liste oturumu en az 10 yeni kart getirir; tekrar yığını büyükse günlük sınır geçerli olur
  const adet = ekstra || (liste && o.yigin <= 75 ? Math.max(o.yeniKalan, 10) : o.yeniKalan);
  const yeniler = yeniKartlar(adet, liste);
  // Tanışılıp henüz sorulmamış kartlar (oturum yarıda kaldıysa): yeniden tanıştırmadan ilk soruya
  const h = H();
  const yarim = KARTLAR.filter(k => h[k.id]?.st === 'n' && h[k.id].tn && (h !== S.cm || k.ex) && (!liste || k.ls?.includes(liste))).slice(0, 10);
  const q = yarim.map(k => ({ id: k.id, tur: 'soru', ilk: true }));
  let i = 0, j = 0;
  const v = liste ? o.vadeli.filter(k => k.ls?.includes(liste)) : o.vadeli;
  while (i < v.length || j < yeniler.length) {
    for (let r = 0; r < 3 && i < v.length; r++) q.push({ id: v[i++].id, tur: 'soru' });
    if (j < yeniler.length) q.push({ id: yeniler[j++].id, tur: 'tanis' });
  }
  return q;
}
function calisBasla(opt = {}) {
  OT = { mod: 'normal', liste: opt.liste || null, q: kuyrukKur(opt.ekstra, opt.liste), cevap: 0, dogru: 0, yeni: 0, bas: Date.now(), turBas: 0, takilan: [] };
  if (!OT.q.length) { ozetEkran(true); return; }
  siradaki();
}
/* Alıştırmalar tekrar takvimine yazmaz; yanlışlar aynı turda yeniden gelir. Dakikaya ve seriye sayılır. */
// Zorlandıklarım: yıldızlananlar ve iki modda unutulup henüz sağlamlaşmamış (kararlılık < 21 g) kartlar
const unutuldu = c => (c && c.lapses && c.st !== 'k' && !(c.st === 'r' && c.s >= 21) ? c.lapses : 0);
function zorKartlar() {
  const out = [];
  for (const k of KARTLAR) {
    const y = yildizli(k.id), u = Math.max(unutuldu(S.cards[k.id]), unutuldu(S.cm[k.id]));
    if (y || u) out.push({ k, p: (y ? 100 : 0) + u, y, u });
  }
  return out.sort((a, b) => b.p - a.p);
}
const esHavuz = () => KARTLAR.filter(k => esIpucu(k).length >= 2);
function alistirmaBasla(tur = 'usta') {
  if (tur === 'eslestir') { eslestirBasla(); return; }
  const h = H();
  let sec = [];
  if (tur === 'kaydir') {
    sec = karistir(eslestirAday().sort((a, b) => (h[a.id].due || 0) - (h[b.id].due || 0)).slice(0, 50)).slice(0, TUR_BOYU);
  } else if (tur === 'usta') {
    // Önce sık geçenler, biraz karışık
    sec = karistir(KARTLAR.filter(k => (k.fn || (k.y && !k.ya)) && k.r < 90)).slice(0, TUR_BOYU);
  } else if (tur === 'es') {
    // Önce başlanmış kelimeler, sonra listedeki sırayla yenileri
    const es = esHavuz();
    const bas = karistir(es.filter(k => basladi(h[k.id])));
    const yeni = es.filter(k => !basladi(h[k.id])).sort((a, b) => (a.lo ?? 1e9) - (b.lo ?? 1e9) || a.r - b.r);
    sec = karistir([...bas, ...yeni].slice(0, TUR_BOYU));
  } else if (tur === 'zor') {
    sec = karistir(zorKartlar().slice(0, 40).map(x => x.k)).slice(0, TUR_BOYU);
  }
  OT = { mod: tur, q: sec.map(k => ({ id: k.id, tur: 'soru' })), cevap: 0, dogru: 0, yeni: 0, bas: Date.now(), turBas: 0, takilan: [] };
  if (!OT.q.length) { ozetEkran(true); return; }
  siradaki();
}
function siradaki() {
  if ($('.cumle-blok')) speechSynthesis?.cancel?.();
  if (OT.cevap - OT.turBas >= TUR_BOYU || !OT.q.length) { ozetEkran(!OT.q.length); return; }
  const it = OT.q[0];
  const k = KART.get(it.id);
  if (it.tur === 'tanis') tanisEkran(k);
  else soruEkran(k, soruTipiSec(k, H()[k.id], OT.mod));
}
function ilerlemeHtml(kid, n = OT.cevap - OT.turBas, top = TUR_BOYU) {
  return `<div class="calis-ust">
    <button class="ikon-btn" data-kapat aria-label="Çık">${SVG.kapat}</button>
    <div class="ilerleme"><i style="width:${(n / top) * 100}%"></i></div>
    <span class="sayac">${n}/${top}</span>
    ${kid ? yildizBtn(kid) : ''}
  </div>`;
}
function kartUst(k, ekTip, tanis = false) {
  const lid = tanis && k.ls ? (OT?.liste && k.ls.includes(OT.liste) ? OT.liste : k.ls[0]) : null;
  const bs = tanis ? 0 : basamak(H()[k.id]);
  return `<div class="kart-ust">
    <span class="cip">${kac(tur(k))}</span>
    ${k.do ? `<span class="cip vurgu">${SVG.hedef}YDS'de soruldu</span>` : ''}
    ${lid ? `<span class="cip liste-cip">${kac(LISTE(lid).kisa)}</span>` : ''}
    <span class="soru-tipi sag">${ekTip || (k.n ? `sınavda ${k.n} kez · ${k.s} oturum` : 'listeden')}${basamakHtml(bs)}</span>
  </div>`;
}
// Oturumdan çıkış: liste oturumu listeye, alıştırma Modlar ekranına, çalışma ana sayfaya döner
function oturumdanCik() {
  clearTimeout(OT?.zaman);
  const l = OT?.liste, alis = OT && OT.mod !== 'normal';
  OT = null;
  l ? goster('liste', l) : alis ? goster('modlar') : goster('ana');
}
function calisCerceve(icerik, alt, kid) {
  app().innerHTML = `<div class="calis">${ilerlemeHtml(kid)}<main class="kart-alan">${icerik}</main><footer class="alt">${alt}</footer></div>`;
  tazele();
  $('[data-kapat]').onclick = oturumdanCik;
}

function tanisEkran(k) {
  const detay = [];
  if (k.fn) detay.push(`<span class="cip">İşlev: ${kac(k.fn.join(' / '))}</span>`);
  if (k.y) detay.push(`<span class="cip">Arkasından: ${kac(YAPI[k.y].ad)}</span>`);
  // Önce yalnız İngilizcesi; anlam dokununca açılır, karar düğmeleri ondan sonra gelir.
  // Cümle içi: önce cümle (vurgulu kelimenin anlamı bağlamdan tahmin edilir); dokununca çeviri, kelime ve anlam
  const cumle = cumleli(k);
  calisCerceve(`
    <article class="yuzey kart kapali" data-kart>
      ${kartUst(k, cumle ? 'yeni kart · cümlede' : 'yeni kart', true)}
      ${cumle ? `${cumleBlok(k.ex.o[0])}<p class="cumle-tr gizli" data-ctr>${cumleHtml(k.ex.o[1])}</p>`
        : `<div class="kelime ${k.en.length > 16 ? 'orta' : ''}"><span lang="en">${kac(k.en)}</span>${sesBtn(k.en)}</div>`}
      <div class="ayrac"></div>
      ${cumle ? `<div class="kelime orta gizli" data-ckelime><span lang="en">${kac(k.en)}</span>${sesBtn(k.en)}</div>` : ''}
      <div class="anlam bekliyor" data-anlam>${cumle ? 'İşaretli kelimenin anlamını cümleden tahmin et, sonra dokun.' : 'Anlamını tahmin et, sonra dokun.'}</div>
      <div class="gizli" data-detay>
        ${ikinciHtml(k)}${esHtml(k)}
        ${detay.length ? `<div class="kart-ust">${detay.join('')}</div>` : ''}
        ${!cumle && k.y ? `<div class="ornek-kutu" lang="en">${YAPI[k.y].ornek}</div>` : ''}
        <div class="ipucu">${k.n ? `YDS'de ${k.n} kez geçti${k.dc ? `, ${k.dc} kez doğru cevap oldu` : ''}.` : 'Son 12 YDS\'de geçmedi; listeden geliyor.'}</div>
      </div>
    </article>`,
    `<button class="btn birincil tam" data-ac>Anlamını göster</button>`, k.id);
  const ot = OT;
  if (S.settings.tts) setTimeout(() => { if (OT === ot && OT.q[0]?.id === k.id) oku(cumle ? cumleDuz(k.ex.o[0]) : k.en, $('.ses')); }, 250);
  const ac = () => {
    const kart = $('[data-kart]');
    if (!kart || !kart.classList.contains('kapali')) return;
    etkilesim();
    kart.classList.remove('kapali');
    const a = $('[data-anlam]'); a.textContent = anlam(k); a.classList.remove('bekliyor');
    $$('[data-detay], [data-ctr], [data-ckelime]').forEach(e => e.classList.remove('gizli'));
    $('.alt').innerHTML = `<div class="iki">
      <button class="btn ikincil" data-biliyorum>Zaten biliyordum</button>
      <button class="btn birincil" data-ogren>Öğren</button>
    </div>`;
    tazele();
    tanisKarar(k);
  };
  $('[data-ac]').onclick = ac;
  $('[data-kart]').onclick = e => { if (!e.target.closest('[data-oku]')) ac(); };
  klavye = e => { if (e.key === ' ' || e.key === 'Enter') ac(); };
}
function tanisKarar(k) {
  klavye = e => { if (e.key === '1') $('[data-biliyorum]').click(); else if (e.key === '2' || e.key === 'Enter') $('[data-ogren]').click(); };
  $('[data-ogren]').onclick = () => {
    klavye = null;
    etkilesim();
    OT.q.shift(); OT.yeni++; yeniArtir();
    H()[k.id] = { ...(H()[k.id] || {}), st: 'n', tn: 1, u: Date.now() };
    // ilk soru birkaç kart sonra
    OT.q.splice(Math.min(3, OT.q.length), 0, { id: k.id, tur: 'soru', ilk: true });
    kaydet(); siradaki();
  };
  $('[data-biliyorum]').onclick = () => {
    klavye = null;
    etkilesim();
    OT.q.shift(); yeniArtir();
    biliniyorIsaretle(k.id);
    kaydet(); siradaki();
  };
}
function biliniyorIsaretle(id) {
  const now = Date.now();
  const yokla = Math.random() < 0.15; // bir kısmını birkaç gün içinde yokla
  H()[id] = { st: 'k', due: gunBasi(now) + (yokla ? 2 + Math.floor(Math.random() * 5) : 90) * GUN, u: now, ...(yokla ? { pr: 1 } : {}) };
}

function soruEkran(k, tip) {
  const it = OT.q[0];
  if (it.ilk && OT.mod === 'normal') tip = cumleli(k) ? 'canlam' : 'en2tr';
  if (CUMLE_TIP.has(tip) && !k.ex) tip = 'en2tr';
  if (tip === 'cevir' || tip === 'ccevir') { cevirEkran(k, tip === 'ccevir'); return; }
  const s = soruKur(k, tip);
  const c = H()[k.id];
  let ust, govde;
  const yoklama = c?.st === 'k' && OT.mod === 'normal' ? 'yoklama · ' : '';
  if (tip === 'canlam') {
    ust = kartUst(k, yoklama + 'işaretli kelimenin anlamı?');
    govde = cumleBlok(k.ex.o[0]);
  } else if (tip === 'cbosluk') {
    ust = kartUst(k, yoklama + 'boşluğa uygun olanı seç');
    // Ses düğmesi baştan yer tutar (cevaptan sonra açılınca cümle satırları kaymasın)
    govde = `<div class="cumle-blok"><p class="cumle soru-cumle" lang="en" data-cumle>${cumleHtml(k.ex.s[0])}</p><button class="ses bekle" aria-label="Cümleyi sesli oku" aria-hidden="true" tabindex="-1">${SVG.ses}</button></div>`;
  } else if (tip === 'en2tr') {
    ust = kartUst(k, yoklama + 'anlamını seç');
    govde = `<div class="kelime ${k.en.length > 16 ? 'orta' : ''}"><span lang="en">${kac(k.en)}</span>${sesBtn(k.en)}</div>`;
  } else if (tip === 'tr2en' || tip === 'set') {
    ust = kartUst(k, tip === 'set' ? `${yoklama}gerçek YDS şıkları · ${kac(s.set.o)} · ${s.set.q}. soru` : yoklama + 'İngilizcesini seç');
    govde = `<div class="anlam soru">${kac(anlam(k))}</div>`;
  } else if (tip === 'bosluk') {
    const kok = s.kok.includes('___') ? s.kok : `${s.kok} ___`;
    ust = kartUst(k, k.t === 9 ? 'kalıbı tamamla' : k.t === 8 ? 'eşdizimi tamamla' : k.t === 4 ? 'parçacığı seç' : 'edatı seç');
    govde = `<div class="boslukta" lang="en">${kac(kok).replace('___', '<span class="bosluk">?</span>')}</div><div class="ipucu">${kac(k.tr)}</div>`;
  } else if (tip === 'islev') {
    ust = kartUst(k, 'bu bağlacın işlevi?');
    govde = `<div class="kelime"><span lang="en">${kac(k.en)}</span>${sesBtn(k.en)}</div>`;
  } else if (tip === 'yapi') {
    ust = kartUst(k, 'arkasından ne gelir?');
    govde = `<div class="kelime"><span lang="en">${kac(k.en)}</span><span style="color:var(--muted);font-weight:400">+ …</span></div>`;
  } else if (tip === 'es') {
    ust = kartUst(k, 'bunlarla yakın anlamlı olan?');
    govde = `<div class="es-ipucu" lang="en">${s.ipucu.map(e => `<span>${kac(e)}</span>`).join('')}</div>`;
  } else if (tip === 'es2') {
    ust = kartUst(k, 'yakın anlamlısı hangisi?');
    govde = `<div class="kelime ${k.en.length > 16 ? 'orta' : ''}"><span lang="en">${kac(k.en)}</span>${sesBtn(k.en)}</div><div class="ipucu">${kac(anlam(k))}</div>`;
  }
  // Yanlış şıkların anlamı: İngilizce şıkta Türkçesi, Türkçe şıkta İngilizcesi
  const sikAnlam = o => (!o.x || o.d ? '' : o.en ? anlam(o.x) : o.x.en);
  const harf = 'ABCDE';
  calisCerceve(`
    <article class="yuzey kart">
      ${ust}
      ${govde}
      <div class="secenekler">
        ${s.secenekler.map((o, i) => { const a = sikAnlam(o); return `<button class="secenek" data-i="${i}"${o.en ? ' lang="en"' : ''}><span class="harf">${s.harfli ? (s.harfler || harf)[i] : i + 1}</span><span class="sec-metin">${kac(o.m)}${a ? `<small class="sec-anlam gizli" lang="${o.en ? 'tr' : 'en'}">${kac(a)}</small>` : ''}</span></button>`; }).join('')}
      </div>
    </article>`, `<div data-alt></div>`, k.id);
  const bas = Date.now();
  const dugmeler = $$('.secenek');
  const kutu = $('.secenekler');
  const anlamVar = $$('.sec-anlam').length > 0;
  // İşlev ve yapı sorularında şıklar Türkçe karşılığı göstermez: cevaptan sonra bağlacın kartı açılır
  const baglacSoru = tip === 'islev' || tip === 'yapi';
  const cumleSoru = tip === 'canlam' || tip === 'cbosluk';
  // Cevaptan sonra cümlenin hemen altında çevirisi (+ yanlışta kelimenin anlamı, boşluk sorusunda not).
  // Boşluk sorusunda cümle cevapla dolar ve sesli okunabilir.
  const cumleAc = (dogru, o) => {
    const cb = tip === 'cbosluk';
    if (cb) {
      const [en, , a] = k.ex.s;
      $('[data-cumle]').innerHTML = cumleHtml(en, a);
      const b = $('.cumle-blok .ses.bekle');
      b.dataset.oku = cumleDuz(en, a); b.classList.remove('bekle'); b.removeAttribute('aria-hidden'); b.removeAttribute('tabindex');
    }
    const secilen = dogru ? '' : cb ? `<b lang="en">${kac(o.m)}</b>${o.x ? ` — ${kac(anlam(o.x))}` : ''}` : `${kac(o.m)} = <b lang="en">${kac(o.x.en)}</b>`;
    $('.cumle-blok').insertAdjacentHTML('afterend', `<div class="c-bilgi">${cumleTr(cb ? k.ex.s[1] : k.ex.o[1])}
      ${dogru ? '' : `<div class="ipucu"><b lang="en">${kac(k.en)}</b> — ${kac(anlam(k))}<br>Senin seçtiğin: ${secilen}</div>`}${cb ? cumleNot(k) : ''}</div>`);
  };
  // Küçük ekranda E şıkkı için aşağı kaydırıldıysa cümle ve çevirisi yeniden görünsün (alt düğme çizildikten sonra)
  const cumleyeKaydir = () => requestAnimationFrame(() => $('.c-bilgi')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }));
  let cevapAni = 0;
  const anlamlariAc = () => { $$('.sec-anlam').forEach(e => e.classList.remove('gizli')); kutu.classList.remove('acilir'); };
  const devamDugmesi = () => { $('[data-alt]').innerHTML = `<button class="btn birincil tam" data-devam>Devam</button>`; $('[data-devam]').onclick = devam; };
  // Cevaptan sonra bir şıkka dokunmak şıkların anlamlarını açar ve kendiliğinden geçişi durdurur.
  // pointerdown'da yakalanır: parmak kalkmadan yeni soru çizilip dokunuş ona gitmesin.
  const anlamIstegi = () => {
    if (!kutu.classList.contains('kilit') || !kutu.classList.contains('acilir') || Date.now() - cevapAni < 300) return;
    clearTimeout(OT.zaman); anlamlariAc(); devamDugmesi();
  };
  (cumleSoru ? $('.kart') : kutu).addEventListener('pointerdown', anlamIstegi);
  const sec = i => {
    if (kutu.classList.contains('kilit')) { anlamIstegi(); return; }
    etkilesim();
    cevapAni = Date.now();
    kutu.classList.add('kilit');
    if (anlamVar || baglacSoru || cumleSoru) kutu.classList.add('acilir');
    const o = s.secenekler[i];
    const sure = (Date.now() - bas) / 1000;
    dugmeler.forEach((b, j) => {
      if (s.secenekler[j].d) b.classList.add('dogru');
      else if (j === i) b.classList.add('yanlis');
      else b.classList.add('soluk');
    });
    const dogru = !!o.d;
    // Düşünme süresi sınırı: cümle soruları önce okunur (boşluk sorusunda cümlenin uzunluğuna göre)
    const sinir = tip === 'cbosluk' ? 8 + 0.5 * k.ex.s[0].split(/\s+/).length : tip === 'canlam' ? 14 : tip === 'set' || tip === 'yapi' || tip === 'es' ? 12 : 8;
    const g = !dogru ? 1 : sure > sinir ? 2 : 3;
    const sonuc = sonucIsle(k, g, dogru);
    const altEl = $('[data-alt]');
    if (cumleSoru) cumleAc(dogru, o);
    if (dogru) {
      if (tip !== 'bosluk' && tip !== 'islev' && tip !== 'yapi') S.settings.tts && oku(tip === 'cbosluk' ? k.ex.s[2].replace(/ \/ /g, ', ') : k.en);
      const yukseldi = sonuc && sonuc.once > 0 && sonuc.sonra > sonuc.once;
      const metin = (g === 2 ? 'Doğru · biraz düşündün' : 'Doğru') + (yukseldi ? ` · ${sonuc.sonra}. basamak` : '');
      altEl.innerHTML = `<button class="geri-bildirim iyi" data-devam>${SVG.tik}<span>${metin}</span>${yukseldi ? basamakHtml(sonuc.sonra) : ''}</button>`;
      $('[data-devam]').onclick = devam;
      // İlk kez: şıklara dokunulabileceği bir kez söylenir, o soruda kendiliğinden geçilmez
      if (anlamVar && !S.ipucu?.sik) {
        S.ipucu = { ...(S.ipucu || {}), sik: 1 }; kaydet();
        $('.kart').insertAdjacentHTML('beforeend', `<p class="kucuk-not ipucu-sik">İpucu: cevaptan sonra şıklara dokunursan anlamları açılır.</p>`);
      } else if (tip !== 'cbosluk') OT.zaman = setTimeout(() => { otoGecis = true; devam(); }, baglacSoru ? 2200 : tip === 'canlam' ? 2600 : g === 2 || yukseldi ? 1300 : 750);
      // Boşluk sorusunda kendiliğinden geçilmez: çeviri ve not okunsun
      if (baglacSoru) { $('.kart').insertAdjacentHTML('beforeend', `<div class="ayrac"></div>${baglacBilgi(k)}`); bilgiyeKaydir(); }
      if (cumleSoru) cumleyeKaydir();
    } else {
      anlamlariAc();
      const ek = baglacSoru ? baglacBilgi(k) :
        tip === 'es' || tip === 'es2' ? `<div class="ipucu"><b lang="en">${kac(k.en)}</b> — ${kac(anlam(k))}</div>${esHtml(k)}` :
        `<div class="ipucu"><b lang="en">${kac(k.en)}</b> — ${kac(anlam(k))}</div>`;
      if (!cumleSoru) $('.kart').insertAdjacentHTML('beforeend', `<div class="ayrac"></div>${ek}`);
      devamDugmesi();
      if (baglacSoru) bilgiyeKaydir();
      if (cumleSoru) cumleyeKaydir();
      S.settings.tts && tip !== 'yapi' && tip !== 'islev' && oku(k.en);
    }
  };
  dugmeler.forEach((b, i) => b.onclick = () => sec(i));
  const harfTus = s.harfli ? (s.harfler || harf).toLowerCase() : '';
  klavye = e => {
    let n = parseInt(e.key, 10);
    if (harfTus && e.key.length === 1 && harfTus.includes(e.key.toLowerCase())) n = harfTus.indexOf(e.key.toLowerCase()) + 1;
    if (n >= 1 && n <= dugmeler.length) sec(n - 1); else if ((e.key === 'Enter' || e.key === ' ') && $('[data-devam]')) $('[data-devam]').click();
  };
}

// Küçük ekranda şıkların altına eklenen bilgi görünür olsun
const bilgiyeKaydir = () => $('.baglac-bilgi')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
// Bağlacın Türkçe karşılığı, işlevi ve arkasından gelen yapı (+ yapı örneği)
function baglacBilgi(k) {
  const cip = [k.fn && `İşlev: ${k.fn.join(' / ')}`, k.y && `Arkasından: ${YAPI[k.y].ad}`].filter(Boolean);
  // Yapı örneği yalnız bu bağlacın kendi örneğiyse (başka bağlacın örneği kafa karıştırır)
  const ornek = k.y && YAPI[k.y].ornek.toLowerCase().includes('<b>' + k.en.toLowerCase()) ? YAPI[k.y].ornek : '';
  return `<div class="baglac-bilgi"><div class="bb-anlam"><b lang="en">${kac(k.en)}</b> = ${kac(anlam(k))}</div>
    ${cip.length ? `<div class="kart-ust">${cip.map(c => `<span class="cip">${kac(c)}</span>`).join('')}</div>` : ''}
    ${ornek ? `<div class="ornek-kutu" lang="en">${ornek}</div>` : ''}</div>`;
}

/* "Hatırlıyor musun?" (kendini puanlama), kaydırmalı: kartı sağa at = bildim, sola at = bilemedim, dokun = anlamı; "Zor" ortada.
   Oturmuş kartın tekrarında ve "Kaydırarak tekrar" alıştırmasında. Cümle içi modunda öğretme cümlesiyle. */
function cevirEkran(k, cumle = false) {
  calisCerceve(`
    <article class="yuzey kart kaydir-kart" data-surukle>
      <span class="damga sag">Bildim</span><span class="damga sol">Bilemedim</span>
      ${kartUst(k, 'hatırlıyor musun?')}
      ${cumle ? cumleBlok(k.ex.o[0]) : `<div class="kelime ${k.en.length > 16 ? 'orta' : ''}"><span lang="en">${kac(k.en)}</span>${sesBtn(k.en)}</div>`}
      <div class="ayrac"></div>
      <div class="anlam bekliyor" data-anlam>${cumle ? 'İşaretli kelimenin anlamını düşün · dokun: göster' : 'Anlamını düşün · dokun: göster'}</div>
    </article>`,
    `<div class="eleme-btns kaydir-btns">
      <button class="btn bilmiyorum" data-sol>Bilemedim</button>
      <button class="btn ikincil" data-zor>Zor</button>
      <button class="btn biliyorum" data-sag>Bildim</button>
    </div>
    <div class="kucuk-not" style="text-align:center">Sağa kaydır: bildim · sola: bilemedim · dokun: anlamı</div>`, k.id);
  const ot = OT;
  const kart = $('[data-surukle]');
  let acik = false, kilit = false;
  const anlamAc = () => {
    if (acik) return;
    acik = true; etkilesim();
    const a = $('[data-anlam]', kart); a.textContent = anlam(k); a.classList.remove('bekliyor');
    a.insertAdjacentHTML('afterend', ikinciHtml(k) + esHtml(k));
    if (cumle) $('.cumle-blok', kart).insertAdjacentHTML('afterend', cumleTr(k.ex.o[1]));
  };
  const damgaSag = $('.damga.sag', kart), damgaSol = $('.damga.sol', kart);
  const karar = g => {
    if (kilit || OT !== ot) return; // çift dokunma aynı kartı iki kez saymasın
    kilit = true; klavye = null;
    etkilesim();
    const acikti = acik;
    sonucIsle(k, g, g > 1);
    // Anlamına bakmadan "bilemedim" denirse önce anlamı gösterilir (öğrenmeden geçilmesin)
    if (g === 1 && !acikti) {
      anlamAc();
      kart.style.transition = 'transform .25s var(--ease)'; kart.style.transform = '';
      damgaSag.style.opacity = damgaSol.style.opacity = 0;
      $('.alt').innerHTML = `<button class="btn birincil tam" data-devam>Devam</button>`;
      tazele();
      $('[data-devam]').onclick = devam;
      klavye = e => { if (e.key === 'Enter' || e.key === ' ') devam(); };
      $('.kart-alan').scrollTop = 0;
      return;
    }
    const sag = g > 1;
    (sag ? damgaSag : damgaSol).style.opacity = 1;
    kart.style.transition = 'transform .28s ease-out, opacity .28s';
    kart.style.transform = g === 2 ? 'translateY(-30%) scale(.9)' : `translateX(${sag ? 130 : -130}%) rotate(${sag ? 14 : -14}deg)`;
    kart.style.opacity = '0';
    setTimeout(() => { if (OT === ot) devam(); }, 220);
  };
  $('[data-sag]').onclick = () => karar(3);
  $('[data-sol]').onclick = () => karar(1);
  $('[data-zor]').onclick = () => karar(2);
  klavye = e => {
    if (e.key === 'ArrowRight' || e.key === '3') karar(3); else if (e.key === 'ArrowLeft' || e.key === '1') karar(1);
    else if (e.key === 'ArrowUp' || e.key === '2') karar(2); else if (e.key === ' ' || e.key === 'Enter') anlamAc();
  };
  // Sürükleme (kenardan başlayan dokunuşlar Safari'nin geri hareketine bırakılır; ses düğmesi sürüklemez)
  let x0 = null, y0 = 0, dx = 0, id = null;
  kart.addEventListener('pointerdown', e => {
    if (kilit || e.target.closest('button') || e.clientX < 24 || e.clientX > innerWidth - 24) return;
    if (Date.now() - cizimAni < korumaSuresi) return; // önceki ekrandan kalan dokunuş
    x0 = e.clientX; y0 = e.clientY; dx = 0; id = e.pointerId; kart.setPointerCapture(id); kart.style.transition = 'none';
  });
  kart.addEventListener('pointermove', e => {
    if (x0 === null || e.pointerId !== id) return;
    dx = e.clientX - x0;
    kart.style.transform = `translateX(${dx}px) rotate(${dx / 22}deg)`;
    damgaSag.style.opacity = clamp(dx / 90, 0, 1); damgaSol.style.opacity = clamp(-dx / 90, 0, 1);
  });
  const birak = e => {
    if (x0 === null || e.pointerId !== id) return;
    const dy = Math.abs(e.clientY - y0);
    x0 = null;
    if (Math.abs(dx) > 90) { karar(dx > 0 ? 3 : 1); return; }
    kart.style.transition = 'transform .25s var(--ease)'; kart.style.transform = ''; damgaSag.style.opacity = damgaSol.style.opacity = 0;
    if (Math.abs(dx) < 8 && dy < 8) anlamAc();
  };
  kart.addEventListener('pointerup', birak);
  kart.addEventListener('pointercancel', birak);
}

/** Cevabı işler. Çalışma modunda kartı planlar ve basamağın önceki/sonraki değerini döndürür. */
function sonucIsle(k, g, dogru) {
  OT.cevap++; if (dogru) OT.dogru++;
  OT.q.shift();
  OT.takilan ||= [];
  if (!dogru && !OT.takilan.includes(k.id)) OT.takilan.push(k.id);
  if (OT.mod !== 'normal') { alistirmaSay(); if (!dogru) OT.q.splice(Math.min(4, OT.q.length), 0, { id: k.id, tur: 'soru' }); return null; }
  const h = H();
  const now = Date.now();
  const c = h[k.id];
  const b = bugun();
  if (c?.st === 'k') { // yoklama
    if (dogru) { h[k.id] = { ...c, due: gunBasi(now) + 120 * GUN, u: now }; delete h[k.id].pr; }
    else {
      h[k.id] = { st: 'n', fl: 1, u: now };
      // komşu elenmiş kartları yarın yokla
      const komsu = KARTLAR.filter(x => x.g === k.g && h[x.id]?.st === 'k' && Math.abs(x.r - k.r) < 40).sort((a, b) => Math.abs(a.r - k.r) - Math.abs(b.r - k.r)).slice(0, 5);
      for (const x of komsu) h[x.id] = { ...h[x.id], due: gunBasi(now) + GUN, pr: 1, u: now };
      OT.q.splice(Math.min(2, OT.q.length), 0, { id: k.id, tur: 'tanis' });
    }
    dogru ? b.ok++ : b.r++;
    kaydet(); return null;
  }
  const once = basamak(c);
  const { n } = planla(c && c.s ? c : null, g, now);
  if (c && !c.s) n.reps = 1; // tanışmadan sonraki ilk soru
  h[k.id] = n;
  dogru ? b.ok++ : b.r++;
  if (n.st === 'l') OT.q.splice(Math.min(g === 1 ? 3 : 7, OT.q.length), 0, { id: k.id, tur: 'soru' });
  kaydet();
  return { once, sonra: basamak(n) };
}
function devam() { if (!OT) return; clearTimeout(OT.zaman); klavye = null; siradaki(); }

function takilanHtml() {
  const tk = (OT.takilan || []).map(id => KART.get(id)).filter(Boolean);
  if (!tk.length) return '';
  return `<section class="yuzey takilan">
    <div class="istat-satir"><b>Takıldıkların</b><span>dokun: sesli · ☆: zorlandıklarım</span></div>
    ${tk.slice(0, 8).map(k => `<div class="tk-satir">
      <button class="tk-ses" data-oku="${kac(k.en)}"><span class="tk-en" lang="en">${kac(k.en)}</span><span class="tk-tr">${kac(anlam(k))}</span></button>
      ${yildizBtn(k.id)}
    </div>`).join('')}
    ${tk.length > 8 ? `<p class="kucuk-not">+${tk.length - 8} kelime daha</p>` : ''}
  </section>`;
}
function ozetEkran(bitti) {
  const n = OT.cevap - OT.turBas;
  const dk = Math.max(1, Math.round((Date.now() - OT.bas) / DK));
  const oran = OT.cevap ? Math.round((OT.dogru / OT.cevap) * 100) : 0;
  const alis = OT.mod !== 'normal';
  const kalan = OT.q.length;
  const bosMetin = OT.mod === 'zor' ? 'Henüz zorlandığın kelime yok. Çalışırken üstteki ☆ ile işaretleyebilirsin; unuttuğun kelimeler de buraya kendiliğinden gelir.'
    : OT.mod === 'eslestir' ? 'Eşleştirme için önce birkaç kelime öğren.' : 'Bu alıştırma için henüz kelime yok.';
  kaydet(true);
  app().innerHTML = `
  <div class="ozet">
    <div class="rozet-buyuk">${bitti ? SVG.kupa : SVG.tik}</div>
    <h2>${alis ? (!OT.cevap ? ALISTIRMALAR[OT.mod] : bitti ? 'Alıştırma bitti' : 'Tur bitti') : bitti ? (OT.liste ? 'Bu listede şimdilik bu kadar' : OT.cevap ? 'Bugünlük tamam' : 'Şimdilik çalışılacak kart yok') : 'Tur bitti'}</h2>
    <p>${alis ? (!OT.cevap ? bosMetin : bitti ? 'Takvime yazılmadı; istersen yeni bir tur başlat.' : `${kalan} soru daha var.`) : bitti ? (OT.liste ? 'Bu listenin tekrarları zamanı gelince gelecek.' : 'Tekrarlar zamanı gelince kendiliğinden gelecek.') : `${kalan} kart daha var. Kısa bir mola da iyi gelir.`}</p>
    ${OT.cevap ? `<div class="ozet-izgara">
      <div class="yuzey"><b>${n || OT.cevap}</b><span>${OT.mod === 'eslestir' ? 'kelime' : 'cevap'}</span></div>
      <div class="yuzey"><b>%${oran}</b><span>${OT.mod === 'eslestir' ? 'ilk denemede' : OT.mod === 'kaydir' ? 'bildim' : 'doğru'}</span></div>
      <div class="yuzey"><b>${alis ? dk : OT.yeni}</b><span>${alis ? 'dakika' : 'yeni kelime'}</span></div>
    </div>` : ''}
    <div class="btns">
      ${!bitti ? `<button class="btn birincil tam" data-devam>Devam et</button>` : alis ? (OT.cevap ? `<button class="btn birincil tam" data-yeni>Yeni tur</button>` : '') : `<button class="btn birincil tam" data-ekstra>10 yeni kart daha</button>`}
      ${bitti && !alis ? `<button class="btn ikincil tam" data-eleme>Hızlı eleme</button>` : ''}
      <button class="btn sade tam" data-ana>${OT.liste ? 'Listeye dön' : alis ? 'Modlara dön' : 'Ana sayfa'}</button>
    </div>
    ${takilanHtml()}
  </div>`;
  tazele();
  $('[data-devam]')?.addEventListener('click', () => { OT.turBas = OT.cevap; OT.takilan = []; siradaki(); });
  const mod = OT.mod;
  $('[data-yeni]')?.addEventListener('click', () => goster('alistirma', mod));
  const liste = OT.liste;
  $('[data-ekstra]')?.addEventListener('click', () => goster('calis', { ekstra: 10, liste }));
  $('[data-eleme]')?.addEventListener('click', () => goster('eleme', liste));
  $('[data-ana]').onclick = () => { OT = null; liste ? goster('liste', liste) : alis ? goster('modlar') : goster('ana'); };
  klavye = e => { if (e.key === 'Enter') ($('[data-devam]') || $('[data-yeni]') || $('[data-ana]')).click(); };
}

/* ───────────────────────── Modlar ───────────────────────── */
function modBilgi(m) {
  const h = hafiza(m), son = gunBasi() + GUN;
  let bas = 0, vade = 0;
  for (const id in h) { const c = h[id]; if (!KART.has(id) || !basladi(c) || (m === 'cumle' && !KART.get(id).ex)) continue; bas++; if (c.due < son) vade++; }
  return { bas, vade, hazir: m === 'klasik' || CUMLE_SAY > 0 };
}
function modlarEkran() {
  const aktif = modAd();
  const zor = zorKartlar(), zy = zor.filter(x => x.y).length, zu = zor.filter(x => x.u).length;
  const eslesir = eslestirAday().length;
  const modKart = m => { const b = modBilgi(m), sec = m === aktif; return `
    <button class="yuzey karo mod-kart ${sec ? 'secili' : ''}" data-mod="${m}" ${b.hazir ? '' : 'disabled'} aria-pressed="${sec}">
      <span class="mk-ust"><span class="k-ikon">${SVG[m]}</span>${sec ? `<span class="mk-tik">${SVG.tik}</span>` : ''}</span>
      <b>${MODLAR[m].ad}</b>
      <span>${MODLAR[m].aciklama}</span>
      <span class="mk-say">${!b.hazir ? 'Hazırlanıyor · cümleler yazılıyor' : m === 'cumle' ? `${sayiTR(b.vade)} tekrar · ${sayiTR(b.bas)}/${sayiTR(CUMLE_SAY)} kelime` : `${sayiTR(b.vade)} tekrar · ${sayiTR(b.bas)} başladı`}</span>
    </button>`; };
  const karo = (t, ikon, alt, kapali) => `<button class="yuzey karo" data-alis="${t}" ${kapali ? 'disabled' : ''}><span class="k-ikon">${ikon}</span><b>${ALISTIRMALAR[t]}</b><span>${alt}</span></button>`;
  app().innerHTML = `
  <div class="ana modlar">
    <div class="ust-bar">
      <button class="ikon-btn" data-geri-ana aria-label="Geri">${SVG.kapat}</button>
      <div class="logo" style="flex:1">Modlar<small>Seçtiğin mod ana sayfaya gelir</small></div>
    </div>
    <div class="bolum-bas"><span class="etiket">Çalışma modları</span><span class="kucuk-not">Her modun kendi tekrar takvimi var</span></div>
    <div class="karolar">${modKart('klasik')}${modKart('cumle')}</div>
    <div class="bolum-bas"><span class="etiket">Alıştırmalar</span><span class="kucuk-not">Takvime yazılmaz; dakikana ve serine sayılır</span></div>
    <div class="karolar">
      ${karo('kaydir', SVG.kaydir, eslesir ? `${sayiTR(eslesir)} kelime · sağa bildim, sola bilemedim` : 'Önce birkaç kelime öğren', !eslesir)}
      ${karo('usta', SVG.bag, 'although mı, despite mı? İşlev ve yapı')}
      ${karo('es', SVG.esanlam, `${sayiTR(esHavuz().length)} kelime · yakın anlamlıyı bul`)}
      ${karo('eslestir', SVG.eslestir, eslesir >= 5 ? 'Son öğrendiklerinle beşli eşleştir' : 'Önce birkaç kelime öğren', eslesir < 5)}
      ${karo('zor', SVG.yildizCizgi, zor.length ? `☆ ${sayiTR(zy)} · unutulan ${sayiTR(zu)}` : 'Henüz yok · çalışırken ☆ ile işaretle')}
    </div>
  </div>`;
  const a = app();
  $('[data-geri-ana]', a).onclick = () => goster('ana');
  $$('[data-mod]', a).forEach(b => b.onclick = () => { S.settings.mod = b.dataset.mod; kaydet(true); goster('ana'); });
  $$('[data-alis]', a).forEach(b => b.onclick = () => goster('alistirma', b.dataset.alis));
  tazele();
}

/* ───────────────────────── Eşleştirme ───────────────────────── */
// Etkin modda öğrenilmekte olan kartlar, en son çalışılan önce
function eslestirAday() {
  const h = H();
  return KARTLAR.filter(k => { const c = h[k.id]; return c && (c.st === 'l' || c.st === 'r'); })
    .sort((a, b) => (h[b.id].last || 0) - (h[a.id].last || 0));
}
// Kısa anlam: ilk bir-iki öbek (uzunluk farkı cevabı ele vermesin)
const kisaAnlam = k => { const p = anlam(k).split(/[;,]/).map(x => x.trim()).filter(Boolean); let t = p[0] || anlam(k); if (p[1] && (t + ', ' + p[1]).length <= 30) t += ', ' + p[1]; return t; };
function eslestirBasla() {
  const kalan = karistir(eslestirAday().slice(0, 40));
  // Bir grupta aynı ya da örtüşen anlamlı, eş anlamlı kelimeler bulunmaz
  const uyar = (x, grup) => grup.every(y => y.en.toLowerCase() !== x.en.toLowerCase() && !anlamOrtak(tumAnlam(x), tumAnlam(y)) && !esMi(x, y) && kisaAnlam(x) !== kisaAnlam(y));
  const gruplar = [];
  while (gruplar.length < 4 && kalan.length) {
    const grup = [];
    for (let i = 0; i < kalan.length && grup.length < 5;) { if (uyar(kalan[i], grup)) grup.push(...kalan.splice(i, 1)); else i++; }
    if (grup.length < 3) break;
    gruplar.push(grup);
  }
  OT = { mod: 'eslestir', gruplar, gi: 0, q: [], cevap: 0, dogru: 0, yeni: 0, bas: Date.now(), turBas: 0, takilan: [], hata: new Set(), top: gruplar.reduce((t, g) => t + g.length, 0) };
  if (!gruplar.length) { ozetEkran(true); return; }
  eslestirCiz();
}
function eslestirCiz() {
  const grup = OT.gruplar[OT.gi];
  const sol = karistir(grup.slice()), sag = karistir(grup.slice());
  app().innerHTML = `<div class="calis">${ilerlemeHtml(null, OT.cevap, OT.top)}
    <main class="kart-alan"><article class="yuzey kart eslestir-kart">
      <div class="kart-ust"><span class="cip">${OT.gi + 1}. grup / ${OT.gruplar.length}</span><span class="soru-tipi sag">eşleştir</span></div>
      <div class="es-izgara">
        <div class="es-sutun">${sol.map(k => `<button class="es-oge" data-taraf="en" data-id="${kac(k.id)}" lang="en" aria-pressed="false">${kac(k.en)}</button>`).join('')}</div>
        <div class="es-sutun">${sag.map(k => `<button class="es-oge" data-taraf="tr" data-id="${kac(k.id)}" aria-pressed="false">${kac(kisaAnlam(k)).replace(/\//g, "/<wbr>")}</button>`).join('')}</div>
      </div>
    </article></main>
    <footer class="alt"><p class="kucuk-not" style="text-align:center;margin:0">Bir kelimeye, sonra anlamına dokun.</p></footer></div>`;
  tazele();
  $('[data-kapat]').onclick = oturumdanCik;
  let secili = null, kilit = false;
  $$('.es-oge').forEach(b => b.onclick = () => {
    if (kilit || b.classList.contains('tamam')) return;
    etkilesim();
    const isaretle = (x, v) => { x.classList.toggle('secili', v); x.setAttribute('aria-pressed', v); };
    if (!secili || secili.dataset.taraf === b.dataset.taraf) {
      if (secili === b) { isaretle(b, false); secili = null; return; }
      if (secili) isaretle(secili, false);
      secili = b; isaretle(b, true);
      if (b.dataset.taraf === 'en' && S.settings.tts) oku(KART.get(b.dataset.id).en);
      return;
    }
    const a = secili; secili = null; isaretle(a, false);
    if (a.dataset.id === b.dataset.id) {
      for (const x of [a, b]) { x.classList.add('tamam'); x.disabled = true; }
      OT.cevap++; if (!OT.hata.has(a.dataset.id)) OT.dogru++;
      alistirmaSay();
      $('.ilerleme i').style.width = `${(OT.cevap / OT.top) * 100}%`; $('.calis-ust .sayac').textContent = `${OT.cevap}/${OT.top}`;
      if (!$('.es-oge:not(.tamam)')) {
        kilit = true;
        const ot = OT;
        OT.zaman = setTimeout(() => { if (OT !== ot) return; OT.gi++; OT.gi < OT.gruplar.length ? eslestirCiz() : ozetEkran(true); }, 550);
      }
    } else {
      // Yanlış eşleşme: iki kelime de takıldıkların listesine girer
      for (const id of [a.dataset.id, b.dataset.id]) { OT.hata.add(id); if (!OT.takilan.includes(id)) OT.takilan.push(id); }
      a.classList.add('yanlis'); b.classList.add('yanlis'); kilit = true;
      setTimeout(() => { a.classList.remove('yanlis'); b.classList.remove('yanlis'); kilit = false; }, 450);
    }
  });
}

/* ───────────────────────── Hızlı eleme ───────────────────────── */
let ELEME = null;
function elemeEkran(listeId = null) {
  // Henüz hiç görülmemiş kartlar, çalışma sırasıyla (liste kelimeleri önce)
  const liste = yeniKartlar(100000, listeId).filter(k => !H()[k.id]);
  ELEME = { liste, listeId, i: 0, elenen: 0, kalan: 0, gecmis: [] };
  elemeCiz();
}
function elemeCiz() {
  const { liste, i } = ELEME;
  const k = liste[i], k2 = liste[i + 1];
  if (!k) {
    const l = ELEME.listeId; klavye = null; ELEME = null;
    app().innerHTML = `<div class="ozet"><div class="rozet-buyuk">${SVG.kupa}</div><h2>Eleme bitti</h2><p>${l ? 'Bu listedeki bütün kartlara baktın.' : 'Bütün kartlara baktın.'}</p><div class="btns"><button class="btn birincil tam" data-ana>${l ? 'Listeye dön' : 'Ana sayfa'}</button></div></div>`;
    $('[data-ana]').onclick = () => l ? goster('liste', l) : goster('ana'); return;
  }
  ELEME.kilit = false;
  const kartHtml = (k, arka) => `<article class="yuzey eleme-kart ${arka ? 'arka' : ''}" ${arka ? '' : 'data-surukle'}>
      <span class="damga sag">Biliyorum</span><span class="damga sol">Öğreneceğim</span>
      <div class="kart-ust" style="justify-content:center"><span class="cip">${kac(tur(k))}</span>${k.do ? `<span class="cip vurgu">${SVG.hedef}YDS'de soruldu</span>` : ''}</div>
      <div class="kelime ${k.en.length > 16 ? 'orta' : ''}"><span lang="en">${kac(k.en)}</span></div>
      <div class="anlam" data-anlam>${arka ? '' : 'Anlamı için dokun'}</div>
    </article>`;
  app().innerHTML = `
  <div class="calis">
    <div class="calis-ust">
      <button class="ikon-btn" data-kapat aria-label="Çık">${SVG.kapat}</button>
      <div class="etiket" style="flex:1;text-align:center">Hızlı eleme${ELEME.listeId ? ' · ' + kac(LISTE(ELEME.listeId).kisa) : ''}</div>
      <button class="ikon-btn" data-geri aria-label="Geri al" ${ELEME.gecmis.length ? '' : 'disabled style="opacity:.3"'}>${SVG.geri}</button>
    </div>
    <div class="eleme-alan">${k2 ? kartHtml(k2, true) : ''}${kartHtml(k, false)}</div>
    <div class="alt">
      <div class="eleme-sayac"><span>Elenen <b>${ELEME.elenen}</b></span><span>Öğrenilecek <b>${ELEME.kalan}</b></span><span>Kalan <b>${sayiTR(liste.length - i)}</b></span></div>
      <div class="eleme-btns">
        <button class="btn bilmiyorum" data-sol>Öğreneceğim</button>
        ${sesBtn(k.en)}
        <button class="btn biliyorum" data-sag>Biliyorum</button>
      </div>
      <div class="kucuk-not" style="text-align:center">Sağa kaydır: biliyorum · sola: öğreneceğim · dokun: anlamı</div>
    </div>
  </div>`;
  $('[data-kapat]').onclick = () => { const l = ELEME.listeId; ELEME = null; l ? goster('liste', l) : goster('ana'); };
  $('[data-geri]').onclick = () => {
    if (ELEME.kilit) return;
    const g = ELEME.gecmis.pop(); if (!g) return;
    if (g.onceki === undefined) delete H()[g.id]; else H()[g.id] = g.onceki;
    g.sag ? ELEME.elenen-- : ELEME.kalan--;
    ELEME.i--; kaydet(); elemeCiz();
  };
  const kart = $('[data-surukle]');
  const anlamAc = () => { const a = $('[data-anlam]', kart); a.textContent = anlam(k); a.classList.add('acik'); };
  const karar = sag => {
    if (!ELEME || ELEME.kilit) return; // çift dokunma aynı kartı iki kez saymasın
    ELEME.kilit = true; klavye = null;
    etkilesim();
    ELEME.gecmis.push({ id: k.id, onceki: H()[k.id], sag });
    if (sag) { biliniyorIsaretle(k.id); ELEME.elenen++; }
    else { H()[k.id] = { st: 'n', fl: 1, u: Date.now() }; ELEME.kalan++; }
    kaydet();
    kart.style.transition = 'transform .28s ease-out, opacity .28s';
    kart.style.transform = `translateX(${sag ? 130 : -130}%) rotate(${sag ? 14 : -14}deg)`;
    kart.style.opacity = '0';
    const e0 = ELEME;
    setTimeout(() => { if (ELEME !== e0) return; ELEME.i++; elemeCiz(); }, 200);
  };
  $('[data-sag]').onclick = () => karar(true);
  $('[data-sol]').onclick = () => karar(false);
  klavye = e => { if (e.key === 'ArrowRight') karar(true); else if (e.key === 'ArrowLeft') karar(false); else if (e.key === ' ') anlamAc(); };
  // Sürükleme (kenardan başlayan dokunuşlar Safari'nin geri hareketine bırakılır)
  let x0 = null, y0 = 0, dx = 0, id = null;
  const damgaSag = $('.damga.sag', kart), damgaSol = $('.damga.sol', kart);
  kart.addEventListener('pointerdown', e => {
    if (e.clientX < 24 || e.clientX > innerWidth - 24) return;
    x0 = e.clientX; y0 = e.clientY; dx = 0; id = e.pointerId; kart.setPointerCapture(id); kart.style.transition = 'none';
  });
  kart.addEventListener('pointermove', e => {
    if (x0 === null || e.pointerId !== id) return;
    dx = e.clientX - x0;
    kart.style.transform = `translateX(${dx}px) rotate(${dx / 22}deg)`;
    damgaSag.style.opacity = clamp(dx / 90, 0, 1); damgaSol.style.opacity = clamp(-dx / 90, 0, 1);
  });
  const birak = e => {
    if (x0 === null || e.pointerId !== id) return;
    const dy = Math.abs(e.clientY - y0);
    x0 = null;
    if (Math.abs(dx) > 90) { karar(dx > 0); return; }
    kart.style.transition = 'transform .25s var(--ease)'; kart.style.transform = ''; damgaSag.style.opacity = damgaSol.style.opacity = 0;
    if (Math.abs(dx) < 8 && dy < 8) anlamAc();
  };
  kart.addEventListener('pointerup', birak);
  kart.addEventListener('pointercancel', birak);
}

/* ───────────────────────── Ayarlar ───────────────────────── */
function temaUygula(id) {
  document.documentElement.dataset.theme = id;
  const t = TEMALAR.find(x => x.id === id);
  $$('meta[name="theme-color"]').forEach(m => m.setAttribute('content', t.bg));
}
function temaIzgara(secili) {
  return `<div class="temalar">${TEMALAR.map(t => `
    <button class="tema ${t.id === secili ? 'secili' : ''}" data-tema="${t.id}" style="background:${t.bg};color:${t.ink}">
      <div class="t-ornek" style="background:${t.sf}"><b style="font-family:${t.f}">Aa</b><i style="background:${t.ac};width:70%"></i><i style="background:${t.ink};opacity:.15;width:90%"></i></div>
      <span>${t.ad}</span>
    </button>`).join('')}</div>`;
}
function ayarlarAc() {
  const st = S.settings;
  const perde = document.createElement('div'); perde.className = 'perde';
  const sayfa = document.createElement('div'); sayfa.className = 'sayfa'; sayfa.setAttribute('role', 'dialog');
  const aktifTema = document.documentElement.dataset.theme;
  sayfa.innerHTML = `
    <div class="tutamac"></div>
    <div class="sayfa-bas"><h3>Ayarlar</h3><button class="ikon-btn" data-kapat aria-label="Kapat">${SVG.kapat}</button></div>
    <div class="grup"><span class="etiket">Tema</span>${temaIzgara(aktifTema)}</div>
    <div class="grup"><span class="etiket">Sınav tarihleri</span>
      <div class="liste">
        <label class="sinav-satir"><input class="sinav-ad" type="text" data-ad="ad1" value="${kac(st.ad1 || '')}" placeholder="1. sınav" aria-label="1. sınavın adı"> <input type="date" data-ex="ex1" value="${st.ex1 || ''}"></label>
        <label class="sinav-satir"><input class="sinav-ad" type="text" data-ad="ad2" value="${kac(st.ad2 || '')}" placeholder="2. sınav" aria-label="2. sınavın adı"> <input type="date" data-ex="ex2" value="${st.ex2 || ''}"></label>
      </div>
      <p class="kucuk-not" style="margin:8px 4px 0">Günlük yeni kart sayısı ilk sınava göre ayarlanır.</p>
    </div>
    <div class="grup"><span class="etiket">Çalışma</span>
      <div class="liste">
        <label>Günlük hedef <select data-hedef>${[10, 15, 20, 30].map(d => `<option value="${d}" ${d === st.hedef ? 'selected' : ''}>${d} dakika</option>`).join('')}</select></label>
        <label>Kelimeleri sesli oku <span class="anahtar"><input type="checkbox" data-tts ${st.tts ? 'checked' : ''}><span></span></span></label>
      </div>
    </div>
    <div class="grup"><span class="etiket">Yedek ve aktarım</span>
      <div class="liste">
        <button data-yedekle><span>Yedeği paylaş</span><span class="mavi">AirDrop · Dosyalar</span></button>
        <button data-yukle><span>Yedekten yükle</span><span class="mavi">Dosya seç</span></button>
        <button data-kod><span>Kod olarak kopyala / yapıştır</span><span class="mavi">›</span></button>
      </div>
      <p class="kucuk-not" style="margin:8px 4px 0">iPhone ile iPad arasında aktarım: birinde "Yedeği paylaş", ötekinde "Yedekten yükle". İki cihazdaki ilerleme birleştirilir, hiçbiri silinmez.${S.backupAt ? ` Son yedek: ${new Date(S.backupAt).toLocaleDateString('tr-TR')}.` : ''}</p>
      <input type="file" accept=".json,application/json" data-dosya hidden>
    </div>
    <div class="grup"><span class="etiket">Hakkında</span>
      <div class="liste">
        <div><span>Kart sayısı</span><span style="color:var(--muted)">${sayiTR(KARTLAR.length)}</span></div>
        <button data-sifirla><span class="tehlike">İlerlemeyi sıfırla</span></button>
      </div>
      <p class="kucuk-not" style="margin:8px 4px 0">Uygulamayı ana ekrandan silersen ilerleme de silinir; önce yedek al. Algoritma: FSRS-5 aralıklı tekrar.</p>
    </div>
    <button class="btn ikincil tam" data-kapat>Kapat</button>`;
  document.body.append(perde, sayfa);
  const kapat = () => { perde.remove(); sayfa.remove(); if (ekran === 'ana') anaEkran(); };
  perde.onclick = kapat; $$('[data-kapat]', sayfa).forEach(b => b.onclick = kapat);
  $$('[data-tema]', sayfa).forEach(b => b.onclick = () => {
    st.theme = b.dataset.tema; temaUygula(st.theme); kaydet();
    $$('[data-tema]', sayfa).forEach(x => x.classList.toggle('secili', x === b));
  });
  $$('[data-ex]', sayfa).forEach(i => i.onchange = () => { st[i.dataset.ex] = i.value || null; kaydet(); });
  $$('[data-ad]', sayfa).forEach(i => i.onchange = () => { st[i.dataset.ad] = i.value.trim(); kaydet(); });
  $('[data-hedef]', sayfa).onchange = e => { st.hedef = +e.target.value; kaydet(); };
  $('[data-tts]', sayfa).onchange = e => { st.tts = e.target.checked; kaydet(); if (st.tts) oku('hello'); };
  $('[data-yedekle]', sayfa).onclick = yedekPaylas;
  const dosya = $('[data-dosya]', sayfa);
  $('[data-yukle]', sayfa).onclick = () => dosya.click();
  dosya.onchange = async () => { const f = dosya.files[0]; if (f) { await iceAktar(await f.text()); kapat(); } };
  $('[data-kod]', sayfa).onclick = kodSayfasi;
  $('[data-sifirla]', sayfa).onclick = () => {
    if (confirm('Bütün ilerleme silinecek. Emin misin?') && confirm('Son kez soruyorum: geri alınamaz. Silinsin mi?')) {
      const ayar = S.settings; localStorage.removeItem(ANAHTAR); durumYukle(); S.settings = ayar; kaydet(true); kapat();
    }
  };
}

/* ───────────────────────── Yedek / aktarım ───────────────────────── */
function yedekVerisi() { return JSON.stringify({ uygulama: 'yds-kelime', v: 1, tarih: new Date().toISOString(), cards: S.cards, cm: S.cm, yz: S.yz, days: S.days, settings: S.settings }); }
async function yedekPaylas() {
  const ad = `yds-ilerleme-${gunAnahtari()}.json`;
  const dosya = new File([yedekVerisi()], ad, { type: 'application/json' });
  try {
    if (navigator.canShare && navigator.canShare({ files: [dosya] })) {
      await navigator.share({ files: [dosya], title: 'YDS ilerleme yedeği' });
    } else {
      const a = document.createElement('a'); a.href = URL.createObjectURL(dosya); a.download = ad; a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    }
    S.backupAt = Date.now(); kaydet(true); toast('Yedek hazır');
    if (ekran === 'ana' && !$('.sayfa')) anaEkran();
  } catch (e) { if (e.name !== 'AbortError') toast('Paylaşılamadı: ' + e.message); }
}
async function iceAktar(metin) {
  let d;
  try {
    metin = metin.trim();
    if (!metin.startsWith('{')) metin = await koddanCoz(metin);
    d = JSON.parse(metin);
    if (d.uygulama !== 'yds-kelime') throw new Error('Bu dosya bu uygulamaya ait değil');
  } catch (e) { toast('Yedek okunamadı: ' + e.message); return; }
  // Birleştir: her kartta (iki modun hafızasında ve yıldızlarda) en son güncellenen kazanır
  let yeni = 0;
  const birlestir = (hedef, kaynak) => {
    for (const [id, c] of Object.entries(kaynak || {})) {
      if (!KART.has(id)) continue;
      const m = hedef[id];
      if (!m || (c.u || 0) > (m.u || 0)) { hedef[id] = c; yeni++; }
    }
  };
  birlestir(S.cards, d.cards); birlestir(S.cm, d.cm);
  for (const [id, y] of Object.entries(d.yz || {})) { const m = S.yz[id]; if (KART.has(id) && (!m || (y.u || 0) > (m.u || 0))) S.yz[id] = y; }
  for (const [g, v] of Object.entries(d.days || {})) {
    const m = S.days[g];
    if (!m) { S.days[g] = v; continue; }
    for (const a of new Set([...Object.keys(m), ...Object.keys(v)])) m[a] = Math.max(m[a] || 0, v[a] || 0);
  }
  kaydet(true);
  toast(`${sayiTR(yeni)} kart güncellendi`);
  goster('ana');
}
async function koda() {
  const bayt = new TextEncoder().encode(yedekVerisi());
  let veri = bayt, on = 'R';
  if ('CompressionStream' in window) {
    veri = new Uint8Array(await new Response(new Blob([bayt]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer()); on = 'Z';
  }
  let s = ''; for (let i = 0; i < veri.length; i += 8192) s += String.fromCharCode(...veri.subarray(i, i + 8192));
  return on + btoa(s);
}
async function koddanCoz(kod) {
  const on = kod[0], ham = atob(kod.slice(1).replace(/\s/g, ''));
  const b = Uint8Array.from(ham, ch => ch.charCodeAt(0));
  if (on === 'Z') return await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
  return new TextDecoder().decode(b);
}
async function kodSayfasi() {
  const sayfa = $('.sayfa');
  const kod = await koda();
  sayfa.innerHTML = `<div class="tutamac"></div><div class="sayfa-bas"><h3>Kod ile aktarım</h3><button class="ikon-btn" data-kapat aria-label="Kapat">${SVG.kapat}</button></div>
    <div class="grup"><span class="etiket">Bu cihazın kodu</span><textarea class="kod" readonly>${kod}</textarea>
      <button class="btn ikincil tam" data-kopyala style="margin-top:8px">Kopyala</button></div>
    <div class="grup"><span class="etiket">Başka cihazdan gelen kod</span><textarea class="kod" data-gelen placeholder="Kodu buraya yapıştır"></textarea>
      <button class="btn birincil tam" data-al style="margin-top:8px">Birleştir</button></div>
    <button class="btn sade tam" data-kapat>Kapat</button>`;
  $('[data-kopyala]', sayfa).onclick = async () => { try { await navigator.clipboard.writeText(kod); S.backupAt = Date.now(); kaydet(); toast('Kopyalandı'); } catch { $('textarea', sayfa).select(); } };
  $('[data-al]', sayfa).onclick = async () => { const v = $('[data-gelen]', sayfa).value; if (v.trim()) { $('.perde')?.remove(); sayfa.remove(); await iceAktar(v); } };
  $$('[data-kapat]', sayfa).forEach(b => b.onclick = () => { $('.perde')?.remove(); sayfa.remove(); if (ekran === 'ana') anaEkran(); });
}

/* ───────────────────────── Kurulum ve karşılama ───────────────────────── */
const iOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
const bagimsiz = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;

function kurulumEkran() {
  app().innerHTML = `
  <div class="kurulum">
    <div><div class="etiket">YDS 2020–2026</div><h1>Kelime Defteri</h1></div>
    <p>Bu sayfa telefonunda bir uygulama gibi çalışır. İlerlemenin kaybolmaması için önce ana ekrana ekle:</p>
    <ol class="adimlar">
      <li class="yuzey"><span class="no">1</span><span>Safari'de <b>•••</b> düğmesine, açılan menüde <span class="paylas-ikon">${SVG.paylas}</span> <b>Paylaş</b>'a dokun. (Eski iOS'ta Paylaş düğmesi doğrudan altta, iPad'de üstte durur.)</span></li>
      <li class="yuzey"><span class="no">2</span><span>Listeyi kaydırıp <b>Ana Ekrana Ekle</b>'yi seç.</span></li>
      <li class="yuzey"><span class="no">3</span><span><b>Web Uygulaması Olarak Aç</b> açık kalsın, <b>Ekle</b>'ye dokun.</span></li>
      <li class="yuzey"><span class="no">4</span><span>Ana ekrandaki <b>YDS Kelime</b> simgesinden aç.</span></li>
    </ol>
    <p class="kucuk-not">Safari sekmesinde yapılan çalışma ana ekrandaki uygulamaya taşınmaz; bu yüzden çalışmaya uygulamadan başla.</p>
    <button class="btn sade" data-gec>Şimdilik tarayıcıda bak</button>
  </div>`;
  $('[data-gec]').onclick = () => { sessionStorage.setItem('yds.tarayici', '1'); baslat(); };
}
function karsilamaEkran() {
  const st = S.settings;
  const aktif = document.documentElement.dataset.theme;
  app().innerHTML = `
  <div class="kurulum">
    <div><div class="etiket">Hoş geldin</div><h1>Kelime Defteri</h1></div>
    <p>Son 12 YDS'de çıkan ${sayiTR(KARTLAR.length)} kelime ve kalıp burada; sınavda en çok çıkanlardan başlıyoruz. Bildiğin kelime seyrek, zorlandığın kelime sık gelir.</p>
    <div class="grup" style="margin:0"><span class="etiket" style="display:block;margin:0 4px 8px">Temanı seç</span>${temaIzgara(aktif)}</div>
    <div class="grup" style="margin:0"><span class="etiket" style="display:block;margin:0 4px 8px">Sınav tarihlerin</span>
      <div class="liste">
        <label class="sinav-satir"><input class="sinav-ad" type="text" data-ad="ad1" value="${kac(st.ad1 || '')}" placeholder="1. sınav" aria-label="1. sınavın adı"> <input type="date" data-ex="ex1" value="${st.ex1}"></label>
        <label class="sinav-satir"><input class="sinav-ad" type="text" data-ad="ad2" value="${kac(st.ad2 || '')}" placeholder="2. sınav" aria-label="2. sınavın adı"> <input type="date" data-ex="ex2" value="${st.ex2}"></label>
      </div>
    </div>
    <button class="btn birincil tam" data-eleme>Önce bildiklerimi ayıklayayım</button>
    <button class="btn ikincil tam" data-basla>Doğrudan başla</button>
    <p class="kucuk-not" style="text-align:center">Öneri: 10–15 dakikalık hızlı eleme, people, water gibi zaten bildiğin yüzlerce kelimeyi listeden çıkarır.</p>
  </div>`;
  $$('[data-tema]').forEach(b => b.onclick = () => { st.theme = b.dataset.tema; temaUygula(st.theme); kaydet(); $$('[data-tema]').forEach(x => x.classList.toggle('secili', x === b)); });
  $$('[data-ex]').forEach(i => i.onchange = () => { st[i.dataset.ex] = i.value || null; kaydet(); });
  $$('[data-ad]').forEach(i => i.onchange = () => { st[i.dataset.ad] = i.value.trim(); kaydet(); });
  const bitir = () => { S.hosgeldin = 1; if (!st.theme) st.theme = aktif; kaydet(true); };
  $('[data-eleme]').onclick = () => { bitir(); goster('eleme'); };
  $('[data-basla]').onclick = () => { bitir(); goster('ana'); };
}

/* ───────────────────────── Bildirim, güncelleme ───────────────────────── */
let toastZaman, guncelleme = null;
function toast(msg, eylem) {
  const t = $('#toast');
  t.innerHTML = `<span>${kac(msg)}</span>${eylem ? `<button>${kac(eylem.ad)}</button>` : ''}`;
  if (eylem) $('button', t).onclick = eylem.f;
  t.classList.add('acik');
  clearTimeout(toastZaman);
  if (!eylem) toastZaman = setTimeout(() => {
    t.classList.remove('acik');
    if (guncelleme) toastZaman = setTimeout(guncellemeGoster, 500);
  }, 2600);
}
// "Yeni sürüm hazır" yalnız ana sayfada görünür; başka bildirim gelip geçince geri gelir
function guncellemeGoster() { if (guncelleme && ekran === 'ana' && !$('.sayfa')) toast('Yeni sürüm hazır', guncelleme); }
async function swKaydet() {
  if (!('serviceWorker' in navigator) || location.protocol === 'file:') return;
  try {
    const reg = await navigator.serviceWorker.register('sw.js');
    let istendi = false; // yalnız kullanıcı "Yenile"ye dokunduysa yeniden yükle (ilk kurulumda değil)
    const hazir = w => { guncelleme = { ad: 'Yenile', f: () => { istendi = true; w.postMessage('gec'); } }; guncellemeGoster(); };
    if (reg.waiting && navigator.serviceWorker.controller) hazir(reg.waiting);
    reg.addEventListener('updatefound', () => {
      const w = reg.installing;
      w?.addEventListener('statechange', () => { if (w.state === 'installed' && navigator.serviceWorker.controller) hazir(w); });
    });
    let yenilendi = false;
    navigator.serviceWorker.addEventListener('controllerchange', () => { if (istendi && !yenilendi) { yenilendi = true; kaydet(true); location.reload(); } });
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') reg.update().catch(() => {}); });
  } catch (e) { /* çevrimdışı ilk açılış vb. */ }
}

/* ───────────────────────── Başlangıç ───────────────────────── */
let klavye = null;
let sonGun = null;
// Yeni çizilen düğmelere ilk 350 ms gelen dokunuş yok sayılır (çift dokunma bir sonraki soruyu cevaplamasın)
// Kendiliğinden geçişten sonra yeni ekran daha uzun korunur: eski şıkka geç dokunuş yeni soruyu cevaplamasın
let KORUMA_MS = 350, cizimAni = 0, korumaSuresi = 350, otoGecis = false;
const tazele = () => { cizimAni = Date.now(); korumaSuresi = otoGecis && KORUMA_MS ? 900 : KORUMA_MS; otoGecis = false; };
function baslat() {
  if (iOS && !bagimsiz() && !sessionStorage.getItem('yds.tarayici')) { goster('kurulum'); return; }
  if (!S.hosgeldin) { goster('karsilama'); return; }
  goster('ana');
}
async function init() {
  durumYukle();
  if (S.settings.theme) temaUygula(S.settings.theme);
  sesHazirla();
  try { await veriYukle(); }
  catch (e) { app().innerHTML = `<div class="kurulum"><h1>Veri yüklenemedi</h1><p>İnternete bağlanıp sayfayı yenile. (${kac(e.message)})</p></div>`; return; }
  navigator.storage?.persist?.().catch(() => {});
  sonGun = gunAnahtari();
  document.addEventListener('keydown', e => { if (klavye && !e.repeat && !e.metaKey && !e.ctrlKey && !/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) klavye(e); });
  document.addEventListener('click', e => {
    if (Date.now() - cizimAni < korumaSuresi && e.target.closest('#app .calis button, #app .calis [data-kart], #app .ozet button, #app .modlar button')) { e.stopImmediatePropagation(); e.preventDefault(); }
  }, true);
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-oku]'); if (b) { e.stopPropagation(); oku(b.dataset.oku, b); }
  }, true);
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-yildiz]'); if (!b) return;
    e.stopPropagation(); e.preventDefault();
    const id = b.dataset.yildiz, acik = yildizDegistir(id);
    $$(`[data-yildiz="${CSS.escape(id)}"]`).forEach(x => { x.classList.toggle('acik', acik); x.setAttribute('aria-pressed', acik); });
  }, true);
  document.addEventListener('pointerdown', () => { if (ekran === 'calis' || ekran === 'eleme' || ekran === 'alistirma') etkilesim(); }, { passive: true });
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') { speechSynthesis?.cancel?.(); kaydet(true); sonEtk = 0; }
    else if (gunAnahtari() !== sonGun) { sonGun = gunAnahtari(); if (ekran === 'ana') anaEkran(); }
  });
  addEventListener('pagehide', () => kaydet(true));
  swKaydet();
  baslat();
}
init();
