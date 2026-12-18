{
const UI = window.UI || {}, P = window.P || [];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const waLink = t => 'https://wa.me/' + UI.wa + '?text=' + encodeURIComponent(t);

// image protection: block right-click, drag, and long-press on product images
document.addEventListener('contextmenu', e => {
  if (e.target.tagName === 'IMG') e.preventDefault();
}, { capture: true });
document.addEventListener('dragstart', e => {
  if (e.target.tagName === 'IMG') e.preventDefault();
}, { capture: true });
// Extended image protection: block save/view-source/devtools shortcuts
document.addEventListener('keydown', function(e){
  var k = e.key, c = e.ctrlKey || e.metaKey;
  // F12 (devtools)
  if (k === 'F12') { e.preventDefault(); return false; }
  // Ctrl+S (save), Ctrl+U (view-source), Ctrl+P (print)
  if (c && (k === 's' || k === 'S' || k === 'u' || k === 'U' || k === 'p' || k === 'P')) {
    e.preventDefault(); return false;
  }
  // Ctrl+Shift+I / J / C (devtools)
  if (c && e.shiftKey && (k === 'I' || k === 'J' || k === 'C' || k === 'i' || k === 'j' || k === 'c')) {
    e.preventDefault(); return false;
  }
}, { capture: true });
// Block copy of image content
document.addEventListener('copy', function(e){
  if (e.target && (e.target.tagName === 'IMG' || (document.getSelection && document.getSelection().toString() === ''))) {
    // Only block when selection is empty (image copy) or target is img
    if (e.target.tagName === 'IMG') { e.preventDefault(); }
  }
}, { capture: true });
// Block touchstart long-press selection on iOS images (extra belt)
document.addEventListener('touchstart', function(e){
  if (e.target && e.target.tagName === 'IMG') { e.target.style.webkitTouchCallout = 'none'; }
}, { passive: true });


// mobile menu
const bg = document.querySelector('.burger'), nav = document.getElementById('nav');
if (bg && nav) bg.addEventListener('click', () => { const o = nav.classList.toggle('open'); bg.setAttribute('aria-expanded', o); });

// hide header on scroll down, show on scroll up
(function() {
  const top = document.querySelector('.top');
  if (!top) return;
  let lastY = window.scrollY, ticking = false;
  window.addEventListener('scroll', () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      const y = window.scrollY;
      if (y < 80) { top.classList.remove('hide'); }
      else if (y > lastY + 6) { top.classList.add('hide'); }
      else if (y < lastY - 6) { top.classList.remove('hide'); }
      lastY = y;
      ticking = false;
    });
  }, { passive: true });
})();

// Mega dropdown: hover to open on desktop, click on mobile. Horizontal cat grid.
// Click on plain cat = navigate. Click on cat with sub-sections = switch to sub-view.
// Works on ALL .nav-ddwrap elements (metal AND wood dropdowns).
document.querySelectorAll('.nav-ddwrap').forEach(ddwrap => {
  const trigger = ddwrap.querySelector('.dropdown-trigger');
  const inner = ddwrap.querySelector('.nav-dd-inner');
  const subBtns = ddwrap.querySelectorAll('[data-ddsub]');
  const subPanels = ddwrap.querySelectorAll('[data-ddsv]');
  const backBtn = ddwrap.querySelector('[data-ddback]');

  const isMobile = () => bg && getComputedStyle(bg).display !== 'none';
  const openDd = () => ddwrap.classList.add('open');
  const closeDd = () => { ddwrap.classList.remove('open'); if (inner) inner.classList.remove('sub-on'); };

  // Desktop: open on hover, close when leaving the whole wrap (wrap + panel)
  let hoverTimer;
  ddwrap.addEventListener('mouseenter', () => {
    if (isMobile()) return;
    clearTimeout(hoverTimer);
    openDd();
  });
  ddwrap.addEventListener('mouseleave', () => {
    if (isMobile()) return;
    hoverTimer = setTimeout(closeDd, 180);
  });

  // Mobile: tap the trigger toggles the inline panel
  if (trigger) trigger.addEventListener('click', e => {
    if (!isMobile()) return;  // on desktop let the link navigate
    e.preventDefault();
    ddwrap.classList.toggle('open');
    if (!ddwrap.classList.contains('open') && inner) inner.classList.remove('sub-on');
  });

  // Click on a sub-trigger category (WTB): switch to sub-view
  subBtns.forEach(btn => {
    btn.addEventListener('click', e => {
      e.preventDefault();
      e.stopPropagation();
      const c = btn.dataset.ddsub;
      subPanels.forEach(p => p.classList.toggle('on', p.dataset.ddsv === c));
      if (inner) inner.classList.add('sub-on');
    });
  });

  // Back button: return to main cat grid
  if (backBtn) backBtn.addEventListener('click', e => {
    e.preventDefault();
    if (inner) inner.classList.remove('sub-on');
  });

  // Mobile back button inside a slide-in panel: close just this ddwrap
  const mbackBtn = ddwrap.querySelector('[data-mback]');
  if (mbackBtn) mbackBtn.addEventListener('click', e => {
    e.preventDefault();
    e.stopPropagation();
    ddwrap.classList.remove('open');
  });

  // Escape closes
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && ddwrap.classList.contains('open')) closeDd();
  });
});

// close mobile burger menu on outside click
document.addEventListener('click', e => {
  if (nav && nav.classList.contains('open') && !nav.contains(e.target) && bg && !bg.contains(e.target)) {
    nav.classList.remove('open');
    bg.setAttribute('aria-expanded', 'false');
  }
});

// product dialog: gallery + options
const dlg = document.getElementById('pd');
let sel = null;

// Build price block for popup from window.P data (USD + package discount note)
function buildPriceHtml(p) {
  const usd = p.priceUsd;
  if (!usd) return '';
  const sub = p.priceSubUsd || {};
  const pkg = p.priceUsdPkg;
  const subPkg = p.priceSubUsdPkg || {};
  const code = (p.code || '').toUpperCase();
  const isFlex = sub.flex === true;
  const lang = document.documentElement.lang || 'ar';
  const L = {
    ar: {from:'يبدأ من', full:'الطقم الكامل', excl:'',
         pkg_note:'خصم 17.6% عند السلة ≥ $900',
         pkg_price:'سعر الباكيج',
         big:{WDT:'الطاولة لحالها', WCN:'الكونسول لحاله', 'WTB1-3':'طاولة الوسط لحالها'},
         small:{WCN:'المرآة لحالها', 'WTB1-3':'الـ3 جانبيات'}, chair:'الكرسي الواحد'},
    tr: {from:'Başlangıç', full:'Komple Set', excl:'',
         pkg_note:'Sepet ≥ $900 olduğunda %17.6 indirim',
         pkg_price:'Paket fiyatı',
         big:{WDT:'Sadece masa', WCN:'Sadece konsol', 'WTB1-3':'Sadece orta sehpa'},
         small:{WCN:'Sadece ayna', 'WTB1-3':'3 yan sehpa'}, chair:'Tek sandalye'},
    en: {from:'From', full:'Full set', excl:'',
         pkg_note:'17.6% off when cart ≥ $900',
         pkg_price:'Package price',
         big:{WDT:'Table only', WCN:'Console only', 'WTB1-3':'Center only'},
         small:{WCN:'Mirror only', 'WTB1-3':'3 side tables'}, chair:'One chair'}
  }[lang] || {};
  let key = null;
  if (code.startsWith('WDT-')) key = 'WDT';
  else if (code.startsWith('WCN-')) key = 'WCN';
  else if (code.startsWith('WTB1-3-')) key = 'WTB1-3';

  const pkgBadge = pkg && pkg < usd ? `<div class="pkg-note">✨ ${L.pkg_note} → <strong dir="ltr">$${pkg}</strong></div>` : '';

  if (isFlex) {
    const cands = [sub.big, sub.small, sub.chair].filter(x => x);
    const start = cands.length ? Math.min(...cands) : usd;
    let pieces = `<strong>${L.full}:</strong> <span dir="ltr">$${usd}</span>`;
    if (sub.big && L.big[key]) pieces += `<br><strong>${L.big[key]}:</strong> <span dir="ltr">$${sub.big}</span>`;
    if (sub.small && L.small[key]) pieces += `<br><strong>${L.small[key]}:</strong> <span dir="ltr">$${sub.small}</span>`;
    if (sub.chair) pieces += `<br><strong>${L.chair}:</strong> <span dir="ltr">$${sub.chair}</span>`;
    return `<div class="price-box"><div class="from">${L.from}</div><div class="main" dir="ltr">$${start}</div><div class="pieces">${pieces}</div>${pkgBadge}<div class="excl">${L.excl}</div></div>`;
  }
  return `<div class="price-box"><div class="main" dir="ltr">$${usd}</div>${pkgBadge}<div class="excl">${L.excl}</div></div>`;
}
function buildSpecsHtml(p, i) {
  let rows = '', last = null;
  // إذا في variants، استخدم specs الـ variant الحالي؛ خلاف ذلك استخدم specs العامة
  const specs = (p.variants && p.variants[i]) ? p.variants[i].specs : p.specs;
  for (const s of specs) {
    if (s.s && s.s !== last) { rows += `<tr class="sec"><td colspan="2">${esc(s.s)}</td></tr>`; last = s.s; }
    rows += `<tr><td>${esc(s.l)}</td><td dir="ltr">${esc(s.v)}</td></tr>`;
  }
  if (p.set) rows += `<tr><td>${esc(UI.set)}</td><td dir="ltr">${esc(p.set)}</td></tr>`;
  if (p.fabric) rows += `<tr><td>${esc(UI.fabric_l)}</td><td>${esc(UI.fabric_v)}</td></tr>`;
  return rows;
}
function openP(code) {
  const p = P.find(x => x.code === code); if (!p || !dlg) return;
  sel = { code, img: 0 };
  const rows = buildSpecsHtml(p, 0);
  const thumbs = p.imgs.length > 1 ? `<div class="thumbs">${p.imgs.map((im, i) => `<button type="button" data-ti="${i}" class="${i ? '' : 'on'}" aria-label="${esc(UI.photo_n)} ${i + 1}"><img src="${esc(im)}" alt="" decoding="async"></button>`).join('')}</div>` : '';
  const curImgDesc = (p.img_descs && p.img_descs[0]) ? p.img_descs[0] : '';
  const surfacesBlock = (p.surfaces && p.surfaces.length) ?
    `<div class="surfaces-list"><h4>${esc(UI.top)}</h4><ul>${p.surfaces.map(s=>`<li>${esc(s)}</li>`).join('')}</ul></div>` : '';
  const msg = `${UI.wa_hi} ${p.name} – ${p.code}`;
  dlg.innerHTML = `<div class="pdg"><div class="gal"><div class="gmain"><img id="gimg" src="${esc(p.imgs[0])}" alt="${esc(p.name)} ${esc(p.code)}">
    ${p.imgs.length > 1 ? `<span class="gcount" id="gcount">${esc(UI.photo_n)} 1 / ${p.imgs.length}</span><button type="button" class="gprev" data-g="-1" aria-label="prev">‹</button><button type="button" class="gnext" data-g="1" aria-label="next">›</button>` : ''}</div>${thumbs}
    ${curImgDesc ? `<p class="img-desc" id="imgdesc">${esc(curImgDesc)}</p>` : '<p class="img-desc" id="imgdesc" hidden></p>'}
  </div>
  <div class="pinfo"><button class="x" type="button" data-close>${esc(UI.close)} ✕</button>
  <span class="pc">${esc(p.cat)}</span><h2>${esc(p.name)}</h2><span class="code" dir="ltr">${esc(p.code)}</span>
  ${buildPriceHtml(p)}
  ${p.desc ? `<div class="pdesc"><p>${esc(p.desc.intro)}</p>${p.desc.feats && p.desc.feats.length ? `<ul class="pfeats">${p.desc.feats.map(f=>`<li>${esc(f)}</li>`).join('')}</ul>` : ''}</div>` : ''}
  ${surfacesBlock}
  <table class="specs" id="pspecs">${rows}</table>
  <button class="btn gold block" type="button" data-add-current="${esc(p.code)}">${esc(UI.add)} +</button>
  <a class="btn ghost dark block" href="${waLink(msg)}">${esc(UI.ask)}</a></div></div>`;
  if (!dlg.open) dlg.showModal();
}
function showImg(i) {
  const p = P.find(x => x.code === sel.code); const n = p.imgs.length; sel.img = (i + n) % n;
  dlg.querySelector('#gimg').src = p.imgs[sel.img];
  const c = dlg.querySelector('#gcount'); if (c) c.textContent = `${UI.photo_n} ${sel.img + 1} / ${n}`;
  dlg.querySelectorAll('[data-ti]').forEach(b => b.classList.toggle('on', +b.dataset.ti === sel.img));
  // per-image description
  const dEl = dlg.querySelector('#imgdesc');
  if (dEl) {
    const t = (p.img_descs && p.img_descs[sel.img]) ? p.img_descs[sel.img] : '';
    if (t) { dEl.textContent = t; dEl.hidden = false; } else { dEl.textContent = ''; dEl.hidden = true; }
  }
  const on = dlg.querySelector('[data-ti].on'), tb = dlg.querySelector('.thumbs'); if (on && tb) { const a = on.getBoundingClientRect(), b = tb.getBoundingClientRect(); tb.scrollBy({ left: (a.left + a.width / 2) - (b.left + b.width / 2), behavior: 'smooth' }); }
}
document.addEventListener('click', e => { const b = e.target.closest('[data-open]'); if (b) openP(b.dataset.open); });
if (dlg) {
  dlg.addEventListener('click', e => {
    if (e.target === dlg || e.target.closest('[data-close]')) { dlg.close(); return; }
    const t = e.target.closest('button'); if (!t) return;
    if (t.dataset.ti) showImg(+t.dataset.ti);
    else if (t.dataset.g) showImg(sel.img + (+t.dataset.g) * (document.dir === 'rtl' ? -1 : 1));
    else if (t.dataset.v) { const g = t.parentElement; sel[g.dataset.opt] = t.dataset.v; g.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === t)); }
    else if (t.hasAttribute('data-add-current')) {
      addItem(); const o = t.textContent; t.textContent = UI.added + ' ✓'; setTimeout(() => { t.textContent = o; }, 1300);
    }
    else if (t.hasAttribute('data-addsel')) { addItem(); const o = t.textContent; t.textContent = UI.added + ' ✓'; setTimeout(() => t.textContent = o, 1300); }
  });
  dlg.addEventListener('keydown', e => { if (!sel) return; if (e.key === 'ArrowRight') showImg(sel.img + 1); if (e.key === 'ArrowLeft') showImg(sel.img - 1); });
}
const h = location.hash.slice(1).toUpperCase();
if (h && P.some(x => x.code === h)) openP(h);

// Mark first visible card (for mobile hero-card styling)
function markFirstVisible(root){
  const scope = root || document;
  scope.querySelectorAll('.card.first-vis').forEach(c => c.classList.remove('first-vis'));
  const cards = scope.querySelectorAll('.card');
  for (let i = 0; i < cards.length; i++) { if (!cards[i].hidden) { cards[i].classList.add('first-vis'); break; } }
}
// collections filter
const all = document.getElementById('all');
if (all) {
  const chips = document.querySelectorAll('.chip[data-f]'), q = document.querySelector('.q'), empty = document.querySelector('.empty');
  let f = '';
  const run = () => { const s = (q.value || '').trim().toUpperCase(); let n = 0;
    all.querySelectorAll('.card').forEach(c => { const ok = (!f || c.dataset.cat === f) && (!s || c.dataset.code.includes(s)); c.hidden = !ok; if (ok) n++; });
    empty.hidden = n > 0; markFirstVisible(all); };
  chips.forEach(c => c.addEventListener('click', () => { chips.forEach(x => x.classList.toggle('on', x === c)); f = c.dataset.f; run(); }));
  q.addEventListener('input', run);
  markFirstVisible(all);
}
// Also mark on any page with a product .grid (non-filtered pages too)
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.grid, .feat').forEach(g => markFirstVisible(g));
});

// design form
const df = document.getElementById('df');
if (df) {
  const D = window.DF, L = D.labels, out = document.getElementById('sumtxt'), send = document.getElementById('send'), cp = document.getElementById('copy');
  const code = location.hash.slice(1).toUpperCase();
  if (code) df.model.value = code;
  try { const s = JSON.parse(localStorage.getItem('watad-df') || '{}'); ['name', 'city'].forEach(k => { if (s[k] && !df[k].value) df[k].value = s[k]; }); } catch (e) {}
  const txt = () => {
    const v = n => (df[n].value || '').trim();
    const fin = (df.querySelector('[name=finish]:checked') || {}).value || D.any;
    const fab = (df.querySelector('[name=fabric]:checked') || {}).value || D.any;
    const tops = [...df.querySelectorAll('[name=top]:checked')].map(x => x.value).join('، ') || D.any;
    const size = [v('l') && `${L.f_l}: ${v('l')}`, v('w') && `${L.f_w}: ${v('w')}`, v('h') && `${L.f_h}: ${v('h')}`].filter(Boolean).join(' · ') || D.any;
    return [`— ${D.title} —`, `${L.f_type}: ${v('type')}`, `${L.f_model}: ${v('model') || D.any}`, `${L.f_finish}: ${fin}`, `${L.f_fabric}: ${fab}`, `${L.f_top}: ${tops}`,
      `${L.f_size}: ${size}`, `${L.f_qty}: ${v('qty') || 1}`, `${L.f_city}: ${v('city') || D.any}`, `${L.f_name}: ${v('name') || D.any}`, v('notes') && `${L.f_notes}: ${v('notes')}`].filter(Boolean).join('\n');
  };
  const upd = () => { const t = txt(); out.textContent = t; send.href = waLink(t);
    try { localStorage.setItem('watad-df', JSON.stringify({ name: df.name.value, city: df.city.value })); } catch (e) {} };
  df.addEventListener('input', upd); df.addEventListener('change', upd); df.addEventListener('submit', e => e.preventDefault());
  cp.addEventListener('click', async () => { try { await navigator.clipboard.writeText(txt()); const o = cp.textContent; cp.textContent = UI.copied + ' ✓'; setTimeout(() => cp.textContent = o, 1600); } catch (e) {} });
  upd();
}

// ---------- order list
const KEY = 'watad-order';
const PKG_THRESHOLD_USD = 900;  // Cart ≥ $900 unlocks package pricing
let cart = [];
try { cart = JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { cart = []; }
// Keep only known fields (color/surf are chosen on the cart page)
cart = cart.filter(i => i && i.code).map(i => { const n = { code: i.code, name: i.name, img: i.img, photo: i.photo || 0, qty: i.qty || 1, note: i.note || '' }; if (i.color) n.color = i.color; if (i.surf) n.surf = i.surf; return n; });
let info = { name: '', city: '' };
try { info = Object.assign(info, JSON.parse(localStorage.getItem(KEY + '-info') || '{}')); } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(cart)); localStorage.setItem(KEY + '-info', JSON.stringify(info)); } catch (e) {} };
const cbtn = document.getElementById('cartbtn'), cdlg = document.getElementById('cart');
const nmOf = i => (P.find(x => x.code === i.code) || i).name;
const count = () => cart.reduce((n, i) => n + i.qty, 0);

// Get single-price (USD) for a cart item
function unitUsd(it) {
  const p = P.find(x => x.code === it.code);
  return p ? (p.priceUsd || 0) : 0;
}
// Get package-price (USD) for a cart item
function unitUsdPkg(it) {
  const p = P.find(x => x.code === it.code);
  return p ? (p.priceUsdPkg || 0) : 0;
}
// Cart totals: unit sum, package sum, is-package-active, savings
// Wood furniture has fixed prices: no package discount and not counted toward the threshold
const isWood = code => /^(WB|WD|WLB|WLD|WSF|WLC)-/.test(code || '');
function cartTotals() {
  const sumUnit = cart.reduce((s, i) => s + unitUsd(i) * i.qty, 0);
  const metal = cart.filter(i => !isWood(i.code));
  const metalUnit = metal.reduce((s, i) => s + unitUsd(i) * i.qty, 0);
  const active = metalUnit >= PKG_THRESHOLD_USD;
  const sumPkg  = cart.reduce((s, i) => s + (isWood(i.code) ? unitUsd(i) : unitUsdPkg(i)) * i.qty, 0);
  const total = active ? sumPkg : sumUnit;
  const savings = active ? (sumUnit - sumPkg) : 0;
  const remaining = active ? 0 : Math.max(0, PKG_THRESHOLD_USD - metalUnit);
  return { sumUnit, sumPkg, active, total, savings, remaining };
}

function badge() {
  if (!cbtn) return;
  const n = count();
  cbtn.dataset.empty = n === 0 ? 'true' : 'false';
  document.getElementById('cartn').textContent = n;
}

// ---- Card "+" button: add product directly to cart (first photo) ----
document.addEventListener('click', e => {
  const addBtn = e.target.closest('[data-addopts]');
  if (!addBtn) return;
  e.preventDefault();
  const p = P.find(x => x.code === addBtn.dataset.addopts);
  if (!p) return;
  const it = { code: p.code, name: p.name, img: p.imgs[0] || '', photo: 0, qty: 1, note: '' };
  const ex = cart.find(i => i.code === it.code && i.photo === it.photo);
  if (ex) ex.qty++; else cart.push(it);
  save(); badge();
  if (cbtn) { cbtn.classList.remove('bump'); void cbtn.offsetWidth; cbtn.classList.add('bump'); }
  // brief visual feedback on the button
  addBtn.classList.remove('added'); void addBtn.offsetWidth; addBtn.classList.add('added');
  setTimeout(() => addBtn.classList.remove('added'), 900);
});
function addItem() {
  const p = P.find(x => x.code === sel.code); if (!p) return;
  const photoIdx = sel.img || 0;
  const it = { code: p.code, name: p.name, img: p.imgs[photoIdx] || '', photo: p.imgs.length > 1 ? photoIdx + 1 : 0, qty: 1, note: '' };
  const ex = cart.find(i => i.code === it.code && i.photo === it.photo);
  if (ex) ex.qty++; else cart.push(it);
  save(); badge();
  if (cbtn) { cbtn.classList.remove('bump'); void cbtn.offsetWidth; cbtn.classList.add('bump'); }
}
const optText = i => i.photo ? `${UI.color_photo} ${i.photo}` : '';
// Short WhatsApp message carrying the order link + totals
function waMsgForOrder(id) {
  const t = cartTotals();
  const lines = [UI.o_head];
  if (info.name) lines.push(`👤 ${info.name}`);
  if (info.city) lines.push(`🌍 ${info.city}`);
  lines.push(`📦 ${count()} ${UI.my_order || ''}`);
  lines.push(`💰 ${t.total ? '$' + t.total : ''}${t.active ? ` (${UI.pkg_discount || 'خصم باكيج'} -$${t.savings})` : ''}`);
  lines.push('');
  lines.push(`🔗 ${location.origin}/o/${id}`);
  return lines.join('\n');
}
// Legacy: still used as fallback if API fails — includes image, code, price
function msgText() {
  const t = cartTotals();
  const lines = [UI.o_head, ''];
  cart.forEach((i, k) => {
    const u = unitUsd(i), up = unitUsdPkg(i);
    const unit = t.active ? up : u;
    const subtotal = unit * i.qty;
    lines.push(`${k + 1}) ${nmOf(i)} – ${i.code} × ${i.qty}${optText(i) ? ' – ' + optText(i) : ''} = $${subtotal}`);
    if (i.img) lines.push(`   🖼 ${location.origin}/${i.img.replace(/^\//, '')}`);
    if (i.note) lines.push(`   ${UI.o_note.replace(/\s*\(.*\)/, '')}: ${i.note}`);
  });
  lines.push('');
  lines.push(`${UI.total || 'المجموع'}: $${t.total}`);
  if (t.active) lines.push(`${UI.pkg_discount || 'خصم الباكيج'}: -$${t.savings} ✨`);
  lines.push('');
  if (info.name) lines.push(`${UI.o_name}: ${info.name}`);
  if (info.city) lines.push(`${UI.o_city}: ${info.city}`);
  return lines.join('\n');
}
// Detect current language from URL path
function currentLang() {
  const p = location.pathname;
  if (p.startsWith('/tr/')) return 'tr';
  if (p.startsWith('/en/')) return 'en';
  return 'ar';
}
// ---- cart hash (to detect "same order sent twice without changes") ----
function cartHash() {
  const sig = JSON.stringify({
    items: cart.map(i => ({ c: i.code, p: i.photo, q: i.qty, n: i.note || '' })),
    n: info.name || '', ci: info.city || ''
  });
  let h = 0; for (let k = 0; k < sig.length; k++) { h = ((h << 5) - h + sig.charCodeAt(k)) | 0; }
  return 'h' + (h >>> 0).toString(36);
}
function render() {
  if (!cdlg) return;
  const t = cartTotals();
  const lang = document.documentElement.lang || 'ar';
  const T = ({
    ar: { unit: 'سعر مفرد', pkg: 'سعر الباكيج', total: 'المجموع', savings: 'وفرت', add_more: 'أضف', unlock: 'لتفعيل خصم 17.6%', unlocked: 'خصم الباكيج 17.6% مُفعّل 🎉', pkg_price: 'باكيج' },
    en: { unit: 'Unit', pkg: 'Package', total: 'Total', savings: 'Saved', add_more: 'Add', unlock: 'to unlock 17.6% off', unlocked: '17.6% package discount unlocked 🎉', pkg_price: 'Pkg' },
    tr: { unit: 'Birim', pkg: 'Paket', total: 'Toplam', savings: 'Tasarruf', add_more: 'Ekle', unlock: '%17.6 indirim için', unlocked: '%17.6 paket indirimi aktif 🎉', pkg_price: 'Paket' }
  })[lang] || {};

  const rows = cart.map((i, k) => {
    const u = unitUsd(i), up = unitUsdPkg(i);
    const shownPrice = t.active ? up : u;
    const priceCell = t.active && u !== up
      ? `<span class="price-old" dir="ltr">$${u * i.qty}</span> <span class="price-new" dir="ltr">$${up * i.qty}</span>`
      : `<span class="price-new" dir="ltr">$${u * i.qty}</span>`;
    return `<li class="oi">
    <img src="${esc(i.img)}" alt="">
    <div class="cinfo"><b>${esc(nmOf(i))}</b><span class="code" dir="ltr">${esc(i.code)}</span>
      ${optText(i) ? `<span class="otext">${esc(optText(i))}</span>` : ''}
      <div class="crow"><span class="lbl">${esc(UI.qty)}</span>
        <div class="qty"><button type="button" data-k="${k}" data-q="-1" aria-label="-">−</button><span>${i.qty}</span><button type="button" data-k="${k}" data-q="1" aria-label="+">+</button></div>
        <button type="button" class="rm" data-k="${k}" data-rm>${esc(UI.remove)}</button></div>
      <div class="price-row">${priceCell}</div>
      <label class="cnote"><span>${esc(UI.o_note)}</span><textarea data-k="${k}" data-note rows="2" placeholder="${esc(UI.o_note)}">${esc(i.note || '')}</textarea></label>
    </div></li>`;
  }).join('');

  // Progress block
  const pct = Math.min(100, Math.round((t.sumUnit / PKG_THRESHOLD_USD) * 100));
  const progressBlock = cart.length ? (t.active
    ? `<div class="pkg-block active">
         <div class="pkg-title">✅ ${T.unlocked}</div>
         <div class="pkg-savings">${T.savings} <strong dir="ltr">$${t.savings}</strong></div>
       </div>`
    : `<div class="pkg-block">
         <div class="pkg-title">🎁 ${T.add_more} <strong dir="ltr">$${t.remaining}</strong> ${T.unlock}</div>
         <div class="pkg-bar"><div class="pkg-bar-fill" style="width:${pct}%"></div></div>
       </div>`) : '';

  // Totals summary
  const totalsBlock = cart.length ? `<div class="totals-block">
    <div class="total-row"><span>${T.total}</span><span dir="ltr">$${t.total}</span></div>
    ${t.active ? `<div class="total-row saved"><span>${T.savings}</span><span dir="ltr">-$${t.savings}</span></div>` : ''}
  </div>` : '';

  cdlg.innerHTML = `<div class="chead"><h2>${esc(UI.my_order)} <span>(${count()})</span></h2><button type="button" class="x" data-cclose>${esc(UI.close)} ✕</button></div>
  ${cart.length ? `
  ${progressBlock}
  <ul class="clist">${rows}</ul>
  ${totalsBlock}
  <div class="cform">
    <label><span>${esc(UI.o_name)} *</span><input id="o-name" value="${esc(info.name)}" autocomplete="name" required></label>
    <label><span>${esc(UI.o_city)} *</span><input id="o-city" value="${esc(info.city)}" required></label>
  </div>
  <div class="cfoot"><p class="agree">${esc(UI.pol_agree)} <a href="${esc(UI.pol_href)}">${esc(UI.pol_t)}</a></p><button id="o-send" type="button" class="btn gold block">${esc(UI.o_send)}</button>
  <p id="o-send-msg" class="o-send-msg" hidden></p>
  <button type="button" class="linkb" data-clear>${esc(UI.o_clear)}</button></div>` : `<p class="cempty">${esc(UI.empty_cart)}</p>`}`;
}
if (cbtn) cbtn.addEventListener('click', (ev) => {
  // Navigate to the standalone cart page instead of opening a dialog
  ev.preventDefault();
  // Determine lang prefix from current path
  const p = location.pathname;
  const prefix = p.startsWith('/tr/') ? '/tr/' : (p.startsWith('/en/') ? '/en/' : '/');
  location.href = prefix + 'cart.html';
});

async function submitOrder(btn) {
  const errEl = document.getElementById('o-send-msg');
  const setMsg = (txt, isErr) => {
    if (!errEl) return;
    errEl.textContent = txt || '';
    errEl.hidden = !txt;
    errEl.classList.toggle('err', !!isErr);
  };
  // 1. require name + city
  if (!info.name || !info.name.trim() || !info.city || !info.city.trim()) {
    setMsg(UI.o_need_info || 'يرجى كتابة الاسم والبلد قبل الإرسال', true);
    const target = !info.name.trim() ? document.getElementById('o-name') : document.getElementById('o-city');
    if (target) target.focus();
    return;
  }
  // 2. dedupe
  const h = cartHash(), last = (function(){ try { return localStorage.getItem(KEY + '-lastHash') || ''; } catch(e) { return ''; } })();
  if (h === last) {
    setMsg(UI.o_dup || 'هذا الطلب تم إرساله قبل قليل. عدّل شي قبل الإرسال مرة ثانية.', true);
    return;
  }
  // 3. send to API
  const origLabel = btn.textContent;
  btn.disabled = true; btn.textContent = (UI.o_sending || 'جاري الإرسال...');
  setMsg('');
  try {
    const r = await fetch('/api/orders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: info.name.trim(),
        city: info.city.trim(),
        lang: currentLang(),
        items: cart.map(i => ({
          code: i.code, name: nmOf(i), img: i.img, photo: i.photo || 0,
          qty: i.qty || 1, note: i.note || ''
        }))
      })
    });
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.error || ('HTTP ' + r.status));
    }
    const d = await r.json();
    if (!d.id) throw new Error('no id');
    try { localStorage.setItem(KEY + '-lastHash', h); } catch(e) {}
    // Open WhatsApp with the link
    location.href = waLink(waMsgForOrder(d.id));
  } catch (err) {
    btn.disabled = false; btn.textContent = origLabel;
    setMsg((UI.o_send_fail || 'تعذّر إرسال الطلب. حاول مرة أخرى.') + ' (' + (err.message || 'error') + ')', true);
  }
}

if (cdlg) {
  cdlg.addEventListener('click', e => {
    if (e.target === cdlg || e.target.closest('[data-cclose]')) { cdlg.close(); return; }
    const sendBtn = e.target.closest('#o-send');
    if (sendBtn) { submitOrder(sendBtn); return; }
    const t = e.target.closest('button'); if (!t) return;
    const k = +t.dataset.k;
    if (t.dataset.q) { cart[k].qty = Math.max(1, cart[k].qty + +t.dataset.q); }
    else if (t.hasAttribute('data-rm')) { cart.splice(k, 1); }
    else if (t.hasAttribute('data-clear')) {
      const msg = (UI.o_clear_confirm || 'تفريغ السلة بالكامل؟');
      if (!confirm(msg)) return;
      cart = [];
    }
    else return;
    save(); badge(); render();
  });
  cdlg.addEventListener('input', e => {
    if (e.target.id === 'o-name') info.name = e.target.value;
    if (e.target.id === 'o-city') info.city = e.target.value;
    if (e.target.hasAttribute && e.target.hasAttribute('data-note')) {
      const k = +e.target.dataset.k;
      if (cart[k]) cart[k].note = e.target.value;
    }
    save();
  });
}
badge();

// ---------- depth and motion
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, fine = matchMedia('(pointer: fine)').matches;
// scroll reveal with stagger
const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' }) : null;
document.querySelectorAll('[data-reveal]').forEach(el => {
  const sib = el.parentElement ? [...el.parentElement.children].filter(c => c.hasAttribute('data-reveal')) : [];
  el.style.setProperty('--d', (Math.min(sib.indexOf(el), 8) * 0.07) + 's');
  if (io && !reduce) io.observe(el); else el.classList.add('in');
});
// counters
const cio = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return; cio.unobserve(e.target);
  const el = e.target, to = +el.dataset.count, t0 = performance.now(), dur = reduce ? 1 : 1400;
  const step = t => { const k = Math.min(1, (t - t0) / dur); el.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
}), { threshold: .5 }) : null;
document.querySelectorAll('[data-count]').forEach(el => cio ? cio.observe(el) : (el.textContent = el.dataset.count));
// 3D hero carousel
const ring = document.getElementById('ring');
if (ring) {
  const items = [...ring.querySelectorAll('.hi')], n = items.length, cap = document.getElementById('hcap');
  let cur = 0, timer = null;
  const rtl = document.dir === 'rtl';
  const layout = () => {
    const w = ring.clientWidth, R = Math.min(w * 0.36, 420);
    items.forEach((it, i) => {
      let d = ((i - cur) % n + n) % n; if (d > n / 2) d -= n;
      const a = d * (2 * Math.PI / n), x = Math.sin(a) * R * (rtl ? -1 : 1), z = (Math.cos(a) - 1) * R * 1.1;
      const front = d === 0;
      it.style.transform = `translate(-50%,-55%) translate3d(${x}px,${Math.abs(d) * -14}px,${z}px) scale(${front ? 1 : 0.82})`;
      it.style.opacity = Math.abs(d) > 1.5 ? 0.25 : front ? 1 : 0.55;
      it.style.filter = front ? 'none' : 'blur(1.5px) brightness(.6)';
      it.style.zIndex = 10 - Math.abs(d); it.classList.toggle('front', front);
    });
    const f = items[cur]; cap.querySelector('.hn').textContent = f.dataset.name; cap.querySelector('.hc').textContent = f.dataset.code;
    cap.href = 'collections.html#' + f.dataset.code.toLowerCase();
  };
  const go = k => { cur = (k + n) % n; layout(); };
  const auto = () => { clearInterval(timer); if (!reduce) timer = setInterval(() => go(cur + 1), 4200); };
  items.forEach((it, i) => it.addEventListener('click', () => { if (i !== cur) { go(i); auto(); } }));
  new ResizeObserver(layout).observe(ring); layout(); auto();
  const stage = document.getElementById('stage');
  if (fine && !reduce) {
    stage.addEventListener('pointermove', e => { const r = stage.getBoundingClientRect(); const px = (e.clientX - r.left) / r.width - .5, py = (e.clientY - r.top) / r.height - .5; ring.style.transform = `rotateY(${px * 14}deg) rotateX(${-py * 10}deg)`; });
    stage.addEventListener('pointerleave', () => { ring.style.transform = ''; });
  }
  document.addEventListener('visibilitychange', () => document.hidden ? clearInterval(timer) : auto());
}
// parallax layers
const beams = document.querySelectorAll('.beams i'), big = document.querySelector('.bigword');
if ((beams.length || big) && !reduce) {
  let ticking = false;
  addEventListener('scroll', () => { if (ticking) return; ticking = true; requestAnimationFrame(() => { const y = scrollY;
    beams.forEach((b, i) => b.style.transform = `skewX(-24deg) translateY(${y * (0.12 + i * 0.08)}px)`);
    if (big) big.style.transform = `translateY(${y * 0.35}px)`; ticking = false; }); }, { passive: true });
}
// card tilt with glare
if (fine && !reduce) {
  document.addEventListener('pointermove', e => {
    const pic = e.target.closest && e.target.closest('.card .pic'); if (!pic) return;
    const r = pic.getBoundingClientRect(), px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
    pic.style.transform = `perspective(900px) rotateY(${(px - .5) * 12}deg) rotateX(${(.5 - py) * 10}deg) translateY(-6px)`;
    pic.style.setProperty('--gx', px * 100 + '%'); pic.style.setProperty('--gy', py * 100 + '%');
  });
  document.addEventListener('pointerout', e => { const pic = e.target.closest && e.target.closest('.card .pic'); if (pic && !pic.contains(e.relatedTarget)) pic.style.transform = ''; });
}

// category accordion (hover/tap expands)
document.querySelectorAll('.acc').forEach(a => {
  const items = [...a.querySelectorAll('.acc-i')];
  const set = it => items.forEach(x => x.classList.toggle('on', x === it));
  items.forEach(it => {
    it.addEventListener('mouseenter', () => set(it));
    it.addEventListener('click', e => { if (!it.classList.contains('on')) { e.preventDefault(); set(it); } });
  });
});
// product tabs
document.querySelectorAll('.ptabs').forEach(t => {
  const row = t.nextElementSibling;
  t.addEventListener('click', e => {
    const b = e.target.closest('.ptab'); if (!b) return;
    t.querySelectorAll('.ptab').forEach(x => x.classList.toggle('on', x === b));
    row.querySelectorAll('.pc').forEach(c => c.hidden = c.dataset.c !== b.dataset.t);
    row.scrollTo({ left: 0 });
  });
});
// hero slider
document.querySelectorAll('.hslide').forEach(h => {
  const imgs = [...h.querySelectorAll('img')], dots = [...h.querySelectorAll('.hdots button')];
  let i = 0, t;
  const go = n => { i = (n + imgs.length) % imgs.length; imgs.forEach((im, k) => im.classList.toggle('on', k === i)); dots.forEach((d, k) => d.classList.toggle('on', k === i)); };
  const run = () => { clearInterval(t); t = setInterval(() => go(i + 1), 4500); };
  dots.forEach((d, k) => d.addEventListener('click', e => { e.stopPropagation(); go(k); run(); }));
  h.addEventListener('keydown', e => { if (e.key === 'Enter') openP('WST-001'); });
  run();
});
}

// WTB sub-tabs: filter products by configuration (set)
(function(){
  var sub = document.querySelector('.subtabs');
  if(!sub) return;
  var chips = sub.querySelectorAll('.chip');
  var cards = document.querySelectorAll('#catgrid .gw');
  var empty = document.querySelector('.empty-sub');
  function apply(f){
    var vis = 0;
    cards.forEach(function(w){
      var s = w.getAttribute('data-set') || '';
      if(f === '' || s === f){ w.removeAttribute('data-hidden'); vis++; }
      else { w.setAttribute('data-hidden',''); }
    });
    if(empty){ if(vis === 0) empty.hidden = false; else empty.hidden = true; }
  }
  chips.forEach(function(c){
    c.addEventListener('click', function(){
      chips.forEach(function(x){ x.classList.remove('on'); });
      c.classList.add('on');
      apply(c.getAttribute('data-setf') || '');
    });
  });
})();

/* WSF/WLC pic slider: rotate images in .pic.pic-sl every 2.8s */
(function(){
  function initSliders(){
    document.querySelectorAll('.pic.pic-sl').forEach(function(pic){
      if(pic.dataset.slInit)return;
      pic.dataset.slInit='1';
      var imgs=pic.querySelectorAll('.pic-sl-img');
      if(imgs.length<=1)return;
      var i=0;
      setInterval(function(){
        imgs[i].classList.remove('on');
        i=(i+1)%imgs.length;
        imgs[i].classList.add('on');
      },2800);
    });
  }
  if(document.readyState==='loading'){
    document.addEventListener('DOMContentLoaded',initSliders);
  }else{
    initSliders();
  }
})();


/* Product Gallery v2: click thumb to swap main image */
(function(){
  function wireGallery(gal){
    if(gal.dataset.wired)return;
    gal.dataset.wired='1';
    var mainWrap=gal.querySelector('.pgal-main');
    var main=gal.querySelector('.pgal-main-img');
    if(!main)return;
    gal.querySelectorAll('.pgal-thumb').forEach(function(thumb){
      thumb.addEventListener('click',function(e){
        e.preventDefault();
        var newSrc=thumb.dataset.src;
        if(!newSrc)return;
        if(main.getAttribute('src')===newSrc){return;}
        mainWrap.classList.add('swapping');
        setTimeout(function(){
          main.src=newSrc;
          mainWrap.classList.remove('swapping');
        },150);
        gal.querySelectorAll('.pgal-thumb').forEach(function(t){t.classList.toggle('active',t===thumb);});
      });
    });
  }
  function init(){document.querySelectorAll('.pgal2').forEach(wireGallery);}
  if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',init);}else{init();}
})();
