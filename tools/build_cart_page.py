#!/usr/bin/env python3
"""Build cart.html (ar/en/tr) — compact standalone cart page.
Layout: 2 columns on desktop
  LEFT (sidebar, sticky): summary — totals, discount, savings, WhatsApp CTA
  RIGHT (main): compact product rows (image + code + qty + price + note button)
Header shows piece count.
"""
import json, re, os

PRICES = json.load(open('/home/claude/watadoff/tools/sale_prices.json'))

T = {
    'ar': {
        'title': 'سلة التسوق | وتد — Watad',
        'desc': 'راجع طلبك وأرسله عبر واتساب',
        'hero_title': 'سلة التسوق',
        'items_count': 'قطعة في السلة',
        'items_count_one': 'قطعة واحدة',
        'items_count_two': 'قطعتين',
        'back': '← متابعة التسوق',
        'summary': 'ملخص الطلب',
        'subtotal': 'الإجمالي قبل الخصم',
        'discount': 'خصم الباكيج',
        'total': 'المجموع',
        'unlock_hint': 'أضف',
        'unlock_hint_after': 'لتفعيل خصم 17.6%',
        'unlocked': 'خصم 17.6% مُفعّل',
        'send_wa': 'إرسال الطلب عبر واتساب',
        'empty': 'سلة فارغة',
        'empty_sub': 'ابدأ بتصفح المنتجات',
        'name_field': 'الاسم الكامل',
        'city_field': 'المدينة والبلد',
        'note_placeholder': 'ملاحظة…',
        'add_note': 'ملاحظة',
        'remove': 'حذف',
        'qty': 'الكمية',
        'clear': 'تفريغ السلة',
        'browse': 'تصفح المنتجات',
    },
    'en': {
        'title': 'Shopping Cart | Watad',
        'desc': 'Review your order and send via WhatsApp',
        'hero_title': 'Shopping Cart',
        'items_count': 'items in cart',
        'items_count_one': '1 item',
        'items_count_two': '2 items',
        'back': '← Continue shopping',
        'summary': 'Order summary',
        'subtotal': 'Subtotal',
        'discount': 'Package discount',
        'total': 'Total',
        'unlock_hint': 'Add',
        'unlock_hint_after': 'to unlock 17.6% off',
        'unlocked': '17.6% discount active',
        'send_wa': 'Send order via WhatsApp',
        'empty': 'Cart is empty',
        'empty_sub': 'Browse products to start',
        'name_field': 'Full name',
        'city_field': 'City and country',
        'note_placeholder': 'Note…',
        'add_note': 'Note',
        'remove': 'Remove',
        'qty': 'Qty',
        'clear': 'Clear cart',
        'browse': 'Browse products',
    },
    'tr': {
        'title': 'Alışveriş Sepeti | Watad',
        'desc': 'Siparişinizi gözden geçirin',
        'hero_title': 'Alışveriş Sepeti',
        'items_count': 'ürün sepette',
        'items_count_one': '1 ürün',
        'items_count_two': '2 ürün',
        'back': '← Alışverişe devam',
        'summary': 'Sipariş özeti',
        'subtotal': 'Ara toplam',
        'discount': 'Paket indirimi',
        'total': 'Toplam',
        'unlock_hint': 'Ekle',
        'unlock_hint_after': '%17.6 indirim için',
        'unlocked': '%17.6 indirim aktif',
        'send_wa': "WhatsApp'tan gönder",
        'empty': 'Sepet boş',
        'empty_sub': 'Ürünlere göz atarak başlayın',
        'name_field': 'Tam ad',
        'city_field': 'Şehir ve ülke',
        'note_placeholder': 'Not…',
        'add_note': 'Not',
        'remove': 'Sil',
        'qty': 'Adet',
        'clear': 'Sepeti boşalt',
        'browse': 'Ürünlere göz at',
    },
}

CSS = """
<style>
.cart-pg{padding:28px 20px 60px;background:#faf7f0;min-height:70vh}
.cart-pg .wrap-c{max-width:1200px;margin:0 auto}

/* Header bar: title + items count + back */
.cart-pg .bar{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px 20px;background:#fff;border:1px solid #efe9db;border-radius:14px;margin-bottom:20px;flex-wrap:wrap}
.cart-pg .bar h1{font-size:20px;margin:0;color:#1a1510;font-weight:700;display:flex;align-items:center;gap:10px}
.cart-pg .bar h1 .count-pill{background:linear-gradient(135deg,#d4a855,#b8945a);color:#1a1510;padding:4px 12px;border-radius:999px;font-size:14px;font-weight:800;min-width:32px;text-align:center}
.cart-pg .bar .back{color:#b8945a;text-decoration:none;font-weight:600;font-size:13px;padding:8px 16px;border:1px solid #d4a855;border-radius:999px;background:#fff;transition:all .2s;white-space:nowrap}
.cart-pg .bar .back:hover{background:#d4a855;color:#fff}

/* 2-column grid with areas (desktop) */
.cart-grid{display:grid;grid-template-columns:1fr 340px;grid-template-areas:"items summary";gap:20px;align-items:start}
html[dir="rtl"] .cart-grid{grid-template-columns:1fr 340px}
.cart-items{grid-area:items}
.cart-summary{grid-area:summary}

/* LEFT: product list */
.cart-items{background:#fff;border:1px solid #efe9db;border-radius:14px;overflow:hidden}
.cart-items .item{display:grid;grid-template-columns:72px 1fr auto auto;gap:14px;align-items:center;padding:14px 16px;border-bottom:1px solid #efe9db;position:relative}
.cart-items .item:last-child{border-bottom:0}
.cart-items .item .thumb{width:72px;height:72px;border-radius:10px;object-fit:cover;background:#f0e9d5;border:1px solid #efe9db}
.cart-items .item .meta{min-width:0}
.cart-items .item .meta .name{font-size:14px;font-weight:600;color:#1a1510;margin:0 0 3px;line-height:1.35;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.cart-items .item .meta .code{font-size:11px;color:#8a7b60;font-weight:600;letter-spacing:.5px;margin-bottom:6px;display:inline-block}
.cart-items .item .meta .note-btn{background:none;border:1px dashed #d4a855;color:#b8945a;padding:3px 10px;border-radius:999px;font-size:11px;cursor:pointer;margin-inline-end:6px}
.cart-items .item .meta .note-btn:hover{background:#faf7f0}
.cart-items .item .meta .note-btn.has-note{background:#fef5db;border-style:solid;color:#8a6500}
.cart-items .item .meta .rm-btn{background:none;border:0;color:#aa5555;font-size:11px;cursor:pointer;padding:3px 8px}
.cart-items .item .meta .rm-btn:hover{text-decoration:underline}
.cart-items .item .qty-ctrl{display:inline-flex;align-items:center;background:#faf7f0;border-radius:999px;border:1px solid #efe9db;height:32px}
.cart-items .item .qty-ctrl button{background:none;border:0;width:30px;height:30px;cursor:pointer;color:#1a1510;font-size:15px;font-weight:700;display:flex;align-items:center;justify-content:center}
.cart-items .item .qty-ctrl button:hover{color:#b8945a}
.cart-items .item .qty-ctrl span{min-width:26px;text-align:center;font-weight:600;font-size:13px;color:#1a1510}
.cart-items .item .price-cell{text-align:end;min-width:80px}
.cart-items .item .price-cell .new{color:#2a7a23;font-weight:800;font-size:15px;display:block}
.cart-items .item .price-cell .old{color:#aaa;text-decoration:line-through;font-size:11px;display:block;margin-top:2px}
.cart-items .item .note-row{grid-column:1/-1;padding-top:8px;display:none}
.cart-items .item.note-open .note-row{display:block}
.cart-items .item .note-row textarea{width:100%;padding:8px 10px;border:1px solid #efe9db;border-radius:8px;font-family:inherit;font-size:12px;background:#faf7f0;resize:vertical;min-height:48px}
.cart-items .item .note-row textarea:focus{outline:none;border-color:#d4a855;background:#fff}

/* Empty state */
.cart-empty{padding:60px 20px;text-align:center;background:#fff;border:1px solid #efe9db;border-radius:14px}
.cart-empty .ic{font-size:48px;margin-bottom:10px}
.cart-empty h3{margin:0 0 6px;font-size:18px;color:#1a1510}
.cart-empty p{margin:0 0 16px;color:#8a7b60;font-size:14px}
.cart-empty a{display:inline-block;background:linear-gradient(135deg,#d4a855,#b8945a);color:#1a1510;padding:11px 24px;border-radius:999px;font-weight:700;text-decoration:none;font-size:14px}

/* RIGHT: summary (sticky) */
.cart-summary{position:sticky;top:20px;background:#fff;border:1px solid #efe9db;border-radius:14px;padding:20px;box-shadow:0 2px 12px rgba(26,21,16,.04)}
.cart-summary h2{margin:0 0 16px;font-size:15px;color:#8a7b60;text-transform:uppercase;letter-spacing:1.5px;font-weight:700}
.cart-summary .unlock-hint{background:linear-gradient(135deg,#fff8e8,#fbeecc);border:1px solid #e9d7a5;border-radius:10px;padding:10px 12px;margin-bottom:14px;font-size:12.5px;color:#6b4e18;line-height:1.5}
.cart-summary .unlock-hint strong{color:#b8945a;font-weight:800}
.cart-summary .unlock-hint .bar{height:5px;background:rgba(0,0,0,.08);border-radius:999px;margin-top:8px;overflow:hidden}
.cart-summary .unlock-hint .bar-fill{height:100%;background:linear-gradient(90deg,#d4a855,#b8945a);border-radius:999px;transition:width .4s}
.cart-summary .unlock-active{background:linear-gradient(135deg,#eaf7ea,#d9f0d9);border:1px solid #a5d8a0;border-radius:10px;padding:10px 12px;margin-bottom:14px;font-size:13px;color:#255f1e;font-weight:700;text-align:center}
.cart-summary .row{display:flex;justify-content:space-between;align-items:center;padding:6px 0;font-size:13.5px;color:#4a4036}
.cart-summary .row.saved{color:#2a7a23;font-weight:600}
.cart-summary .row.total{border-top:1px solid #efe9db;padding-top:12px;margin-top:6px;font-size:17px;font-weight:800;color:#1a1510}
.cart-summary .row.total span:last-child{font-size:22px;color:#b8945a}
.cart-summary .form{margin-top:16px;display:grid;gap:10px}
.cart-summary .form label{display:block}
.cart-summary .form label span{display:block;font-size:11px;color:#8a7b60;margin-bottom:4px;font-weight:600;text-transform:uppercase;letter-spacing:.5px}
.cart-summary .form input{width:100%;padding:10px 12px;border:1px solid #efe9db;border-radius:8px;font-family:inherit;font-size:13px;background:#faf7f0}
.cart-summary .form input:focus{outline:none;border-color:#d4a855;background:#fff}
.cart-summary .cta{width:100%;background:linear-gradient(135deg,#25d366,#128c7e);color:#fff;border:0;padding:14px;border-radius:12px;font-size:14px;font-weight:800;cursor:pointer;margin-top:14px;box-shadow:0 6px 18px rgba(37,211,102,.3);display:flex;align-items:center;justify-content:center;gap:8px}
.cart-summary .cta:hover{transform:translateY(-1px);box-shadow:0 10px 24px rgba(37,211,102,.45)}
.cart-summary .err{margin:10px 0 0;padding:8px 10px;border-radius:8px;background:#fde5e5;color:#aa0000;font-size:12px;display:none}
.cart-summary .err.on{display:block}

/* Hide mobile footer on desktop */
.mobile-footer-form{display:none}
.cart-summary .clear-link{display:block;text-align:center;margin-top:10px;color:#aa5555;font-size:11.5px;text-decoration:underline;cursor:pointer;background:none;border:0;width:100%}

/* Mobile: stack columns */
/* ============== MOBILE: totally different layout ============== */
@media (max-width:860px){
  .cart-pg{padding:10px 10px 100px;background:#faf7f0}
  .cart-pg .wrap-c{padding:0}
  .cart-pg .bar{padding:10px 12px;border-radius:12px;margin-bottom:10px}
  .cart-pg .bar h1{font-size:15px}
  .cart-pg .bar h1 .count-pill{font-size:12px;padding:2px 9px;min-width:26px}
  .cart-pg .bar .back{padding:6px 12px;font-size:12px}
  
  /* Reorder: summary pill ABOVE items, items in main scroll */
  .cart-grid{display:block}
  
  /* COMPACT mobile summary — only the key numbers, no form yet */
  .cart-summary{
    position:static;
    padding:14px;
    border-radius:12px;
    margin-bottom:10px;
    box-shadow:none;
  }
  .cart-summary h2{display:none}
  .cart-summary .form{display:none}  /* form moved to bottom section */
  .cart-summary .cta{display:none}    /* cta moved to sticky footer */
  .cart-summary .clear-link{display:none}
  .cart-summary .err{display:none}
  .cart-summary .row{padding:3px 0;font-size:13px}
  .cart-summary .row.total{padding-top:8px;margin-top:4px;font-size:15px}
  .cart-summary .row.total span:last-child{font-size:20px}
  .cart-summary .unlock-hint,.cart-summary .unlock-active{margin-bottom:10px;padding:8px 10px;font-size:12px}
  
  /* ITEMS — stacked rows */
  .cart-items{border-radius:12px;overflow:visible}
  .cart-items .item{
    display:grid;
    grid-template-columns:56px 1fr auto;
    grid-template-rows:auto auto;
    column-gap:10px;
    row-gap:6px;
    padding:10px 12px;
    align-items:center;
  }
  .cart-items .item .thumb{width:56px;height:56px;grid-row:1/3}
  .cart-items .item .meta{grid-column:2/3;grid-row:1/2;align-self:end;padding-bottom:2px}
  .cart-items .item .meta .name{font-size:13px;-webkit-line-clamp:2;margin:0 0 2px}
  .cart-items .item .meta .code{font-size:10px;margin:0}
  
  .cart-items .item .qty-ctrl{grid-column:2/3;grid-row:2/3;justify-self:start;height:28px}
  .cart-items .item .qty-ctrl button{width:26px;height:26px;font-size:13px}
  .cart-items .item .qty-ctrl span{font-size:12px;min-width:20px}
  .cart-items .item .price-cell{grid-column:3/4;grid-row:1/3;align-self:center;text-align:end}
  .cart-items .item .price-cell .new{font-size:15px}
  .cart-items .item .price-cell .old{font-size:10px}
  .cart-items .item .note-row{grid-column:1/-1;grid-row:3}
  
  /* MOBILE bottom form + cta — fixed footer */
  .mobile-footer-form{
    background:#fff;
    border-top:1px solid #efe9db;
    padding:10px 12px 12px;
    position:fixed;
    left:0;right:0;bottom:0;
    z-index:100;
    box-shadow:0 -4px 20px rgba(0,0,0,.08);
  }
  .mobile-footer-form .form-row{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px}
  .mobile-footer-form input{width:100%;padding:9px 11px;border:1px solid #efe9db;border-radius:8px;font-size:13px;background:#faf7f0;font-family:inherit}
  .mobile-footer-form input:focus{outline:none;border-color:#d4a855;background:#fff}
  .mobile-footer-form .cta{
    width:100%;background:linear-gradient(135deg,#25d366,#128c7e);color:#fff;border:0;
    padding:13px;border-radius:10px;font-size:14px;font-weight:800;cursor:pointer;
    display:flex;align-items:center;justify-content:center;gap:6px
  }
  .mobile-footer-form .err{margin-top:8px;padding:6px 10px;border-radius:6px;background:#fde5e5;color:#aa0000;font-size:11px;display:none}
  .mobile-footer-form .clear-link-m{display:block;width:100%;background:none;border:0;color:#aa5555;font-size:11.5px;text-decoration:underline;margin-top:8px;padding:4px;cursor:pointer;text-align:center}
  .mobile-footer-form .err.on{display:block}
  .cart-empty{padding:40px 16px}
}
</style>
"""

def build_for_lang(lang):
    t = T[lang]
    folder = '' if lang == 'ar' else lang + '/'
    src = f'/home/claude/watadoff/{folder}index.html'
    with open(src) as f:
        html = f.read()
    html = re.sub(r'<title>.*?</title>', f'<title>{t["title"]}</title>', html, count=1)
    html = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{t["desc"]}"', html, count=1)
    html = re.sub(r'<link rel="canonical" href="[^"]+"', f'<link rel="canonical" href="https://watadlux.com/{folder}cart.html"', html)

    # Replace the index-page window.P (small subset) with the full 222-product catalog
    # from collections.html so cart price calculations work for every product.
    collections_src = f'/home/claude/watadoff/{folder}collections.html'
    if os.path.exists(collections_src):
        with open(collections_src) as f:
            coll_html = f.read()
        m = re.search(r'window\.P\s*=\s*(\[[\s\S]*?\]);', coll_html)
        if m:
            full_P = m.group(1)
            # Replace in cart.html's HTML (works regardless of surrounding whitespace)
            html = re.sub(r'window\.P\s*=\s*\[[\s\S]*?\];', f'window.P={full_P};', html, count=1)

    main_content = """<main>
<section class="cart-pg">
  <div class="wrap-c">
    <div class="bar">
      <h1>__HERO_TITLE__ <span class="count-pill" id="c-count">0</span></h1>
      <a href="collections.html" class="back">__BACK__</a>
    </div>
    <div class="cart-grid" id="cart-root"></div>
  </div>
</section>
</main>""".replace('__HERO_TITLE__', t['hero_title']).replace('__BACK__', t['back'])

    html = re.sub(r'<main>.*?</main>', main_content, html, count=1, flags=re.DOTALL)
    html = html.replace('</head>', CSS + '</head>', 1)

    labels = json.dumps(t, ensure_ascii=False)

    inject = """
<script>
window.CART_LABELS = __LABELS__;
(function(){
  var T = window.CART_LABELS;
  var PKG_THRESH = 900;

  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];}); }
  function isWoodCode(code){ return /^(WB|WD|WLB|WLD)-\d+$/.test(code); }
  function priceFor(code){ if(isWoodCode(code)) return 0; var p = (window.P || []).find(function(x){ return x.code === code; }); return p ? (p.priceUsd || 0) : 0; }
  function priceForPkg(code){ if(isWoodCode(code)) return 0; var p = (window.P || []).find(function(x){ return x.code === code; }); return p ? (p.priceUsdPkg || 0) : 0; }
  function nameOf(i){ var p = (window.P || []).find(function(x){ return x.code === i.code; }); return p ? p.name : i.name; }

  function readCart(){
    try { return JSON.parse(localStorage.getItem('watad-order') || '[]'); } catch(e){ return []; }
  }
  function writeCart(c){ try { localStorage.setItem('watad-order', JSON.stringify(c)); } catch(e){} }
  function readInfo(){
    try { return JSON.parse(localStorage.getItem('watad-order-info') || '{}'); } catch(e){ return {}; }
  }
  function writeInfo(i){ try { localStorage.setItem('watad-order-info', JSON.stringify(i)); } catch(e){} }

  function render(){
    var cart = readCart();
    var info = readInfo();
    var root = document.getElementById('cart-root');
    var countPill = document.getElementById('c-count');

    var totalQty = cart.reduce(function(s,i){ return s + (i.qty||1); }, 0);
    if (countPill) countPill.textContent = totalQty;
    // Also update global cart badge
    var globalBadge = document.getElementById('cartn');
    if (globalBadge) globalBadge.textContent = totalQty;
    var cb = document.getElementById('cartbtn');
    if (cb) cb.dataset.empty = (totalQty === 0) ? 'true' : 'false';

    if (!cart.length) {
      root.innerHTML = '<div class="cart-empty" style="grid-column:1/-1">' +
        '<div class="ic">🛒</div><h3>' + esc(T.empty) + '</h3>' +
        '<p>' + esc(T.empty_sub) + '</p>' +
        '<a href="collections.html">' + esc(T.browse) + '</a></div>';
      return;
    }

    var sumUnit = cart.reduce(function(s,i){ return s + priceFor(i.code) * i.qty; }, 0);
    var sumPkg = cart.reduce(function(s,i){ return s + priceForPkg(i.code) * i.qty; }, 0);
    var active = sumUnit >= PKG_THRESH;
    var total = active ? sumPkg : sumUnit;
    var savings = active ? (sumUnit - sumPkg) : 0;
    var remaining = active ? 0 : (PKG_THRESH - sumUnit);
    var pct = Math.min(100, Math.round((sumUnit / PKG_THRESH) * 100));

    // ITEMS column
    var itemsHtml = '<div class="cart-items" id="items-col">' +
      cart.map(function(i, k){
        var u = priceFor(i.code), up = priceForPkg(i.code);
        var shown = active ? up : u;
        var isWood = isWoodCode(i.code);
        var oldPrice = (!isWood && active && u !== up) ? '<span class="old" dir="ltr">$' + (u * i.qty) + '</span>' : '';
        var hasNote = i.note && i.note.trim();
        return '<div class="item" data-k="' + k + (hasNote ? '" data-has-note="1' : '') + '">' +
          '<img class="thumb" src="' + esc(i.img) + '" alt="">' +
          '<div class="meta">' +
            '<p class="name">' + esc(nameOf(i)) + '</p>' +
            '<span class="code" dir="ltr">' + esc(i.code) + '</span>' +
            '<div>' +
              '<button type="button" class="note-btn' + (hasNote ? ' has-note' : '') + '" data-note-toggle="' + k + '">📝 ' + esc(T.add_note) + '</button>' +
              '<button type="button" class="rm-btn" data-rm="' + k + '">✕ ' + esc(T.remove) + '</button>' +
            '</div>' +
          '</div>' +
          '<div class="qty-ctrl">' +
            '<button type="button" data-q="-1" data-k="' + k + '">−</button>' +
            '<span>' + i.qty + '</span>' +
            '<button type="button" data-q="1" data-k="' + k + '">+</button>' +
          '</div>' +
          '<div class="price-cell">' +
            (isWood 
              ? '<span class="new" style="font-size:12px;color:#b8945a" dir="rtl">عبر واتساب</span>'
              : '<span class="new" dir="ltr">$' + (shown * i.qty) + '</span>' + oldPrice) +
          '</div>' +
          '<div class="note-row">' +
            '<textarea data-note-input="' + k + '" rows="2" placeholder="' + esc(T.note_placeholder) + '">' + esc(i.note || '') + '</textarea>' +
          '</div>' +
        '</div>';
      }).join('') +
    '</div>';

    // SUMMARY column
    var hintBlock = active
      ? '<div class="unlock-active">✅ ' + esc(T.unlocked) + ' 🎉</div>'
      : '<div class="unlock-hint">🎁 ' + esc(T.unlock_hint) + ' <strong dir="ltr">$' + remaining + '</strong> ' + esc(T.unlock_hint_after) +
        '<div class="bar"><div class="bar-fill" style="width:' + pct + '%"></div></div></div>';

    var summaryHtml = '<aside class="cart-summary">' +
      '<h2>' + esc(T.summary) + '</h2>' +
      hintBlock +
      '<div class="row"><span>' + esc(T.subtotal) + '</span><span dir="ltr">$' + sumUnit + '</span></div>' +
      (active ? '<div class="row saved"><span>' + esc(T.discount) + '</span><span dir="ltr">-$' + savings + '</span></div>' : '') +
      '<div class="row total"><span>' + esc(T.total) + '</span><span dir="ltr">$' + total + '</span></div>' +
      '<div class="form">' +
        '<label><span>' + esc(T.name_field) + ' *</span><input id="s-name" value="' + esc(info.name || '') + '" autocomplete="name" required></label>' +
        '<label><span>' + esc(T.city_field) + ' *</span><input id="s-city" value="' + esc(info.city || '') + '" required></label>' +
      '</div>' +
      '<button type="button" class="cta" id="send-wa">💬 ' + esc(T.send_wa) + '</button>' +
      '<p class="err" id="send-err"></p>' +
      '<button type="button" class="clear-link" id="clear-cart">' + esc(T.clear) + '</button>' +
    '</aside>';

    // Mobile footer form (hidden on desktop via CSS)
    var mobileFooter = '<div class="mobile-footer-form" id="m-footer">' +
      '<div class="form-row">' +
        '<input type="text" id="s-name-m" value="' + esc(info.name || '') + '" placeholder="' + esc(T.name_field) + ' *" autocomplete="name">' +
        '<input type="text" id="s-city-m" value="' + esc(info.city || '') + '" placeholder="' + esc(T.city_field) + ' *">' +
      '</div>' +
      '<button type="button" class="cta" id="send-wa-m">💬 ' + esc(T.send_wa) + '</button>' +
      '<p class="err" id="send-err-m"></p>' +
      '<button type="button" class="clear-link-m" id="clear-cart-m">' + esc(T.clear) + '</button>' +
    '</div>';
    root.innerHTML = itemsHtml + summaryHtml;
    // Append mobile footer to body (only shown on mobile)
    var oldFooter = document.getElementById('m-footer');
    if (oldFooter) oldFooter.remove();
    document.body.insertAdjacentHTML('beforeend', mobileFooter);
  }

  // Event handlers
  document.addEventListener('click', function(e){
    var root = document.getElementById('cart-root');
    if (!root) return;

    // Qty
    var qBtn = e.target.closest('[data-q]');
    if (qBtn) {
      var k = +qBtn.dataset.k;
      var cart = readCart();
      cart[k].qty = Math.max(1, (cart[k].qty || 1) + (+qBtn.dataset.q));
      writeCart(cart);
      render();
      return;
    }

    // Remove
    var rmBtn = e.target.closest('[data-rm]');
    if (rmBtn) {
      var k2 = +rmBtn.dataset.rm;
      var cart2 = readCart();
      cart2.splice(k2, 1);
      writeCart(cart2);
      render();
      return;
    }

    // Note toggle
    var noteBtn = e.target.closest('[data-note-toggle]');
    if (noteBtn) {
      var kk = noteBtn.dataset.noteToggle;
      var item = document.querySelector('.item[data-k="' + kk + '"]');
      if (item) {
        item.classList.toggle('note-open');
        if (item.classList.contains('note-open')) {
          var ta = item.querySelector('textarea');
          if (ta) ta.focus();
        }
      }
      return;
    }

    // Clear cart
    if (e.target.closest('#clear-cart') || e.target.closest('#clear-cart-m')) {
      if (confirm(T.clear + '؟')) {
        writeCart([]);
        render();
      }
      return;
    }

    // Send WA (desktop or mobile)
    if (e.target.closest('#send-wa') || e.target.closest('#send-wa-m')) {
      submitOrder(e.target.closest('#send-wa') || e.target.closest('#send-wa-m'));
      return;
    }
  });

  document.addEventListener('input', function(e){
    // Note input
    if (e.target.dataset && e.target.dataset.noteInput !== undefined) {
      var k = +e.target.dataset.noteInput;
      var cart = readCart();
      cart[k].note = e.target.value;
      writeCart(cart);
      // Update button indicator without full render (avoid blur)
      var item = document.querySelector('.item[data-k="' + k + '"]');
      var btn = item && item.querySelector('.note-btn');
      if (btn) {
        if (e.target.value.trim()) btn.classList.add('has-note');
        else btn.classList.remove('has-note');
      }
      return;
    }
    // Name/city (both desktop and mobile)
    if (e.target.id === 's-name' || e.target.id === 's-city' || e.target.id === 's-name-m' || e.target.id === 's-city-m') {
      var info = readInfo();
      if (e.target.id === 's-name' || e.target.id === 's-name-m') info.name = e.target.value;
      if (e.target.id === 's-city' || e.target.id === 's-city-m') info.city = e.target.value;
      writeInfo(info);
      // sync other input
      var sync = document.getElementById(e.target.id.includes('-m') ? e.target.id.replace('-m','') : e.target.id + '-m');
      if (sync && sync.value !== e.target.value) sync.value = e.target.value;
    }
  });

  async function submitOrder(btn){
    var cart = readCart();
    var info = readInfo();
    var errEl = document.getElementById('send-err') || document.getElementById('send-err-m');
    var errEl2 = document.getElementById('send-err-m');
    function setMsg(txt){
      if(errEl){ errEl.textContent = txt || ''; errEl.classList.toggle('on', !!txt); }
      if(errEl2 && errEl2 !== errEl){ errEl2.textContent = txt || ''; errEl2.classList.toggle('on', !!txt); }
    }

    if (!info.name || !info.name.trim() || !info.city || !info.city.trim()) {
      setMsg(T.name_field + ' / ' + T.city_field + ' *');
      return;
    }
    if (!cart.length) {
      setMsg(T.empty);
      return;
    }

    var orig = btn.innerHTML;
    btn.disabled = true; btn.textContent = '…';
    setMsg('');

    var langPath = location.pathname.startsWith('/tr/') ? 'tr' : (location.pathname.startsWith('/en/') ? 'en' : 'ar');

    // Calculate pricing BEFORE sending so the backend and the WhatsApp message agree
    var sumUnit = cart.reduce(function(s,i){ return s + priceFor(i.code) * i.qty; }, 0);
    var sumPkg = cart.reduce(function(s,i){ return s + priceForPkg(i.code) * i.qty; }, 0);
    var active = sumUnit >= PKG_THRESH;
    var total = active ? sumPkg : sumUnit;
    var discount = active ? (sumUnit - sumPkg) : 0;

    try {
      var r = await fetch('/api/orders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: info.name.trim(),
          city: info.city.trim(),
          lang: langPath,
          isPkg: active,
          sumUnit: sumUnit,
          sumPkg: sumPkg,
          discount: discount,
          total: total,
          items: cart.map(function(i){
            return {
              code: i.code, name: i.name, img: i.img,
              photo: i.photo || 0, qty: i.qty || 1, note: i.note || '',
              unitPrice: priceFor(i.code),
              pkgPrice: priceForPkg(i.code)
            };
          })
        })
      });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      var d = await r.json();
      if (!d.id) throw new Error('no id');

      var UI = window.UI || {};
      var wa = UI.wa || '905314532317';
      var lines = [UI.o_head || '🛒 طلب جديد — WATAD'];
      if (info.name) lines.push('👤 ' + info.name);
      if (info.city) lines.push('🌍 ' + info.city);
      lines.push('📦 ' + cart.reduce(function(s,i){ return s + (i.qty||1); }, 0) + ' قطع');
      lines.push('💰 $' + total + (active ? ' (خصم -$' + (sumUnit - sumPkg) + ')' : ''));
      lines.push('');
      lines.push('🔗 ' + location.origin + '/o/' + d.id);
      location.href = 'https://wa.me/' + wa + '?text=' + encodeURIComponent(lines.join('\\n'));
    } catch (err) {
      btn.disabled = false; btn.innerHTML = orig;
      setMsg('تعذّر الإرسال، حاول مجدداً');
    }
  }

  // Initial render
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', render);
  } else {
    render();
  }
})();
</script>
</body>""".replace('__LABELS__', labels)

    html = html.replace('</body>', inject, 1)

    out_path = f'/home/claude/watadoff/{folder}cart.html'
    with open(out_path, 'w') as f:
        f.write(html)
    print(f"✅ {out_path}")

for lang in ['ar', 'en', 'tr']:
    build_for_lang(lang)
print("\n✅ 3 compact cart pages built")
