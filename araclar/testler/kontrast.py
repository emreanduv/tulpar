#!/usr/bin/env python3
"""Okunurluk denetimi (G154): görünen her yazı, gerçekte üstünde durduğu zemine göre ölçülür. Normal yazı en az 4,5:1, büyük/kalın en az 3:1.
Gök Yolu'nun tek teması var (koyu; aydınlık/koyu ayrımı yok). Türkçe ve İngilizce; 390x844, 844x390, 667x375 (dokunmatik, klasik kumandalı) ve 1280x800.
Menüler, bütün pencereler, silme sorusu; oyunun içi: gösterge, tabelalar, bölüm kartı, puan ve can yazıları, bölüm sonu, oyun sonu, dünya haritası.
- Sayfa yazıları (gövde Denge ve Yaşam Rehberi ile ortak): renk katmanları ve opacity üst üste bindirilir, en kötüsü sayılır; tuval ya da görsel üstündekinde yazının bastığı piksellerin altı okunur.
- Tuval yazıları (Hisar ile ortak): kare bittikten sonra harfin ve çevresinin gerçek noktaları okunur; ekrandaki boyu EN_KUCUK'ten ufak yazı da bulgudur.
- Her ekran ve pencere kendi seçicisiyle görünür olmalı, yalnız onun yazıları sayılır; açılmazsa çıkış 1. Kapalı (disabled) düğme sayılmaz.
Kullanım: python3 araclar/testler/kontrast.py   (KARE=klasör ekran görüntüsü bırakır, BOY=390x844 ve DIL=tr tek düzen ölçer)"""
import base64, collections, os, sys, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
WWW = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "www")
BOYLAR = [tuple(map(int, b.split("x"))) for b in os.environ.get("BOY", "390x844 844x390 667x375 1280x800").split()]
DILLER = os.environ.get("DIL", "tr en").split()
EN_KUCUK = 9   # tuval yazısının ekrandaki en küçük boyu (px)
ADRES = ""
JS = r"""(kok) => {
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const oranla = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const renkler = (s) => [...s.matchAll(/rgba?\(([^)]+)\)/g)].map((m) => { const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; });
  const kar = (u, a) => [0, 1, 2].map((i) => u[i]*u[3] + a[i]*(1-u[3]));
  const karis = (u, a, o) => [0, 1, 2].map((i) => u[i]*o + a[i]*(1-o));
  const tekil = (l) => l.filter((v, i) => l.findIndex((o) => o.join() === v.join()) === i).slice(0, 48);
  const bol = (s) => { const r = []; let d = 0, b = 0; for (let i = 0; i < s.length; i++) { if (s[i] === "(") d++; else if (s[i] === ")") d--; else if (s[i] === "," && !d) { r.push(s.slice(b, i)); b = i + 1; } } r.push(s.slice(b)); return r.map((x) => x.trim()); };
  const onb = new Map();
  // Konumlu çocukları hangi kutu tutar (CSS kapsayan kutu): 2 = absolute ve fixed (transform, filter, contain…), 1 = yalnız absolute (position), 0 = hiçbiri
  const tutanMi = (cs) => ["transform", "translate", "rotate", "scale", "perspective", "filter", "backdropFilter"].some((k) => cs[k] && cs[k] !== "none") || /transform|translate|rotate|scale|perspective|filter/.test(cs.willChange) || /paint|layout|strict|content/.test(cs.contain) || cs.contentVisibility === "auto" ? 2 : cs.position !== "static" ? 1 : 0;
  function bilgi(e) {   // öğenin kendi zemin katmanları (alttan üste), saydamlığı, resimli mi
    if (onb.has(e)) return onb.get(e);
    const cs = getComputedStyle(e), kat = [], c = renkler(cs.backgroundColor)[0]; let resim = false;
    if (c && c[3] > 0) kat.push([c]);
    for (const x of bol(cs.backgroundImage).reverse()) {
      if (/gradient/.test(x)) kat.push(renkler(x));
      else if (/^url\(/.test(x) && !/^url\("data:image\/svg/.test(x)) resim = true;   // gömülü SVG yalnız ince süs örgüsü
    }
    const b = { e, kat, kirpar: /^(HTML|BODY)$/.test(e.tagName) || cs.overflowX !== "visible" || cs.overflowY !== "visible", op: +cs.opacity, sabit: cs.position === "fixed", konum: cs.position, tutan: tutanMi(cs), resim, dolu: kat.some((k) => k.every((r) => r[3] >= .99)) };
    onb.set(e, b); return b;
  }
  const gorunur = (e) => { for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === "none" || +s.opacity === 0) return false; } return getComputedStyle(e).visibility !== "hidden"; };
  // Üst öğenin zemini, yazı onun kutusundan taşıyorsa (çubuğun altındaki etiket) yazının altında değildir; kaydırılan/kırpan kutudan yazı taşamaz
  const altinda = (b, r) => { const q = b.e.getBoundingClientRect(), x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2; return b.kirpar || (x >= q.left - 1 && x <= q.right + 1 && y >= q.top - 1 && y <= q.bottom + 1) ? b : { ...b, kat: [], dolu: false, resim: false }; };
  // Öğeden köke zemin katmanları. Kaydırılan kutunun dışında kalmış yazı, kutunun durduğu yerde okunur: kutudan yukarısına kutunun yeriyle bakılır
  // Konumlu (absolute, fixed) öğe, kendisini tutmayan kutudan taşar: o kutu yazıyı ne kırpar ne de altında sayılır (yalnız gerçekten üstündeyse)
  const katmanlar = (el, r) => {
    const l = []; let q = r, ara = 0, bas = 0;   // ara: kapsayan kutusu henüz geçilmemiş öğe (1 absolute, 2 fixed), bas: onun sırası
    for (let e = el; e; e = e.parentElement) {
      let b = bilgi(e); if (ara && b.tutan >= ara) { if (ara === 2) l[bas] = { ...l[bas], sabit: false }; ara = 0; }   // transform'lu kutudaki fixed ekrana değil kutuya bağlıdır
      if (ara && b.kirpar && !/^(HTML|BODY)$/.test(e.tagName)) b = { ...b, kirpar: false };
      l.push(altinda(b, q)); if (b.kirpar) q = e.getBoundingClientRect();
      if (!ara) { ara = b.konum === "absolute" ? 1 : b.konum === "fixed" ? 2 : 0; bas = l.length - 1; }
    }
    return l;
  };
  // Ekranı kaplayan pencere perdesi açıkken yalnız pencerenin içi görünür; arkadaki ekran kendi adımında ölçülür
  const perde = [...document.querySelectorAll("body *")].filter((e) => { const r = e.getBoundingClientRect(); return r.width >= innerWidth * .95 && r.height >= innerHeight * .95 && getComputedStyle(e).position === "fixed" && !e.matches(".tp-kabuk") && bilgi(e).kat.length && gorunur(e); }).pop();   // klasik kumandanın gövdesi (.tp-kabuk) perde değil, arka zemindir
  function ciftler(zincir, y) {   // [yazı, zemin] renk çiftleri: her katmanın her rengi, üst üste
    const n = zincir.length, m = zincir.findIndex((b) => b.op < 1); let s = 0, taban = [[255, 255, 255]];
    for (let i = 0; i < n && (m < 0 || i < m); i++) if (zincir[i].dolu) s = i;
    zincir.forEach((b, i) => { if (b.sabit && i > s && (m < 0 || i <= m)) { s = i; taban = [[255, 255, 255], [0, 0, 0]]; } });   // sabit katman her şeyin üstüne gelebilir
    const git = (i, p) => {
      let z = [p]; for (const k of zincir[i].kat) z = tekil(z.flatMap((a) => k.map((u) => kar(u, a))));
      let c = i === n - 1 ? z.map((b) => [kar(y, b), b]) : z.flatMap((b) => git(i + 1, b));
      if (zincir[i].op < 1) c = c.map(([t, b]) => [karis(t, p, zincir[i].op), karis(b, p, zincir[i].op)]);
      return c;
    };
    return taban.flatMap((p) => git(s, p));
  }
  const cizimler = [...document.querySelectorAll("img, canvas, video, svg")].filter((e) => !e.parentElement.closest("svg") && gorunur(e)).map((e) => [e, e.getBoundingClientRect()]).filter(([, r]) => r.width > 40 && r.height > 40);
  function cizimUstu(el, r) {   // yazının altında (kardeş) fotoğraf/tuval/çizim var ve arada dolu zemin yok mu
    if (el.closest("svg")) return true;
    for (const [c, q] of cizimler) {
      if (el.contains(c)) continue;
      const en = Math.min(r.right, q.right) - Math.max(r.left, q.left), boy = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
      if (en <= 0 || boy <= 0 || en * boy < r.width * r.height * .25) continue;
      if (!katmanlar(el, r).some((b) => b.dolu && !b.e.contains(c))) return true;
    }
    return false;
  }
  const sorun = [], piksel = [], gorulen = new Set(); let olculen = 0;
  document.querySelectorAll("[data-okz]").forEach((e) => e.removeAttribute("data-okz"));
  function olc(el, t, cs, ek = "") {
    const yazi = t.replace(/\p{Emoji_Presentation}|\p{Emoji}\uFE0F|[\s\u200d]/gu, ""); if (!yazi) return;   // renkli emoji yazı rengini kullanmaz
    const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1 || r.right + scrollX <= 0 || !gorunur(el) || (perde && !perde.contains(el)) || (kok && !el.closest(kok))) return;
    const svg = el.closest("svg"), boya = svg ? cs.fill : cs.color, y = renkler(boya)[0];
    const px = parseFloat(cs.fontSize) * (svg && el.getScreenCTM ? el.getScreenCTM().a : 1), esik = px >= 24 || (+cs.fontWeight >= 700 && px >= 18.66) ? 3 : 4.5;
    const k = { yazi: (ek + t).slice(0, 60), esik, renk: boya, sinif: el.tagName.toLowerCase() + "." + (el.getAttribute("class") || "").slice(0, 40) };
    if (!y) { sorun.push({ ...k, oran: 0, zemin: "yazı rengi çözülemedi" }); return; }
    if (y[3] === 0) return;
    olculen++;
    const zincir = katmanlar(el, r).reverse();
    if (cizimUstu(el, r) || zincir.some((b, i) => b.resim && !zincir.slice(i + 1).some((x) => x.dolu))) {
      const op = zincir.reduce((o, b) => o * b.op, 1); el.setAttribute("data-okz", piksel.length); piksel.push({ ...k, y: [y[0], y[1], y[2], y[3] * op] }); return;
    }
    let kotu = null; for (const [a, b] of ciftler(zincir, y)) { const o = oranla(a, b); if (!kotu || o < kotu[0]) kotu = [o, b]; }
    if (kotu[0] < esik) sorun.push({ ...k, oran: +kotu[0].toFixed(2), zemin: `rgb(${kotu[1].map(Math.round)})` });
  }
  const pasif = (el) => { for (let e = el; e; e = e.parentElement) if (e.disabled) return true; return false; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) {
    const t = n.textContent.trim(), el = n.parentElement;
    if (!t || !el || gorulen.has(el) || /^(SCRIPT|STYLE|OPTION|TITLE|TEXTAREA)$/i.test(el.tagName) || pasif(el)) continue;
    gorulen.add(el); olc(el, t, getComputedStyle(el));
  }
  for (const el of document.querySelectorAll("input, textarea, select")) {
    if (pasif(el) || /^(checkbox|radio|range|color|file|hidden|button)$/.test(el.type)) continue;
    const v = el.tagName === "SELECT" ? el.selectedOptions[0]?.textContent.trim() : el.value;
    if (v) olc(el, v, getComputedStyle(el), "[değer] ");
    if (el.placeholder) { const ps = getComputedStyle(el, "::placeholder"); olc(el, el.placeholder, { color: ps.color, fontSize: ps.fontSize, fontWeight: ps.fontWeight }, "[ipucu] "); }
  }
  for (const el of document.querySelectorAll("body *")) for (const p of ["::before", "::after"]) {
    const cs = getComputedStyle(el, p), m = /^"(.*[\p{L}\p{N}].*)"$/u.exec(cs.content); if (m) olc(el, m[1], cs, `[${p}] `);
  }
  return { olculen, sorun, piksel };
}"""
# yazı bir kez parlak mor (hangi piksellere bastığı), bir kez saydam (altında ne var) çekilir
GIZLE = "[data-okz], [data-okz] * { color: var(--okz) !important; fill: var(--okz) !important; text-shadow: none !important; transition: none !important } :root { --okz: #f0f } #toast:not([data-okz]):not(:has([data-okz])) { visibility: hidden !important }"
PIKSEL = r"""async ([cekim, kutular, liste]) => {
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const oku = async (k) => { const im = new Image(); im.src = "data:image/png;base64," + k; await im.decode(); const c = document.createElement("canvas"); c.width = im.width; c.height = im.height; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(im, 0, 0); return x; };
  const sonuc = [], ac = []; for (const c of cekim) ac.push(await Promise.all(c.map(oku)));
  for (let i = 0; i < liste.length; i++) {
    if (!kutular[i]) { sonuc.push(null); continue; }
    const [n, ...q] = kutular[i], [m, d] = ac[n].map((x) => x.getImageData(...q).data), y = liste[i].y, o = [], mor = (p, j) => Math.abs(p[j] - 255) + p[j+1] + Math.abs(p[j+2] - 255);
    for (let j = 0; j < d.length; j += 4) { if (mor(d, j) - mor(m, j) < 120) continue; const b = [d[j], d[j+1], d[j+2]], a = lum([0,1,2].map((k) => y[k]*y[3] + b[k]*(1-y[3]))), z = lum(b); o.push([(Math.max(a, z) + .05) / (Math.min(a, z) + .05), b]); }
    o.sort((p, q) => p[0] - q[0]); sonuc.push(o[Math.floor(o.length * .1)]);
  }
  return sonuc;
}"""


# Sayfa betiklerinden önce: sabit tohum, elle ilerleyen saat (her koşu aynı oyunu ölçer, çekim sırasında sahne donuk) ve tuval yazı ölçümü
TUVAL = r"""(() => {
  let tohum = 1923; Math.random = () => { tohum = (tohum + 0x6D2B79F5) >>> 0; let t = tohum; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296 };
  let T = 0; const q = []; window.requestAnimationFrame = f => { q.push(f); return q.length }; window.cancelAnimationFrame = () => {}; performance.now = () => T;
  const P = CanvasRenderingContext2D.prototype, F = P.fillText; let O = null, atla = false;
  // Ölçülmeyen ara karelerde oyun ilerler ama sahneye çizilmez (yalnız hız için)
  for (const k of ['fill', 'stroke', 'fillRect']) { const A = P[k]; P[k] = function (...a) { if (!atla || this.canvas.id !== 'cv') return A.apply(this, a) } }
  window.__kare = n => { for (let i = 0; i < (n || 1); i++) { atla = i < n - 1; T += 33.334; for (const f of q.splice(0)) f(T) } atla = false };
  const ek = () => { const s = document.createElement('style'); s.textContent = 'button { color: #007aff } *, *::before, *::after { transition: none !important; animation: none !important }'; document.head.prepend(s) };
  document.head ? ek() : document.addEventListener('readystatechange', ek, { once: true });
  const lin = []; for (let v = 0; v < 256; v++) { const x = v / 255; lin[v] = x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4 }
  const lum = (d, i) => .2126 * lin[d[i]] + .7152 * lin[d[i + 1]] + .0722 * lin[d[i + 2]];
  const oran = (a, b) => (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
  const yuzde = (l, p) => l[Math.min(l.length - 1, Math.floor(l.length * p))];
  const tuval = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d', { willReadFrequently: true }) };
  // Sütun sütun (bir harf eni) en kötü karşıtlık: her sütunda yazının en açık/en koyu %10'u × çevrenin en kötü %10'u.
  function enKotu(yazi, zemin, m, w, h, r, dilim, dolu = 200) {
    let kotu = 99, say = 0; enKotu.yer = '';
    const yakin = new Uint8Array(w * h);   // harfin 2 ile r nokta ötesi, daire (1: ölçülür, 2: harfe bitişik)
    // Harfe bitişik nokta sayılmaz: tarayıcı aynı yazıyı iki tuvalde bir nokta kaydırabilir, o zaman harfin kendi yumuşak kenarı zemin sanılır.
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (m[(y * w + x) * 4 + 3] > 40) for (let j = Math.max(0, y - r); j <= Math.min(h - 1, y + r); j++) for (let i = Math.max(0, x - r); i <= Math.min(w - 1, x + r); i++) if ((i - x) ** 2 + (j - y) ** 2 <= r * r) yakin[j * w + i] = 1;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (m[(y * w + x) * 4 + 3] > 0) for (let j = Math.max(0, y - 1); j <= Math.min(h - 1, y + 1); j++) for (let i = Math.max(0, x - 1); i <= Math.min(w - 1, x + 1); i++) yakin[j * w + i] = 2;
    for (let x0 = 0; x0 < w; x0 += dilim) {
      const y = [], z = [], zk = [];
      for (let j = 0; j < h; j++) for (let i = x0; i < Math.min(w, x0 + dilim); i++) { const k = j * w + i, a = m[k * 4 + 3]; if (a > dolu) y.push(lum(yazi, k * 4)); else if (yakin[k] === 1) { z.push(lum(zemin, k * 4)); zk.push(k) } }
      if (y.length < 4 || z.length < 6) continue; say++;
      y.sort((a, b) => a - b);
      for (const t of [yuzde(y, .1), yuzde(y, .9)]) {
        const o = yuzde(z.map(v => oran(t, v)).sort((a, b) => a - b), .1); if (o >= kotu) continue; kotu = o;
        const v = zk.filter((k, i) => oran(t, z[i]) <= o), k = v[0];
        enKotu.yer = `+${k % w},${Math.floor(k / w)} zemin rgb(${zemin[k * 4]},${zemin[k * 4 + 1]},${zemin[k * 4 + 2]}); çevrede ${v.length}/${z.length} nokta`;   // bulguyu bulmak için: yazı kutusundaki yeri
      }
    }
    return say ? kotu : null;
  }
  // Önce çizilmiş gölgesi (aynı yazı, birkaç nokta kayık) yazının kendisi sayılmaz
  const ekle = (l, b) => { const o = l[l.length - 1]; if (o && o.yazi === b.yazi && o.boy === b.boy && Math.abs(o.X - b.X) < 5 && Math.abs(o.Y - b.Y) < 5) l.pop(); l.push(b) };
  P.fillText = function (s, x, y, en) {
    const c = this, sahne = c.canvas.id === 'cv', yap = () => en === undefined ? F.call(c, s, x, y) : F.call(c, s, x, y, en);
    if (sahne && atla) return;
    if ((sahne && !O) || !String(s).replace(/\p{Emoji_Presentation}/gu, '').trim()) return yap();
    const m = c.getTransform(), o = c.measureText(s), boy = parseFloat(c.font.match(/([\d.]+)px/)[1]) * Math.hypot(m.a, m.b), kalin = /bold|Bungee/.test(c.font) || parseInt(c.font) >= 700;
    const r = Math.max(2, Math.round(Math.min(boy * .15, 3))), k = [[x - o.actualBoundingBoxLeft, y - o.actualBoundingBoxAscent], [x + o.actualBoundingBoxRight, y + o.actualBoundingBoxDescent]].map(p => [m.a * p[0] + m.c * p[1] + m.e, m.b * p[0] + m.d * p[1] + m.f]);
    const X = Math.max(0, Math.floor(k[0][0]) - r - 1), Y = Math.max(0, Math.floor(k[0][1]) - r - 1), w = Math.min(c.canvas.width, Math.ceil(k[1][0]) + r + 1) - X, h = Math.min(c.canvas.height, Math.ceil(k[1][1]) + r + 1) - Y;
    if (w < 4 || h < 4) return yap();
    const b = { yazi: String(s), renk: String(c.fillStyle), boy, kalin, soluk: c.globalAlpha < .9, tasma: k[0][0] < -1 || k[1][0] > c.canvas.width + 1, tuval: c, X, Y, w, h, r };
    const mt = tuval(w, h); mt.setTransform(m.a, m.b, m.c, m.d, m.e - X, m.f - Y); mt.font = c.font; mt.textAlign = c.textAlign; mt.textBaseline = c.textBaseline; mt.fillStyle = '#fff'; F.call(mt, s, x, y);
    b.maske = mt.getImageData(0, 0, w, h).data; yap(); ekle(sahne ? O : c.canvas.__metin = c.canvas.__metin || [], b);
  };
  // Tabelalar bir kez ayrı tuvale çizilir, karede görüntü olarak konur: yazıları konduğu yerde ölçülür
  const D = P.drawImage; P.drawImage = function (g, x, y, w, h) {
    if (this.canvas.id === 'cv') {
      if (atla) return;
      if (O && g.__metin && arguments.length === 5) { const m = this.getTransform(), oran = w * m.a / g.width; if (Math.abs(oran - 1) > .02) throw new Error('tabela ölçeği ' + oran);
        for (const b of g.__metin) { const X = b.X + Math.round(m.a * x + m.e), Y = b.Y + Math.round(m.d * y + m.f); if (X >= 0 && Y >= 0 && X + b.w <= this.canvas.width && Y + b.h <= this.canvas.height) O.push({ ...b, tuval: this, X, Y, tabela: true }) } }
    }
    return D.apply(this, arguments);
  };
  // Bir kare çizer (ya da verilen işi yapar), sonra her yazının SON halindeki gerçek noktalarını ölçer
  window.__olcKare = is => {
    O = []; is ? is() : __kare(1); const l = O; O = null;
    return l.map(b => { const d = b.tuval.getImageData(b.X, b.Y, b.w, b.h).data, px = b.boy * b.tuval.canvas.getBoundingClientRect().width / b.tuval.canvas.width;
      const dilim = Math.max(8, Math.round(b.boy)), o = enKotu(d, d, b.maske, b.w, b.h, b.r, dilim) ?? enKotu(d, d, b.maske, b.w, b.h, b.r, dilim, 100);
      return { yazi: b.yazi, renk: b.renk, px: +px.toFixed(1), tabela: !!b.tabela, esik: px >= 24 || (b.kalin && px >= 18.66) ? 3 : 4.5, soluk: b.soluk, tasma: b.tasma, oran: o === null ? null : +o.toFixed(2), yer: enKotu.yer } });
  };
})();"""
class Olcum:
    def __init__(self, dil, boy):
        self.dil, self.boy, self.sorun, self.olculemeyen, self.say = dil, boy, [], [], collections.Counter()
        self.ad, self.tam, self.solukta = f"{dil} {boy[0]}x{boy[1]}", set(), {}

    def bulgu(self, ekran, yazi, oran=0, esik=1, renk="", zemin="", sinif=""):
        self.sorun.append((ekran, dict(yazi=yazi, oran=oran, esik=esik, renk=renk, zemin=zemin, sinif=sinif)))

    def kare(self, pg, ekran):
        if os.environ.get("KARE"):
            pg.screenshot(path=os.path.join(os.environ["KARE"], "".join(c if c.isalnum() else "-" for c in f"{self.ad} {ekran}") + ".png"))

    def tuval(self, pg, ekran, en_az=1, bekle=()):
        """Bir kare çizer, tuvale yazılan her yazıyı ölçer. Belirip sönen yazı tam göründüğü karede sayılır. bekle: bu karede tam görünür olması gereken yazılar."""
        l = pg.evaluate("() => __olcKare()"); self.kare(pg, ekran); n = 0
        for x in l:
            if x["soluk"]: self.solukta.setdefault(x["yazi"], ekran); continue
            if x["oran"] is None: self.olculemeyen.append((ekran, x["yazi"])); continue
            n += 1; self.tam.add(x["yazi"]); sinif = f"{'tabela' if x['tabela'] else 'tuval'} {x['px']}px"
            if x["oran"] < x["esik"]: self.bulgu(ekran, x["yazi"], x["oran"], x["esik"], x["renk"], x["yer"], sinif)
            if x["px"] < EN_KUCUK: self.bulgu(ekran, x["yazi"], x["px"], f"{EN_KUCUK} px", zemin="yazı çok küçük", sinif=sinif)
            if x["tasma"]: self.bulgu(ekran, x["yazi"], zemin="yazı ekranın dışına taşıyor", sinif=sinif)
        self.say[ekran] += n
        if n < en_az: self.bulgu(ekran, "EKRAN ÖLÇÜLEMEDİ", esik=en_az, zemin=f"{n} yazı")
        for y in bekle:
            if not any(y in x["yazi"] and not x["soluk"] for x in l): self.bulgu(ekran, y, zemin="beklenen yazı görünmedi")

    def olc(self, pg, ekran, en_az, sart, kok=None):
        """sart: görünür olması gereken seçici (ekran/pencere gerçekten açıldı mı). kok: yalnız bu öğenin içi sayılır. en_az: en az kaç yazı."""
        f = pg.main_frame
        pg.wait_for_timeout(120); pg.evaluate("window.__kare && __kare(1)")   # arkadaki sahne çizilmiş olsun
        if not pg.locator(sart).first.is_visible():
            self.sorun.append((ekran, dict(yazi="EKRAN AÇILMADI", oran=0, esik=1, renk="", zemin=sart, sinif=""))); return
        self.kare(pg, ekran)
        s = f.evaluate(JS, kok); sorun = s["sorun"]
        if s["piksel"]:
            stil = f.add_style_tag(content=GIZLE); renk = lambda c: f.evaluate("c => document.documentElement.style.setProperty('--okz', c)", c)
            kalan = list(range(len(s["piksel"])))
            for zorla in (False, True):   # önce aynı kaydırma konumundakiler tek çekimi paylaşır; görünmeyen ya da tutmayan (yapışkan başlığın gölgesinde kalmış olabilir) tek tek ortaya kaydırılıp yeniden ölçülür
                cekim, kutular = [], []
                for i in kalan:
                    try:
                        e = f.query_selector(f'[data-okz="{i}"]'); k = e.bounding_box()
                        if zorla or not cekim or k["x"] < 0 or k["y"] < 0 or k["x"] + k["width"] > self.boy[0] or k["y"] + k["height"] > self.boy[1]:
                            e.evaluate("e => e.scrollIntoView({ block: 'center', inline: 'center' })"); k = e.bounding_box(); cift = []
                            for c in ("#f0f", "transparent"): renk(c); cift.append(base64.b64encode(pg.screenshot()).decode())
                            cekim.append(cift)
                        x, y = max(0, int(k["x"])), max(0, int(k["y"])); en, by = min(self.boy[0], int(k["x"] + k["width"]) + 1) - x, min(self.boy[1], int(k["y"] + k["height"]) + 1) - y
                        kutular.append([len(cekim) - 1, x, y, en, by] if en >= 1 and by >= 1 else None)
                    except Exception: kutular.append(None)   # ölçülürken yeniden çizilen öğe
                sonuc = pg.evaluate(PIKSEL, [cekim, kutular, [s["piksel"][i] for i in kalan]])
                for i, r in zip(kalan, sonuc):
                    k = s["piksel"][i]
                    if zorla and r and r[0] < k["esik"]: sorun.append({**k, "oran": round(r[0], 2), "zemin": f"görsel rgb({','.join(map(str, r[1]))})"})
                kalan = [i for i, r in zip(kalan, sonuc) if not r or (not zorla and r[0] < s["piksel"][i]["esik"])]
                if not kalan: break
            for i in kalan: self.olculemeyen.append((ekran, s["piksel"][i]["yazi"]))
            stil.evaluate("e => { e.remove(); document.documentElement.style.removeProperty('--okz') }")
        self.say[ekran] += s["olculen"]
        if s["olculen"] < en_az: sorun.append(dict(yazi="EKRAN ÖLÇÜLEMEDİ", oran=0, esik=en_az, renk="", zemin=f"{s['olculen']} yazı", sinif=""))
        for x in sorun: self.sorun.append((ekran, x))


# Mağaza sürümünün kabuğu yerine geçen taklit: satın alma, puan, paylaşma, bildirim (hiçbir şey dışarı gitmez)
KABUK = """window.Capacitor = { isNativePlatform: () => true, getPlatform: () => 'ios', Plugins: { Share: { share: async () => {} }, InAppReview: { requestReview: async () => {} }, App: { addListener() {} },
  NativePurchases: { getProducts: async () => ({ products: [{ priceString: '1,99 $' }] }), restorePurchases: async () => {}, getPurchases: async () => ({ purchases: [] }), purchaseProduct: async () => { throw new Error('deneme') } },
  LocalNotifications: { getPending: async () => ({ notifications: [] }), checkPermissions: async () => ({ display: 'denied' }), requestPermissions: async () => ({ display: 'denied' }), cancel: async () => {}, schedule: async () => {} } } };"""
REHBER = "['ilk1','ilk2','ilk3','kontrol','blok','tulpar','baga','diken','kefal','guc','kivilcim','kut','tamga','ara','tug','asansor','atesc','yelbegen','sure','kale']"
TAM = "{ unlocked: 1923, last: 41, tam: true, sound: false, tamga: { 0: 5, 1: 3, 4: 5 }, rh: " + REHBER + " }"
UCRETSIZ = "{ unlocked: 38, last: 30, sound: false, rh: " + REHBER + " }"
BEKLENEN = {"tr": ["Bölüm tamam!", "Yol bitmedi!", "1923 bölümlük yol tamam!", "1UP", "!", "» » »", "OTO", "Kımız içtin"],
            "en": ["Level clear!", "The road goes on!", "All 1923 levels cleared!", "1UP", "!", "» » »", "AUTO", "You drank kumis"]}


def sayfa(o, b, kayit=TAM, kabuk=False):
    tel = o.boy[0] < 1000
    ctx = b.new_context(viewport={"width": o.boy[0], "height": o.boy[1]}, has_touch=tel, is_mobile=tel, locale="tr-TR" if o.dil == "tr" else "en-GB")
    ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith((ADRES, "data:", "blob:")) else r.abort())
    ctx.add_init_script(TUVAL)
    if kayit: ctx.add_init_script(f"if (!sessionStorage.kuruldu) localStorage.setItem('tulpar_v1', JSON.stringify(Object.assign({{ lang: '{o.dil}' }}, {kayit}))); sessionStorage.kuruldu = 1")
    if kabuk: ctx.add_init_script(KABUK)
    pg = ctx.new_page(); pg.on("pageerror", lambda e: o.bulgu("sayfa hatası", str(e)[:200]))
    pg.goto(ADRES + "/index.html"); pg.wait_for_function("window.__tulpar && !document.querySelector(['#ovTitle', '#ovLang'].find(k => !document.querySelector(k).hidden) || '#yok')?.hidden", polling=100, timeout=15000); pg.wait_for_timeout(1700)
    js = lambda s: (pg.evaluate("() => { " + s + "; __kare(2) }"), pg.wait_for_timeout(180), pg.evaluate("__kare(1)"))
    return ctx, pg, js


def dokun(o, pg, sec):
    """Düğmeye gerçekten basar: açılmayan pencere bir sonraki ölçümde kırmızı olur."""
    try: pg.locator(sec).click(timeout=4000)
    except Exception: o.bulgu("düğme", sec, zemin="basılamadı")
    pg.evaluate("__kare(2)"); pg.wait_for_timeout(180); pg.evaluate("__kare(1)")


def menuler(o, b):
    d = lambda s: dokun(o, pg, s); m = lambda ad, n, sart, kok=None: o.olc(pg, ad, n, sart, kok or sart)
    ctx, pg, js = sayfa(o, b, None); m("dil sorusu", 4, "#ovLang"); d("#lTr" if o.dil == "tr" else "#lEn"); m("yeni oyuncu: ana menü", 11, "#ovTitle")
    if o.boy[0] < 1000:
        m("klasik kumanda", 5, ".tp-kabuk")
        for y in pg.evaluate("""() => { const f = document.querySelector('#frame').getBoundingClientRect(); return [...document.querySelectorAll('.tp-ad, .tp-imza')].filter(e => { const r = e.getBoundingClientRect();
            return r.left < 0 || r.right > innerWidth || r.bottom > innerHeight || (r.left < f.right && r.right > f.left && r.top < f.bottom && r.bottom > f.top) }).map(e => e.textContent) }"""): o.bulgu("klasik kumanda", y, zemin="kesik ya da çerçevenin altında")
    d("#bNew"); pg.evaluate("__kare(30)"); js("__tulpar.startLevel(0)"); pg.evaluate("__kare(70)"); m("ilk adımlar", 3, "#coach")
    js("document.querySelector('#coachAtla').click(); __tulpar.showTip('tulpar')"); m("ipucu kartı", 3, "#coach"); ctx.close()

    ctx, pg, js = sayfa(o, b); m("ana menü", 12, "#ovTitle"); d("#bSel"); m("Bölüm Seç", 9, "#ovSel"); d("#sBack")
    d("#bHelp"); m("Nasıl Oynanır", 40, "#ovHelp"); js("document.querySelector('#helpList').scrollTop = 1e5"); m("Nasıl Oynanır, sonu", 40, "#ovHelp"); d("#hReset"); m("bildirim", 1, "#toast"); d("#hOk")
    d("#bSet"); m("Ayarlar", 14, "#ovSet"); js("document.querySelector('#ovSet').scrollTop = 1e5"); m("Ayarlar, sonu", 14, "#ovSet")
    silme(o, pg, d, m); d("#setOk"); js("__tulpar.geriTusu()"); m("çıkış sorusu", 4, "#ovCikis"); d("#cKal")
    js("__tulpar.startLevel(3)"); pg.evaluate("__kare(70)"); js("__tulpar.geriTusu()"); m("mola", 8, "#ovPause"); d("#pRes")
    js("const T = __tulpar; T.ents.length = 0; T.lv.goalOpen = true; T.ents.push({ t: 'G', x: (T.lv.w - 11) * 16 + 6, y: 32, w: 4, h: 128, active: true }); T.pl.x = (T.lv.w - 11) * 16; T.pl.y = 60; T.pl.vy = 0")
    for _ in range(40):
        pg.evaluate("__kare(20)")
        if pg.locator("#ovWin").is_visible(): break
    pg.wait_for_timeout(200); m("dünya tamam", 4, "#ovWin")
    js("Vitrin.ac()"); m("Oyunlarımız", 20, ".vtKutu", ".vtPerde"); ctx.close()

    ctx, pg, js = sayfa(o, b, UCRETSIZ); js("__tulpar.startLevel(40)"); m("web: kilit ekranı", 5, ".wkKutu", ".wkPerde"); ctx.close()

    ctx, pg, js = sayfa(o, b, UCRETSIZ, kabuk=True); m("mağaza: ana menü", 12, "#bTam", "#ovTitle"); d("#bTam"); m("mağaza: Tam Sürüm", 5, "#ovTam"); d("#tRestore"); m("mağaza: satın alım bulunamadı", 1, "#toast"); d("#tLater")
    js("__tulpar.startLevel(40)"); m("mağaza: 38 bölüm bitti", 5, "#ovTam"); d("#tLater"); js("__tulpar.goTitle()"); d("#bSet"); m("mağaza: Ayarlar", 17, "#ovSet"); js("document.querySelector('#ovSet').scrollTop = 1e5"); m("mağaza: Ayarlar, sonu", 17, "#ovSet"); d("#setOk")
    js("document.querySelector('#rateBox').hidden = false"); m("mağaza: puan sorusu", 4, "#rateBox"); js("document.querySelector('#rateBox').hidden = true")
    js("BildirimOrtak.basari(); BildirimOrtak.basari()"); pg.wait_for_timeout(2800); m("mağaza: bildirim sorusu", 4, "#bilOrtak"); ctx.close()


def silme(o, pg, d, m):
    """Silme sorusu görünür; aceleyle aynı yere ikinci kez dokunan Vazgeç'e basar, kayıt durur. "Evet, sil" ilerlemeyi siler, satın alımı bırakır."""
    kayit = lambda: pg.evaluate("JSON.parse(localStorage.getItem('tulpar_v1') || '{}')")
    pg.locator("#setErase").scroll_into_view_if_needed(); k = pg.locator("#setErase").bounding_box(); x, y = k["x"] + k["width"] / 2, k["y"] + k["height"] / 2
    d("#setErase"); m("silme sorusu", 4, "#ovSil")
    if pg.evaluate("([x, y]) => document.elementFromPoint(x, y)?.id", [x, y]) != "silVaz": o.bulgu("silme sorusu", "Vazgeç", zemin="aceleci ikinci dokunuşun altında değil")
    if pg.evaluate("(() => { const s = document.querySelector('#screen').getBoundingClientRect(); return [...document.querySelectorAll('#ovSil > *')].some(e => { const r = e.getBoundingClientRect(); return r.top < s.top || r.bottom > s.bottom + 1 }) })()"): o.bulgu("silme sorusu", "taşma", zemin="soru ekrana sığmıyor")
    pg.mouse.click(x, y); pg.wait_for_timeout(200)
    if pg.locator("#ovSil").is_visible() or kayit().get("unlocked") != 1923: o.bulgu("silme sorusu", "Vazgeç", zemin="kapanmadı ya da kayıt silindi")


def silinen(o, b):
    for kayit, tam in ((TAM, True), (UCRETSIZ, None)):
        ctx, pg, js = sayfa(o, b, kayit); dokun(o, pg, "#bSet"); dokun(o, pg, "#setErase"); pg.wait_for_timeout(700)
        with pg.expect_navigation(timeout=8000): pg.locator("#silEvet").click()
        k = pg.evaluate("JSON.parse(localStorage.getItem('tulpar_v1') || '{}')")
        if k.get("unlocked", 1) != 1 or k.get("tamga") or k.get("lang") or k.get("tam") != tam: o.bulgu("silme", "kayıt", zemin=f"ilerleme silinir, satın alınmış Tam Sürüm kalır; kalan {k}")
        ctx.close()


def sahne(o, b):
    """Oyunun içi: 10 dünya manzarası, yeraltı, gök ve kale; gösterge, tabelalar, puan yazıları, bölüm sonu, oyun sonu, son, harita."""
    ctx, pg, js = sayfa(o, b); k = lambda n: pg.evaluate("n => __kare(n)", n)
    pg.evaluate("""() => { window.S = __tulpar; document.querySelector('#coachAtla').click(); window.git = (i) => { document.querySelectorAll('.ov').forEach(e => e.hidden = true); S.inp.a = 0; S.startLevel(i); __kare(4) };
      window.oyna = (bos) => { for (let i = 0; i < 40 && S.state === 'intro'; i++) __kare(4); if (bos) S.ents.length = 0; S.pl.inv = 0 };
      window.dur = (x, y) => { S.pl.x = x; S.pl.y = y; S.pl.vx = S.pl.vy = 0 };
      window.puan = (n) => { const e = S.ents.filter(e => e.t === 'S' && !e.gone)[0]; S.ents.forEach(z => { if (!'S'.includes(z.t)) z.gone = true }); S.pl.inv = 0;
        for (let i = 0; i < 9 && !e.gone; i++) { e.x = S.pl.x; e.y = S.pl.y; e.active = true; __kare(1) } __kare(n) } }""")
    seviye = [w * 4 for w in range(10)] + [1, 2, 3, 1922]
    for i in seviye:
        js(f"git({i})"); o.tuval(pg, f"bölüm kartı {i + 1}", 6); js("oyna(); if (S.lv.gim === 'karanlik') S.lv.deco = S.lv.deco.filter(d => d.t !== 'board')"); o.tuval(pg, f"gösterge, bölüm {i + 1}", 7)
        for n in range(5): js(f"puan({(4, 8, 6, 4, 10)[n]})"); o.tuval(pg, f"puan yazısı, bölüm {i + 1}", 8, ["1UP"] if n == 4 else [str(1000 * 2 ** n)])
        karanlik = pg.evaluate("S.lv.gim === 'karanlik'")   # yalnız kahramanın çevresi aydınlık: karanlıkta kalan işaret oyunun kuralı
        if not karanlik: js("S.ents.push({ t: 'tul', x: S.pl.x + 60, y: 146, w: 14, h: 14, vx: 0, vy: 0, st: 'wait', active: true, anim: 0, face: -1 })")
        for _ in range(0 if karanlik else 3): k(5); o.tuval(pg, f"bekleyen Tulpar, bölüm {i + 1}", 7)
        js("S.lv.deco = S.lv.deco.filter(d => d.t !== 'board'); S.ents.length = 0; S.lv.goalOpen = true; S.ents.push({ t: 'G', x: S.pl.x + 20, y: 32, w: 4, h: 128, active: true }); S.lv.door = S.pl.x + 60; dur(S.pl.x + 19, 60)"); k(75); o.tuval(pg, f"bölüm sonu {i + 1}", 10)
        if i == 1922:
            for _ in range(40):
                k(10)
                if pg.evaluate("S.state") == "ending": break
            k(40); o.tuval(pg, "son", 4)
    for ad in ("ruzgar", "karanlik", "kayan", "kuzgun"):   # bölüm çeşnileri
        js(f"git(Array.from({{ length: 400 }}, (_, i) => i).find(i => S.getLevel(i).gim === '{ad}')); oyna(true)"); k(30); o.tuval(pg, f"çeşni {ad}", 7)
        for _ in range(3): k(6); o.tuval(pg, f"çeşni {ad}", 7)
    js("git(0); oyna(true); S.save.auto = true"); o.tuval(pg, "otomatik koşu", 9); js("S.save.auto = false")
    # bütün tabelalar, birer birer; ekranın ortasında, önünde bir şey yokken
    panolar = pg.evaluate("() => { const l = []; for (let i = 0; i < 100; i++) for (const d of S.getLevel(i).deco) if (d.t === 'board' && !l.includes(d.text)) l.push(d.text); return l }")
    if len(panolar) < 25: o.bulgu("tabelalar", "tabela eksik", zemin=f"{len(panolar)} tabela")
    js("git(0); oyna(true); S.lv.g.forEach(r => { for (let x = 0; x < 30; x++) if (r[x] !== '#') r[x] = '.' })")
    for y in panolar: js(f"S.lv.deco = [{{ t: 'board', x: 6, y: 6, text: {y!r} }}]; dur(16, 146)"); o.tuval(pg, f"tabela {y}", 8)
    js("S.startGame(0)")   # 3 can
    for _ in range(3): js("oyna(true); dur(40, 500)"); k(75)
    for _ in range(3): k(14); o.tuval(pg, "oyun bitti", 2)
    js("git(0); oyna(true)"); k(4100)   # süre 100'ün altı: sayaç kırmızı yanıp söner
    for _ in range(3): k(6); o.tuval(pg, "süre azaldı", 8)
    for w in range(10):
        js(f"S.goMap({w}, 0)"); k(20)
        for n in range(6): js(f"S.M.node = {n}; S.M.pos = {{ x: S.M.nodes[{n}].x, y: S.M.nodes[{n}].y }}"); o.tuval(pg, f"harita, dünya {w + 1}", 4)
        js("S.eski = S.save.tamga; S.save.tamga = {}; S.M.node = S.M.nodes.length - 1; S.kaynak.klavye.a = true"); k(1); js("S.kaynak.klavye.a = false"); k(4); o.tuval(pg, f"harita duyurusu, dünya {w + 1}", 5); js("S.save.tamga = S.eski")   # duyuru kutusu haritadaki yıldızın üstüne gelebilir: yıldız yukarıda ölçüldü
    ctx.close()
    for y in BEKLENEN[o.dil]:
        if not any(y in t for t in o.tam): o.bulgu("sahne", y, zemin="beklenen yazı tam görünür ölçülmedi")


def olcum_sinamasi():
    """Yazı gerçekte üstünde durduğu zeminle mi ölçülüyor: kaydırılan listenin dışında kalan yazı kartında, kutudan taşan konumlu yazı arkadaki sayfada."""
    liste = "<div style='background:#f2ecd6;height:100px'><div style='overflow:auto;height:100px'><p style='margin:300px 0 0;color:%s'>deneme</p></div></div>"
    tasan = "<div style='%s'><div style='background:#f2ecd6;overflow:auto;height:100px;%s'><p style='position:%s;top:300px;left:0;margin:0;color:%s'>deneme</p></div></div>"
    koyu, krem, kutu = "#222", "#f2ecd6", "position:relative"
    ornek = [(liste % koyu, 0), (liste % krem, 1)]
    for ust, ic, konum, tutar in (("", "", "absolute", False), (kutu, "", "absolute", False), ("", kutu, "absolute", True), ("", "transform:translateX(0)", "absolute", True),
                                  ("", "transform:translateX(0)", "fixed", True)):   # tutar: kaydırılan kutu yazıyı tutuyor mu
        ornek += [(tasan % (ust, ic, konum, koyu), 0 if tutar else 1), (tasan % (ust, ic, konum, krem), 1 if tutar else 0)]
    ornek += [(tasan % ("", kutu, "fixed", renk), 1) for renk in (koyu, krem)]   # ekrana bağlı, zeminsiz yazı her şeyin üstüne gelebilir: iki renk de bulgu
    with sync_playwright() as p:
        b = tarayici(p); pg = b.new_page(viewport={"width": 390, "height": 844}); yanlis = []
        for html, beklenen in ornek:
            pg.set_content("<body style='margin:0;background:#101418'>" + html); n = len(pg.evaluate(JS, None)["sorun"])
            if n != beklenen: yanlis.append(f"{n} bulgu, beklenen {beklenen}: {html}")
        b.close()
    for y in yanlis: print("  ", y)
    return not yanlis


def tarayici(p):
    yol = os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium"); return p.chromium.launch(**({"executable_path": yol} if os.path.isfile(yol) else {}))


def kos(is_):
    o = Olcum(*is_)
    with sync_playwright() as p:
        b = tarayici(p); menuler(o, b); silinen(o, b); sahne(o, b); b.close()
    for y, e in o.solukta.items():
        if y not in o.tam: o.bulgu(e, y, zemin="yalnız yarı saydam göründü")
    return o


if __name__ == "__main__":
    if not olcum_sinamasi(): print("okunurluk: ÖLÇÜM BOZUK, yazı yanlış zeminle karşılaştırılıyor"); sys.exit(1)
    class Sessiz(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Sessiz, directory=WWW)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    ADRES = f"http://127.0.0.1:{srv.server_port}"
    toplam, gorulen = 0, set()
    for o in map(kos, [(d, boy) for boy in BOYLAR for d in DILLER]):
        toplam += len(o.sorun); print(f"== {o.ad}: {len(o.say)} ekranda {sum(o.say.values())} yazı ölçüldü, {len(o.sorun)} bulgu, {len(o.olculemeyen)} yazı başka öğenin altında", flush=True)
        for e, y in sorted(set(o.olculemeyen)): print(f"   görünmeyen: {e}: {y}")
        for ekran, x in o.sorun:
            a = (x["yazi"], x["sinif"], x["renk"], "" if "tuval" in x["sinif"] else x["zemin"], "" if x["oran"] else ekran)
            if a not in gorulen: gorulen.add(a); print(f"   {ekran}: {x['oran']} < {x['esik']}  {x['sinif']}  \"{x['yazi']}\"  {x['renk']} / {x['zemin']}")
    print("okunurluk:", "sorun yok" if not toplam else f"{toplam} bulgu ({len(gorulen)} ayrı)")
    sys.exit(1 if toplam else 0)
