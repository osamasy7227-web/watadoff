// Cloudflare Worker — serves static assets + /api/* + /o/:id + /admin
// Expects bindings: ASSETS (static assets), ORDERS (KV)
// Expects secrets/vars: ADMIN_USER, ADMIN_PASSHASH, ADMIN_SECRET (optional)

const SALT = 'watadoff-salt-2026-v1';
const COOKIE_NAME = 'watad_admin';

// ===================== helpers =====================

async function sha256Hex(str) {
  const buf = new TextEncoder().encode(str);
  const hash = await crypto.subtle.digest('SHA-256', buf);
  return Array.from(new Uint8Array(hash)).map(b => b.toString(16).padStart(2, '0')).join('');
}

function b64urlEncode(str) {
  return btoa(str).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function b64urlDecode(str) {
  str = str.replace(/-/g, '+').replace(/_/g, '/');
  while (str.length % 4) str += '=';
  return atob(str);
}

async function hmacSign(secret, msg) {
  const key = await crypto.subtle.importKey(
    'raw', new TextEncoder().encode(secret),
    { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']
  );
  const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(msg));
  return b64urlEncode(String.fromCharCode(...new Uint8Array(sig)));
}

async function makeToken(env, user) {
  const payload = { u: user, exp: Math.floor(Date.now() / 1000) + 60 * 60 * 24 * 7 };
  const body = b64urlEncode(JSON.stringify(payload));
  const sig = await hmacSign(env.ADMIN_SECRET || SALT, body);
  return body + '.' + sig;
}

async function verifyToken(env, token) {
  if (!token || !token.includes('.')) return null;
  const [body, sig] = token.split('.');
  const expected = await hmacSign(env.ADMIN_SECRET || SALT, body);
  if (sig !== expected) return null;
  try {
    const payload = JSON.parse(b64urlDecode(body));
    if (payload.exp < Math.floor(Date.now() / 1000)) return null;
    return payload;
  } catch (e) { return null; }
}

async function requireAuth(request, env) {
  const cookie = request.headers.get('Cookie') || '';
  const m = cookie.match(new RegExp(COOKIE_NAME + '=([^;]+)'));
  const token = m ? m[1] : '';
  return verifyToken(env, token);
}

function genId() {
  const chars = 'abcdefghjkmnpqrstuvwxyz23456789';
  const b = crypto.getRandomValues(new Uint8Array(6));
  let s = '';
  for (let i = 0; i < 6; i++) s += chars[b[i] % chars.length];
  return s;
}

function esc(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
};

function jsonResp(obj, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...extraHeaders }
  });
}

// ===================== API: orders =====================

// Choices made on the cart page, stored as language-neutral keys
const OPT_COLOR = /^(photo\d{0,2}|(gold|silver|white|black|copper)(\+(gold|silver|black))?)$/;
const OPT_SURF = ['glass', 'tempered', 'wood', 'hkc'];
function colorText(v, c) {
  if (!v) return '';
  if (v.includes('+')) { const [a, b] = v.split('+'); return `${c.base}${c[a]} + ${c.plate}${c[b]}`; }
  const m = /^photo(\d+)$/.exec(v);
  return m ? c.photon + m[1] : (c[v] || '');
}

async function createOrder(request, env) {
  if (!env.ORDERS) return jsonResp({ error: 'KV not bound' }, 500, CORS);
  let data;
  try { data = await request.json(); } catch (e) { return jsonResp({ error: 'bad json' }, 400, CORS); }

  if (!data || !Array.isArray(data.items) || data.items.length === 0) {
    return jsonResp({ error: 'empty cart' }, 400, CORS);
  }
  const name = String(data.name || '').trim().slice(0, 100);
  const city = String(data.city || '').trim().slice(0, 100);
  if (!name || !city) return jsonResp({ error: 'name and country required' }, 400, CORS);

  const items = data.items.slice(0, 60).map(i => ({
    code: String(i.code || '').slice(0, 40),
    name: String(i.name || '').slice(0, 300),
    img: String(i.img || '').slice(0, 300),
    qty: Math.max(1, Math.min(999, parseInt(i.qty) || 1)),
    note: String(i.note || '').slice(0, 500),
    photo: parseInt(i.photo) || 0,
    color: OPT_COLOR.test(String(i.color || '')) ? String(i.color) : '',
    surf: OPT_SURF.includes(i.surf) ? i.surf : '',
    unitPrice: Math.max(0, Math.min(999999, Number(i.unitPrice) || 0)),
    pkgPrice: Math.max(0, Math.min(999999, Number(i.pkgPrice) || 0)),
  })).filter(i => i.code);

  if (items.length === 0) return jsonResp({ error: 'empty cart' }, 400, CORS);

  // A shipping inquiry is a saved item list for the shipping company, not a confirmed order
  const isShip = data.type === 'shipping';
  const order = {
    name, city, items,
    ...(isShip ? { type: 'shipping' } : {}),
    lang: ['ar', 'tr', 'en'].includes(data.lang) ? data.lang : 'ar',
    isPkg: !!data.isPkg,
    sumUnit: Math.max(0, Math.min(99999999, Number(data.sumUnit) || 0)),
    sumPkg: Math.max(0, Math.min(99999999, Number(data.sumPkg) || 0)),
    discount: Math.max(0, Math.min(99999999, Number(data.discount) || 0)),
    total: Math.max(0, Math.min(99999999, Number(data.total) || 0)),
    createdAt: new Date().toISOString(),
    // The inquiry link is shared with a third party, so no IP/browser data is kept in it
    ...(isShip ? {} : {
      ua: (request.headers.get('User-Agent') || '').slice(0, 200),
      ip: request.headers.get('CF-Connecting-IP') || '',
    }),
    seen: false,
  };

  let id = '';
  for (let tries = 0; tries < 5; tries++) {
    id = genId();
    const existing = await env.ORDERS.get(`order:${id}`);
    if (!existing) break;
  }

  await env.ORDERS.put(`order:${id}`, JSON.stringify(order), { expirationTtl: 60 * 60 * 24 * 90 });

  // Add to index
  let index = [];
  try {
    const raw = await env.ORDERS.get('index:orders');
    if (raw) index = JSON.parse(raw);
  } catch (e) {}
  index.unshift({ id, at: order.createdAt, name, city, n: items.length, seen: false, ...(isShip ? { type: 'shipping' } : {}) });
  if (index.length > 500) index = index.slice(0, 500);
  await env.ORDERS.put('index:orders', JSON.stringify(index));

  return jsonResp({ id }, 201, CORS);
}

async function getOrder(env, id) {
  if (!env.ORDERS) return jsonResp({ error: 'KV not bound' }, 500);
  const raw = await env.ORDERS.get(`order:${id}`);
  if (!raw) return jsonResp({ error: 'not found' }, 404);
  return new Response(raw, {
    status: 200,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }
  });
}

// ===================== API: admin =====================

async function adminLogin(request, env) {
  if (!env.ADMIN_USER || !env.ADMIN_PASSHASH) return jsonResp({ error: 'admin not configured' }, 500);
  let data;
  try { data = await request.json(); } catch (e) { return jsonResp({ error: 'bad json' }, 400); }
  const user = String(data.user || '').trim();
  const pass = String(data.pass || '');
  if (!user || !pass) return jsonResp({ error: 'missing credentials' }, 400);

  const hash = await sha256Hex(pass + SALT);
  const userOk = user === env.ADMIN_USER;
  const passOk = hash === env.ADMIN_PASSHASH;
  await new Promise(r => setTimeout(r, 400));
  if (!userOk || !passOk) return jsonResp({ error: 'bad credentials' }, 401);

  const token = await makeToken(env, user);
  return jsonResp({ ok: true }, 200, {
    'Set-Cookie': `${COOKIE_NAME}=${token}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=${60 * 60 * 24 * 7}`
  });
}

function adminLogout() {
  return jsonResp({ ok: true }, 200, {
    'Set-Cookie': `${COOKIE_NAME}=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0`
  });
}

async function adminMe(request, env) {
  const auth = await requireAuth(request, env);
  if (!auth) return jsonResp({ ok: false }, 401);
  return jsonResp({ ok: true, user: auth.u });
}

async function adminOrdersList(request, env) {
  const auth = await requireAuth(request, env);
  if (!auth) return jsonResp({ error: 'unauthorized' }, 401);
  if (!env.ORDERS) return jsonResp({ error: 'KV not bound' }, 500);
  const raw = await env.ORDERS.get('index:orders');
  const list = raw ? JSON.parse(raw) : [];
  return jsonResp({ orders: list });
}

// Key-authenticated orders list for the furniture invoicing system
async function furOrdersList(request, env, url) {
  const key = url.searchParams.get('key') || '';
  if (!env.FUR_KEY || key !== env.FUR_KEY) return jsonResp({ error: 'unauthorized' }, 401, CORS);
  if (!env.ORDERS) return jsonResp({ error: 'KV not bound' }, 500, CORS);
  const raw = await env.ORDERS.get('index:orders');
  const list = (raw ? JSON.parse(raw) : []).filter(o => o.type !== 'shipping');
  return jsonResp({ orders: list }, 200, CORS);
}

// Full product catalog for the furniture invoicing system
async function furCatalog(request, env, url) {
  const key = url.searchParams.get('key') || '';
  if (!env.FUR_KEY || key !== env.FUR_KEY) return jsonResp({ error: 'unauthorized' }, 401, CORS);
  try {
    const r = await env.ASSETS.fetch(new Request('https://watadlux.com/collections.html'));
    if (!r.ok) return jsonResp({ error: 'collections.html not reachable' }, 500, CORS);
    const html = await r.text();
    const m = html.match(/window\.P\s*=\s*(\[[\s\S]*?\]);/);
    if (!m) return jsonResp({ error: 'window.P not found' }, 500, CORS);
    const P = JSON.parse(m[1]);
    const products = P.map(p => ({
      code: p.code,
      name: p.name || '',
      cat: p.cat || '',
      img: (p.imgs && p.imgs[0]) ? p.imgs[0] : '',
      priceUsd: Number(p.priceUsd) || 0,
      priceUsdPkg: Number(p.priceUsdPkg) || 0
    }));
    return jsonResp({ products, count: products.length, generatedAt: new Date().toISOString() }, 200, CORS);
  } catch (e) {
    return jsonResp({ error: String(e.message || e) }, 500, CORS);
  }
}

async function furOrderDetails(request, env, url, id) {
  const key = url.searchParams.get('key') || '';
  if (!env.FUR_KEY || key !== env.FUR_KEY) return jsonResp({ error: 'unauthorized' }, 401, CORS);
  if (!env.ORDERS) return jsonResp({ error: 'KV not bound' }, 500, CORS);
  const raw = await env.ORDERS.get(`order:${id}`);
  if (!raw) return jsonResp({ error: 'not found' }, 404, CORS);
  return new Response(raw, { status: 200, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...CORS } });
}

async function furOrderMark(request, env, url, id) {
  const key = url.searchParams.get('key') || '';
  if (!env.FUR_KEY || key !== env.FUR_KEY) return jsonResp({ error: 'unauthorized' }, 401, CORS);
  if (!env.ORDERS) return jsonResp({ error: 'KV not bound' }, 500, CORS);
  let data = {};
  try { data = await request.json(); } catch (e) {}
  const invNo = String(data.invNo || '').slice(0, 20);
  const raw = await env.ORDERS.get(`order:${id}`);
  if (!raw) return jsonResp({ error: 'not found' }, 404, CORS);
  const order = JSON.parse(raw);
  order.furInv = invNo;
  order.furInvAt = new Date().toISOString();
  order.status = 'processing';
  order.statusAt = order.furInvAt;
  await env.ORDERS.put(`order:${id}`, JSON.stringify(order), { expirationTtl: 60 * 60 * 24 * 90 });
  try {
    const idxRaw = await env.ORDERS.get('index:orders');
    if (idxRaw) {
      const idx = JSON.parse(idxRaw);
      const row = idx.find(x => x.id === id);
      if (row) { row.status = 'processing'; row.furInv = invNo; await env.ORDERS.put('index:orders', JSON.stringify(idx)); }
    }
  } catch (e) {}
  return jsonResp({ ok: true }, 200, CORS);
}

async function adminOrderDetails(request, env, id) {
  const auth = await requireAuth(request, env);
  if (!auth) return jsonResp({ error: 'unauthorized' }, 401);
  if (!env.ORDERS) return jsonResp({ error: 'KV not bound' }, 500);
  const raw = await env.ORDERS.get(`order:${id}`);
  if (!raw) return jsonResp({ error: 'not found' }, 404);
  const order = JSON.parse(raw);
  if (!order.seen) {
    order.seen = true;
    order.seenAt = new Date().toISOString();
    await env.ORDERS.put(`order:${id}`, JSON.stringify(order), { expirationTtl: 60 * 60 * 24 * 90 });
    try {
      const idxRaw = await env.ORDERS.get('index:orders');
      if (idxRaw) {
        const idx = JSON.parse(idxRaw);
        const row = idx.find(x => x.id === id);
        if (row) {
          row.seen = true;
          await env.ORDERS.put('index:orders', JSON.stringify(idx));
        }
      }
    } catch (e) {}
  }
  return jsonResp(order);
}

const VALID_STATUSES = ['new', 'replying', 'processing', 'delivered', 'cancelled'];

async function adminOrderStatus(request, env, id) {
  const auth = await requireAuth(request, env);
  if (!auth) return jsonResp({ error: 'unauthorized' }, 401);
  if (!env.ORDERS) return jsonResp({ error: 'KV not bound' }, 500);
  let data;
  try { data = await request.json(); } catch (e) { return jsonResp({ error: 'bad json' }, 400); }
  const status = String(data.status || '').trim();
  if (!VALID_STATUSES.includes(status)) return jsonResp({ error: 'bad status' }, 400);
  const raw = await env.ORDERS.get(`order:${id}`);
  if (!raw) return jsonResp({ error: 'not found' }, 404);
  const order = JSON.parse(raw);
  order.status = status;
  order.statusAt = new Date().toISOString();
  await env.ORDERS.put(`order:${id}`, JSON.stringify(order), { expirationTtl: 60 * 60 * 24 * 90 });
  // Reflect in the index too
  try {
    const idxRaw = await env.ORDERS.get('index:orders');
    if (idxRaw) {
      const idx = JSON.parse(idxRaw);
      const row = idx.find(x => x.id === id);
      if (row) {
        row.status = status;
        await env.ORDERS.put('index:orders', JSON.stringify(idx));
      }
    }
  } catch (e) {}
  return jsonResp({ ok: true, status });
}

async function adminOrderDelete(request, env, id) {
  const auth = await requireAuth(request, env);
  if (!auth) return jsonResp({ error: 'unauthorized' }, 401);
  if (!env.ORDERS) return jsonResp({ error: 'KV not bound' }, 500);
  await env.ORDERS.delete(`order:${id}`);
  // Remove from index
  try {
    const idxRaw = await env.ORDERS.get('index:orders');
    if (idxRaw) {
      const idx = JSON.parse(idxRaw).filter(x => x.id !== id);
      await env.ORDERS.put('index:orders', JSON.stringify(idx));
    }
  } catch (e) {}
  return jsonResp({ ok: true });
}

// ===================== /o/:id page =====================

const T = {
  ar: {
    title: 'تفاصيل الطلب', brand: 'وتد — WATAD', back: '← العودة إلى الموقع',
    customer: 'الزبون', country: 'البلد', date: 'تاريخ الطلب', items: 'المنتجات',
    qty: 'الكمية', photo: 'الصورة المختارة', note: 'ملاحظة',
    print: 'طباعة / حفظ PDF', totalItems: 'إجمالي القطع',
    color: "لون الهيكل", surf: "السطح",
    colors: {"gold":"ذهبي","silver":"فضي كروم","white":"أبيض","black":"أسود","copper":"نحاسي","photo":"كما في الصورة","photon":"كما في الصورة رقم ","base":"القاعدة ","plate":"العنق والطبق "},
    surfs: {"glass":"زجاج عادي","tempered":"زجاج ضد الكسر","wood":"دف خشب","hkc":"خشب HKC"},
    ship: 'استفسار عن الشحن', shipNote: 'هذا استفسار عن سعر الشحن وليس طلباً مؤكداً. اضغط على كود القطعة لرؤية مقاساتها.',
    dir: 'rtl', locale: 'ar-SY'
  },
  tr: {
    title: 'Sipariş detayları', brand: 'WATAD — وتد', back: '← Siteye dön',
    customer: 'Müşteri', country: 'Ülke', date: 'Sipariş tarihi', items: 'Ürünler',
    qty: 'Adet', photo: 'Seçilen fotoğraf', note: 'Not',
    print: 'Yazdır / PDF olarak kaydet', totalItems: 'Toplam parça',
    color: "Gövde rengi", surf: "Yüzey",
    colors: {"gold":"Altın","silver":"Krom gümüş","white":"Beyaz","black":"Siyah","copper":"Bakır","photo":"Fotoğraftaki gibi","photon":"Fotoğraftaki gibi, no. ","base":"Taban: ","plate":"Boyun ve tabla: "},
    surfs: {"glass":"Normal cam","tempered":"Temperli cam","wood":"Ahşap panel","hkc":"HKC ahşap"},
    ship: 'Nakliye sorgusu', shipNote: 'Bu bir nakliye fiyatı sorgusudur, onaylanmış sipariş değildir. Ölçüler için ürün koduna dokunun.',
    dir: 'ltr', locale: 'tr-TR'
  },
  en: {
    title: 'Order details', brand: 'WATAD — وتد', back: '← Back to the site',
    customer: 'Customer', country: 'Country', date: 'Order date', items: 'Items',
    qty: 'Quantity', photo: 'Selected photo', note: 'Note',
    print: 'Print / Save as PDF', totalItems: 'Total pieces',
    color: "Frame colour", surf: "Surface",
    colors: {"gold":"Gold","silver":"Chrome silver","white":"White","black":"Black","copper":"Copper","photo":"As in the photo","photon":"As in photo no. ","base":"Base: ","plate":"Neck and plate: "},
    surfs: {"glass":"Regular glass","tempered":"Tempered glass","wood":"Wood panel","hkc":"HKC wood"},
    ship: 'Shipping inquiry', shipNote: 'This is a request for a shipping quote, not a confirmed order. Tap a product code to see its dimensions.',
    dir: 'ltr', locale: 'en-GB'
  }
};

function fmtDate(iso, locale) {
  try {
    const d = new Date(iso);
    return d.toLocaleString(locale, {
      year: 'numeric', month: 'short', day: 'numeric',
      hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Istanbul'
    });
  } catch (e) { return iso; }
}

function renderOrderPage(id, order) {
  const l = T[order.lang] || T.ar;
  const isShip = order.type === 'shipping';
  const heading = isShip ? l.ship : l.title;
  const home = order.lang === 'ar' ? '/' : '/' + order.lang + '/';
  const totalQty = order.items.reduce((n, i) => n + (i.qty || 1), 0);
  const rows = order.items.map((it, k) => `
    <li class="oi">
      <div class="oi-img"><img src="${it.img && (it.img.startsWith('http') || it.img.startsWith('/')) ? esc(it.img) : '/' + esc(it.img)}" alt="${esc(it.name)}" loading="lazy" onerror="this.style.opacity='.3'"></div>
      <div class="oi-info">
        <div class="oi-head">
          <span class="oi-num">${k + 1}</span>
          <h3 class="oi-name">${esc(it.name)}</h3>
          ${/^W[A-Z0-9]{1,5}(-\d{1,3}){1,2}$/.test(it.code) ? `<a class="oi-code" dir="ltr" href="${home}p/${it.code.toLowerCase()}.html">${esc(it.code)}</a>` : `<span class="oi-code" dir="ltr">${esc(it.code)}</span>`}
        </div>
        <dl class="oi-dl">
          ${it.color ? `<div><dt>${esc(l.color)}</dt><dd>${esc(colorText(it.color, l.colors))}</dd></div>` : ''}
          ${it.surf ? `<div><dt>${esc(l.surf)}</dt><dd>${esc(l.surfs[it.surf])}</dd></div>` : ''}
          ${it.photo ? `<div><dt>${esc(l.photo)}</dt><dd>#${esc(it.photo)}</dd></div>` : ''}
          <div class="qty-dl"><dt>${esc(l.qty)}</dt><dd><strong>× ${esc(it.qty)}</strong></dd></div>
        </dl>
        ${it.note ? `<p class="oi-note"><span>${esc(l.note)}:</span> ${esc(it.note)}</p>` : ''}
      </div>
    </li>
  `).join('');

  return `<!DOCTYPE html>
<html lang="${order.lang}" dir="${l.dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>${esc(heading)} ${id} — ${esc(l.brand)}</title>
<link rel="icon" href="/img/favicon.svg">
<style>
  :root { --ink:#1a1a1a; --mute:#6b5f4a; --paper:#fbf8f3; --card:#fff; --line:#e0d8ca; --gold:#9c7a38; --accent:#c99a3c; }
  *{box-sizing:border-box} html,body{margin:0;padding:0}
  body { background:var(--paper); color:var(--ink); font:16px/1.6 system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans Arabic", sans-serif; min-height:100vh; }
  .wrap { max-width:860px; margin:0 auto; padding:24px 20px 80px; }
  .top { display:flex; justify-content:space-between; align-items:center; margin-bottom:24px; padding-bottom:16px; border-bottom:1px solid var(--line); }
  .top .brand { font-size:20px; font-weight:400; color:var(--gold); letter-spacing:.5px; text-decoration:none; }
  .top .back { color:var(--mute); text-decoration:none; font-size:14px; }
  .top .back:hover { color:var(--ink); }
  h1 { font-size:28px; font-weight:400; margin:0 0 8px; }
  .id { font-family:ui-monospace,Menlo,Consolas,monospace; font-size:14px; color:var(--mute); margin-bottom:24px; }
  .meta { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:16px; padding:20px; background:var(--card); border:1px solid var(--line); border-radius:3px; margin-bottom:28px; }
  .meta .m-item { display:grid; gap:4px; }
  .meta dt { font-size:12px; color:var(--mute); text-transform:uppercase; letter-spacing:.8px; margin:0; font-weight:400; }
  .meta dd { margin:0; font-size:16px; color:var(--ink); font-weight:500; }
  h2 { font-size:20px; font-weight:400; margin:0 0 12px; display:flex; justify-content:space-between; align-items:baseline; gap:8px; }
  h2 .count { font-size:14px; color:var(--mute); font-weight:400; }
  .olist { list-style:none; padding:0; margin:0; }
  .oi { background:var(--card); border:1px solid var(--line); border-radius:3px; padding:16px; margin-bottom:12px; display:grid; grid-template-columns:120px 1fr; gap:16px; }
  .oi-img { background:#f2ece0; }
  .oi-img img { width:100%; height:120px; object-fit:cover; display:block; }
  .oi-info { display:grid; gap:10px; min-width:0; }
  .oi-head { display:flex; align-items:baseline; gap:10px; flex-wrap:wrap; }
  .oi-num { background:var(--gold); color:#fff; width:26px; height:26px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; font-size:13px; flex-shrink:0; }
  .oi-name { font-size:17px; font-weight:500; margin:0; }
  .oi-code { font-family:ui-monospace,monospace; font-size:13px; color:var(--mute); background:#f2ece0; padding:2px 8px; border-radius:2px; }
  .oi-dl { display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:8px 20px; margin:0; }
  .oi-dl > div { display:grid; gap:2px; min-width:0; }
  .oi-dl dt { font-size:11px; color:var(--mute); text-transform:uppercase; letter-spacing:.5px; margin:0; font-weight:400; }
  .oi-dl dd { font-size:14px; margin:0; color:var(--ink); overflow-wrap:break-word; }
  .qty-dl dd strong { font-size:16px; color:var(--gold); }
  .oi-note { margin:4px 0 0; padding:10px 12px; background:#fbf6eb; border-inline-start:3px solid var(--accent); font-size:14px; color:var(--ink); border-radius:0 2px 2px 0; }
  .oi-note span { color:var(--mute); font-size:12px; font-weight:500; }
  .actions { margin-top:32px; display:flex; gap:12px; flex-wrap:wrap; }
  .btn { display:inline-flex; align-items:center; gap:8px; padding:12px 24px; font-size:15px; border:1px solid var(--gold); background:var(--card); color:var(--gold); text-decoration:none; cursor:pointer; border-radius:2px; font-family:inherit; }
  .btn:hover { background:var(--gold); color:#fff; }
  @media (max-width:560px) {
    .oi { grid-template-columns:90px 1fr; }
    .oi-img img { height:90px; }
    h1 { font-size:22px; }
    .wrap { padding:16px 14px 60px; }
  }
  @media print {
    body { background:#fff; }
    .top .back, .actions { display:none; }
    .oi { break-inside:avoid; border-color:#ccc; }
    .meta { background:#f9f6ef; }
  }
</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <a class="brand" href="${home}">${esc(l.brand)}</a>
    <a class="back" href="${home}">${esc(l.back)}</a>
  </header>
  <h1>${esc(heading)}</h1>
  <div class="id">#${esc(id)}</div>
  ${isShip ? `<p class="oi-note" style="margin:0 0 20px">${esc(l.shipNote)}</p>` : ''}
  <dl class="meta">
    <div class="m-item"><dt>${esc(l.customer)}</dt><dd>${esc(order.name)}</dd></div>
    <div class="m-item"><dt>${esc(l.country)}</dt><dd>${esc(order.city)}</dd></div>
    <div class="m-item"><dt>${esc(l.date)}</dt><dd>${esc(fmtDate(order.createdAt, l.locale))}</dd></div>
    <div class="m-item"><dt>${esc(l.totalItems)}</dt><dd>${totalQty}</dd></div>
  </dl>
  <h2>${esc(l.items)} <span class="count">(${order.items.length})</span></h2>
  <ul class="olist">${rows}</ul>
  <div class="actions">
    <button class="btn" onclick="window.print()" type="button">🖨️ ${esc(l.print)}</button>
  </div>
</div>
</body>
</html>`;
}

function renderOrderNotFound(id) {
  return `<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>الطلب غير موجود</title>
<style>body{font-family:system-ui;background:#fbf8f3;color:#1a1a1a;text-align:center;padding:80px 20px;}h1{font-weight:400;color:#9c7a38}a{color:#9c7a38}</style>
</head><body><h1>الطلب غير موجود</h1><p>هذا الطلب (${esc(id)}) غير موجود أو انتهت صلاحيته.</p><p><a href="/">← العودة إلى الموقع</a></p></body></html>`;
}

async function handleOrderPage(env, id) {
  if (!env.ORDERS) return new Response('KV not bound', { status: 500 });
  if (!/^[a-z0-9]{3,12}$/.test(id)) return new Response('Bad id', { status: 400 });
  const raw = await env.ORDERS.get(`order:${id}`);
  if (!raw) {
    return new Response(renderOrderNotFound(id), {
      status: 404,
      headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' }
    });
  }
  const order = JSON.parse(raw);
  return new Response(renderOrderPage(id, order), {
    status: 200,
    headers: {
      'Content-Type': 'text/html; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Robots-Tag': 'noindex, nofollow'
    }
  });
}

// ===================== main router =====================

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const p = url.pathname;
    const m = request.method;

    // API routes
    if (p === '/api/orders') {
      if (m === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
      if (m === 'POST') return createOrder(request, env);
      return jsonResp({ error: 'method not allowed' }, 405);
    }
    let match = p.match(/^\/api\/orders\/([a-z0-9]{3,12})$/);
    if (match && m === 'GET') return getOrder(env, match[1]);

    if (p === '/api/admin/login' && m === 'POST') return adminLogin(request, env);
    if (p === '/api/admin/logout' && m === 'POST') return adminLogout();
    if (p === '/api/admin/me' && m === 'GET') return adminMe(request, env);
    if (p === '/api/admin/orders' && m === 'GET') return adminOrdersList(request, env);
    match = p.match(/^\/api\/admin\/order\/([a-z0-9]{3,12})$/);
    if (match && m === 'GET') return adminOrderDetails(request, env, match[1]);
    match = p.match(/^\/api\/admin\/order\/([a-z0-9]{3,12})\/status$/);
    if (match && m === 'POST') return adminOrderStatus(request, env, match[1]);
    match = p.match(/^\/api\/admin\/order\/([a-z0-9]{3,12})\/delete$/);
    if (match && m === 'POST') return adminOrderDelete(request, env, match[1]);

    // Furniture-invoicing cross-origin access (key auth, CORS enabled)
    if (p === '/api/fur/orders') {
      if (m === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
      if (m === 'GET') return furOrdersList(request, env, url);
      return jsonResp({ error: 'method not allowed' }, 405, CORS);
    }
    if (p === '/api/fur/catalog') {
      if (m === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
      if (m === 'GET') return furCatalog(request, env, url);
      return jsonResp({ error: 'method not allowed' }, 405, CORS);
    }
    match = p.match(/^\/api\/fur\/order\/([a-z0-9]{3,12})$/);
    if (match) {
      if (m === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
      if (m === 'GET') return furOrderDetails(request, env, url, match[1]);
      return jsonResp({ error: 'method not allowed' }, 405, CORS);
    }
    match = p.match(/^\/api\/fur\/order\/([a-z0-9]{3,12})\/mark$/);
    if (match) {
      if (m === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
      if (m === 'POST') return furOrderMark(request, env, url, match[1]);
      return jsonResp({ error: 'method not allowed' }, 405, CORS);
    }

    // Public order page /o/:id
    match = p.match(/^\/o\/([a-z0-9]{3,12})\/?$/);
    if (match && m === 'GET') return handleOrderPage(env, match[1]);

    // Everything else: serve static asset
    return env.ASSETS.fetch(request);
  }
};
