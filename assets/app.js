{
const UI = window.UI || {}, P = window.P || [];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const waLink = t => 'https://wa.me/' + UI.wa + '?text=' + encodeURIComponent(t);

// mobile menu
const bg = document.querySelector('.burger'), nav = document.getElementById('nav');
if (bg && nav) bg.addEventListener('click', () => { const o = nav.classList.toggle('open'); bg.setAttribute('aria-expanded', o); });

// product dialog
const dlg = document.getElementById('pd');
function openP(code) {
  const p = P.find(x => x.code === code); if (!p || !dlg) return;
  let rows = '', last = null;
  for (const s of p.specs) {
    if (s.s && s.s !== last) { rows += `<tr class="sec"><td colspan="2">${esc(s.s)}</td></tr>`; last = s.s; }
    rows += `<tr><td>${esc(s.l)}</td><td dir="ltr">${esc(s.v)}</td></tr>`;
  }
  if (p.set) rows += `<tr><td>${esc(UI.set)}</td><td dir="ltr">${esc(p.set)}</td></tr>`;
  rows += `<tr><td>${esc(UI.base)}</td><td>${esc(UI.base_v)}</td></tr>`;
  const imgs = p.imgs.map(i => `<img src="${esc(i)}" alt="${esc(p.name)} ${esc(p.code)}">`).join('');
  const nav2 = p.imgs.length > 1 ? `<div class="gnav"><button type="button" data-g="-1" aria-label="prev">‹</button><button type="button" data-g="1" aria-label="next">›</button></div>` : '';
  const msg = `${UI.wa_hi} ${p.name} – ${p.code}`;
  dlg.innerHTML = `<div class="pdg"><div class="gal"><div class="slides">${imgs}</div>${nav2}</div>
  <div class="pinfo"><button class="x" type="button" data-close>${esc(UI.close)} ✕</button>
  <span class="pc">${esc(p.cat)}</span><h2>${esc(p.name)}</h2><span class="code" dir="ltr">${esc(p.code)}</span>
  <table class="specs">${rows}</table>
  ${p.tops.length ? `<div><span class="pc">${esc(UI.tops)}</span><div class="tops">${p.tops.map(t => `<span>${esc(t)}</span>`).join('')}</div></div>` : ''}
  <p class="small">${esc(UI.custom_note)}</p>
  <a class="btn gold block" href="${waLink(msg)}">${esc(UI.order)}</a>
  <a class="btn ghost dark block" href="${esc(UI.design)}#${esc(p.code.toLowerCase())}">${esc(UI.customise)}</a></div></div>`;
  const sl = dlg.querySelector('.slides');
  dlg.querySelectorAll('[data-g]').forEach(b => b.addEventListener('click', () => {
    const dir = document.dir === 'rtl' ? -1 : 1;
    sl.scrollBy({ left: sl.clientWidth * +b.dataset.g * dir, behavior: 'smooth' });
  }));
  dlg.querySelector('[data-close]').addEventListener('click', () => dlg.close());
  if (!dlg.open) dlg.showModal();
}
document.addEventListener('click', e => { const b = e.target.closest('[data-open]'); if (b) openP(b.dataset.open); });
if (dlg) {
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('keydown', e => { const sl = dlg.querySelector('.slides'); if (!sl) return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') sl.scrollBy({ left: (e.key === 'ArrowRight' ? 1 : -1) * sl.clientWidth, behavior: 'smooth' }); });
}
const h = location.hash.slice(1).toUpperCase();
if (h && P.some(x => x.code === h) && !document.getElementById('df')) openP(h);

// collections filter
const all = document.getElementById('all');
if (all) {
  const chips = document.querySelectorAll('.chip[data-f]'), q = document.querySelector('.q'), empty = document.querySelector('.empty');
  let f = '';
  const run = () => { const s = (q.value || '').trim().toUpperCase(); let n = 0;
    all.querySelectorAll('.card').forEach(c => { const ok = (!f || c.dataset.cat === f) && (!s || c.dataset.code.includes(s)); c.hidden = !ok; if (ok) n++; });
    empty.hidden = n > 0; };
  chips.forEach(c => c.addEventListener('click', () => { chips.forEach(x => x.classList.toggle('on', x === c)); f = c.dataset.f; run(); }));
  q.addEventListener('input', run);
}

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
}
