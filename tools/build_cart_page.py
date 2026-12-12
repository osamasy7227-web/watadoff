#!/usr/bin/env python3
"""Build cart.html (ar/en/tr) — a standalone cart page instead of a dialog.
Uses full window.P (so items added from anywhere render correctly).
Reuses app.js cart logic by exposing the dialog element inline.
"""
import json, re, os

PRICES = json.load(open('/home/claude/watadoff/tools/sale_prices.json'))

T = {
    'ar': {
        'title': 'سلة التسوق | وتد — Watad',
        'desc': 'راجع طلبك وأرسله عبر واتساب',
        'hero_title': 'سلة التسوق',
        'hero_sub': 'راجع القطع وأكمل الطلب',
        'continue_shopping': 'متابعة التسوق ←',
    },
    'en': {
        'title': 'Shopping Cart | Watad',
        'desc': 'Review your order and send via WhatsApp',
        'hero_title': 'Shopping Cart',
        'hero_sub': 'Review items and complete your order',
        'continue_shopping': 'Continue shopping ←',
    },
    'tr': {
        'title': 'Alışveriş Sepeti | Watad',
        'desc': "Siparişinizi gözden geçirin ve WhatsApp'tan gönderin",
        'hero_title': 'Alışveriş Sepeti',
        'hero_sub': 'Ürünleri gözden geçirin ve siparişi tamamlayın',
        'continue_shopping': 'Alışverişe devam et ←',
    },
}

CSS = """
<style>
.cart-page{padding:60px 24px 80px;background:#faf7f0;min-height:70vh}
.cart-page .wrap-i{max-width:900px;margin:0 auto}
.cart-page .page-head{text-align:center;margin-bottom:40px}
.cart-page .page-head .sub{display:inline-block;text-transform:uppercase;letter-spacing:3px;font-size:12px;color:#b8945a;font-weight:600;margin-bottom:12px}
.cart-page .page-head h1{font-size:clamp(32px,5vw,48px);margin:0 0 16px;color:#1a1510;font-weight:800}
.cart-page .continue{color:#b8945a;text-decoration:none;font-weight:600;font-size:14px;padding:8px 16px;border:1px solid #d4a855;border-radius:999px;display:inline-block;background:#fff}
.cart-page .continue:hover{background:#d4a855;color:#fff}
.cart-page-body{background:#fff;border-radius:18px;padding:32px;box-shadow:0 10px 40px rgba(26,21,16,.08);border:1px solid #efe9db}

/* Override dialog-only styles — reuse app.js-generated markup */
#cart-inline{display:block;padding:0}
#cart-inline .chead{display:none}
#cart-inline .cempty{text-align:center;padding:60px 20px;font-size:16px;color:#8a7b60}

/* Pretty cart item */
#cart-inline .clist{list-style:none;margin:0;padding:0}
#cart-inline .oi{display:flex;gap:16px;padding:20px 0;border-bottom:1px solid #efe9db;align-items:flex-start}
#cart-inline .oi img{width:100px;height:100px;object-fit:cover;border-radius:12px;border:1px solid #efe9db;flex-shrink:0}
#cart-inline .cinfo{flex:1;min-width:0}
#cart-inline .cinfo b{display:block;font-size:15px;color:#1a1510;margin-bottom:4px;line-height:1.4}
#cart-inline .cinfo .code{font-size:12px;color:#8a7b60;font-weight:600;letter-spacing:.5px}
#cart-inline .crow{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-top:12px}
#cart-inline .crow .lbl{font-size:13px;color:#8a7b60}
#cart-inline .qty{display:inline-flex;align-items:center;background:#faf7f0;border-radius:999px;border:1px solid #efe9db}
#cart-inline .qty button{background:none;border:0;width:32px;height:32px;cursor:pointer;color:#1a1510;font-size:16px;font-weight:700}
#cart-inline .qty button:hover{background:#d4a855;color:#fff;border-radius:999px}
#cart-inline .qty span{min-width:30px;text-align:center;font-weight:600;font-size:14px;color:#1a1510}
#cart-inline .rm{background:#fff;border:1px solid #efe9db;color:#8a7b60;padding:7px 14px;border-radius:999px;font-size:12px;cursor:pointer}
#cart-inline .rm:hover{border-color:#c53030;color:#c53030}
#cart-inline .price-row{margin-top:10px;font-size:15px}
#cart-inline .price-row .price-old{text-decoration:line-through;color:#aaa;margin-inline-end:8px;font-size:13px}
#cart-inline .price-row .price-new{color:#2a7a23;font-weight:800;font-size:16px}
#cart-inline .cnote{display:block;margin-top:12px}
#cart-inline .cnote span{display:block;font-size:12px;color:#8a7b60;margin-bottom:6px}
#cart-inline .cnote textarea{width:100%;padding:10px;border:1px solid #efe9db;border-radius:10px;font-family:inherit;font-size:13px;background:#faf7f0;resize:vertical}

/* Form */
#cart-inline .cform{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:24px}
#cart-inline .cform label{display:block}
#cart-inline .cform label span{display:block;font-size:13px;color:#4a4036;margin-bottom:6px;font-weight:500}
#cart-inline .cform label input{width:100%;padding:12px 14px;border:1px solid #efe9db;border-radius:10px;font-family:inherit;font-size:14px;background:#faf7f0}
#cart-inline .cform label input:focus{outline:none;border-color:#d4a855;background:#fff}
#cart-inline .cfoot{margin-top:24px}
#cart-inline .cfoot .agree{font-size:12px;color:#8a7b60;margin:0 0 12px}
#cart-inline .cfoot .agree a{color:#b8945a;text-decoration:underline}
#cart-inline .cfoot .btn.gold{width:100%;background:linear-gradient(135deg,#d4a855,#b8945a);color:#1a1510;border:0;padding:18px;border-radius:14px;font-size:17px;font-weight:800;cursor:pointer;box-shadow:0 8px 24px rgba(212,168,85,.4)}
#cart-inline .cfoot .btn.gold:hover{transform:translateY(-2px);box-shadow:0 12px 32px rgba(212,168,85,.55)}
#cart-inline .cfoot .linkb{display:block;width:100%;background:none;border:0;color:#8a7b60;text-decoration:underline;margin-top:14px;padding:8px;cursor:pointer;font-size:13px}
#cart-inline .cfoot .o-send-msg{margin:12px 0;padding:12px;border-radius:10px;background:#fef0e6;color:#c53030;font-size:13px}

/* Progress block + totals */
#cart-inline .pkg-block{background:linear-gradient(135deg,#fff8e8,#fbeecc);border:1px solid #e9d7a5;border-radius:14px;padding:16px 20px;margin:0 0 20px}
#cart-inline .pkg-block.active{background:linear-gradient(135deg,#eaf7ea,#d9f0d9);border-color:#a5d8a0}
#cart-inline .pkg-block .pkg-title{font-size:15px;font-weight:700;color:#6b4e18;margin-bottom:10px}
#cart-inline .pkg-block.active .pkg-title{color:#255f1e}
#cart-inline .pkg-block .pkg-title strong{font-weight:800;color:#b8945a}
#cart-inline .pkg-block.active .pkg-title strong{color:#2a7a23}
#cart-inline .pkg-block .pkg-bar{height:10px;background:rgba(0,0,0,.08);border-radius:999px;overflow:hidden}
#cart-inline .pkg-block .pkg-bar-fill{height:100%;background:linear-gradient(90deg,#d4a855,#b8945a);border-radius:999px;transition:width .4s ease}
#cart-inline .pkg-block .pkg-savings{font-size:14px;color:#255f1e}
#cart-inline .pkg-block .pkg-savings strong{font-size:18px;font-weight:800}
#cart-inline .totals-block{background:#faf7f0;border:1px solid #ead9c2;border-radius:14px;padding:18px 22px;margin:24px 0 10px}
#cart-inline .totals-block .total-row{display:flex;justify-content:space-between;align-items:center;font-size:17px;font-weight:600;color:#3c372d;padding:4px 0}
#cart-inline .totals-block .total-row.saved{color:#2a7a23;font-size:14px}
#cart-inline .totals-block .total-row span:last-child{font-weight:800;font-size:22px}

@media (max-width:600px){
  .cart-page{padding:40px 16px 60px}
  .cart-page-body{padding:20px}
  #cart-inline .oi img{width:80px;height:80px}
  #cart-inline .cform{grid-template-columns:1fr}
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

    main_content = f"""<main>
<section class="cart-page">
  <div class="wrap-i">
    <div class="page-head">
      <span class="sub">🛒</span>
      <h1>{t['hero_title']}</h1>
      <a href="collections.html" class="continue">{t['continue_shopping']}</a>
    </div>
    <div class="cart-page-body">
      <div id="cart-inline"></div>
    </div>
  </div>
</section>
</main>"""

    html = re.sub(r'<main>.*?</main>', main_content, html, count=1, flags=re.DOTALL)
    html = html.replace('</head>', CSS + '</head>', 1)

    inject = """
<script>
// Render cart inline on page (not in dialog)
(function(){
  function renderInline(){
    var cart = [];
    try { cart = JSON.parse(localStorage.getItem('watad-order') || '[]'); } catch(e){}
    var container = document.getElementById('cart-inline');
    if (!container) return;
    var UI = window.UI || {};
    var P = window.P || [];
    var lang = document.documentElement.lang || 'ar';
    var T = ({
      ar: { unit: 'سعر مفرد', pkg: 'باكيج', total: 'المجموع', savings: 'وفرت', add_more: 'أضف', unlock: 'لتفعيل خصم 17.6%', unlocked: 'خصم الباكيج 17.6% مُفعّل 🎉', empty: 'السلة فارغة. اذهب للتصفح لإضافة قطع.' },
      en: { unit: 'Unit', pkg: 'Pkg', total: 'Total', savings: 'Saved', add_more: 'Add', unlock: 'to unlock 17.6% off', unlocked: '17.6% package discount unlocked 🎉', empty: 'Cart is empty. Browse products to add items.' },
      tr: { unit: 'Birim', pkg: 'Paket', total: 'Toplam', savings: 'Tasarruf', add_more: 'Ekle', unlock: '%17.6 indirim için', unlocked: '%17.6 paket indirimi aktif 🎉', empty: 'Sepet boş. Ürün eklemek için göz atın.' }
    })[lang] || {};

    if (!cart.length) {
      container.innerHTML = '<p class="cempty">' + T.empty + '</p>';
      return;
    }

    // Totals
    var PKG_THRESH = 900;
    function priceFor(code){
      var p = P.find(function(x){ return x.code === code; });
      return p ? (p.priceUsd || 0) : 0;
    }
    function priceForPkg(code){
      var p = P.find(function(x){ return x.code === code; });
      return p ? (p.priceUsdPkg || 0) : 0;
    }
    var sumUnit = cart.reduce(function(s,i){ return s + priceFor(i.code) * i.qty; }, 0);
    var sumPkg = cart.reduce(function(s,i){ return s + priceForPkg(i.code) * i.qty; }, 0);
    var active = sumUnit >= PKG_THRESH;
    var total = active ? sumPkg : sumUnit;
    var savings = active ? (sumUnit - sumPkg) : 0;
    var remaining = active ? 0 : (PKG_THRESH - sumUnit);
    var pct = Math.min(100, Math.round((sumUnit / PKG_THRESH) * 100));

    var progress = active
      ? '<div class="pkg-block active"><div class="pkg-title">✅ ' + T.unlocked + '</div><div class="pkg-savings">' + T.savings + ' <strong dir="ltr">$' + savings + '</strong></div></div>'
      : '<div class="pkg-block"><div class="pkg-title">🎁 ' + T.add_more + ' <strong dir="ltr">$' + remaining + '</strong> ' + T.unlock + '</div><div class="pkg-bar"><div class="pkg-bar-fill" style="width:' + pct + '%"></div></div></div>';

    var esc = function(s){ return String(s).replace(/[&<>"']/g, function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];}); };
    var nmOf = function(i){ var p = P.find(function(x){ return x.code === i.code; }); return p ? p.name : i.name; };

    var rows = cart.map(function(i, k){
      var u = priceFor(i.code), up = priceForPkg(i.code);
      var priceCell = active && u !== up
        ? '<span class="price-old" dir="ltr">$' + (u * i.qty) + '</span> <span class="price-new" dir="ltr">$' + (up * i.qty) + '</span>'
        : '<span class="price-new" dir="ltr">$' + (u * i.qty) + '</span>';
      return '<li class="oi">' +
        '<img src="' + esc(i.img) + '" alt="">' +
        '<div class="cinfo"><b>' + esc(nmOf(i)) + '</b><span class="code" dir="ltr">' + esc(i.code) + '</span>' +
        '<div class="crow"><span class="lbl">' + (UI.qty || 'الكمية') + '</span>' +
          '<div class="qty"><button type="button" data-k="' + k + '" data-q="-1">−</button><span>' + i.qty + '</span><button type="button" data-k="' + k + '" data-q="1">+</button></div>' +
          '<button type="button" class="rm" data-k="' + k + '" data-rm>' + (UI.remove || 'حذف') + '</button></div>' +
        '<div class="price-row">' + priceCell + '</div>' +
        '<label class="cnote"><span>' + (UI.o_note || 'ملاحظة') + '</span><textarea data-k="' + k + '" data-note rows="2">' + esc(i.note || '') + '</textarea></label>' +
        '</div></li>';
    }).join('');

    var totals = '<div class="totals-block">' +
      '<div class="total-row"><span>' + T.total + '</span><span dir="ltr">$' + total + '</span></div>' +
      (active ? '<div class="total-row saved"><span>' + T.savings + '</span><span dir="ltr">-$' + savings + '</span></div>' : '') +
      '</div>';

    var info = {};
    try { info = JSON.parse(localStorage.getItem('watad-order-info') || '{}'); } catch(e){}

    container.innerHTML = progress +
      '<ul class="clist">' + rows + '</ul>' +
      totals +
      '<div class="cform">' +
        '<label><span>' + (UI.o_name || 'الاسم') + ' *</span><input id="o-name" value="' + esc(info.name || '') + '" required></label>' +
        '<label><span>' + (UI.o_city || 'المدينة والبلد') + ' *</span><input id="o-city" value="' + esc(info.city || '') + '" required></label>' +
      '</div>' +
      '<div class="cfoot">' +
        '<p class="agree">' + (UI.pol_agree || 'بإرسال الطلب أوافق على') + ' <a href="' + (UI.pol_href || 'policy.html') + '">' + (UI.pol_t || 'سياسة الإلغاء والاسترجاع') + '</a></p>' +
        '<button id="o-send" type="button" class="btn gold block">' + (UI.o_send || 'إرسال الطلب عبر واتساب') + '</button>' +
        '<p id="o-send-msg" class="o-send-msg" hidden></p>' +
        '<button type="button" class="linkb" data-clear>' + (UI.o_clear || 'تفريغ السلة') + '</button>' +
      '</div>';
  }

  // Initial render
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', renderInline);
  } else {
    renderInline();
  }

  // Delegate cart events to the inline container
  document.addEventListener('click', function(e){
    if (!e.target.closest('#cart-inline')) return;
    var cart = [];
    try { cart = JSON.parse(localStorage.getItem('watad-order') || '[]'); } catch(_){}
    var info = {};
    try { info = JSON.parse(localStorage.getItem('watad-order-info') || '{}'); } catch(_){}

    var t = e.target.closest('button');
    if (!t) return;
    var k = +t.dataset.k;

    if (t.dataset.q) {
      cart[k].qty = Math.max(1, cart[k].qty + +t.dataset.q);
    } else if (t.hasAttribute('data-rm')) {
      cart.splice(k, 1);
    } else if (t.hasAttribute('data-clear')) {
      if (!confirm('تفريغ السلة بالكامل؟')) return;
      cart = [];
    } else if (t.id === 'o-send') {
      // Reuse app.js submitOrder by simulating cart dialog
      submitOrderInline(t);
      return;
    } else {
      return;
    }
    try { localStorage.setItem('watad-order', JSON.stringify(cart)); } catch(_){}
    renderInline();
    // Update badge
    var cn = document.getElementById('cartn');
    if (cn) cn.textContent = cart.reduce(function(s,i){ return s + (i.qty||1); }, 0);
  });

  // Form input handlers
  document.addEventListener('input', function(e){
    if (!e.target.closest('#cart-inline')) return;
    var cart = [];
    try { cart = JSON.parse(localStorage.getItem('watad-order') || '[]'); } catch(_){}
    var info = {};
    try { info = JSON.parse(localStorage.getItem('watad-order-info') || '{}'); } catch(_){}

    if (e.target.id === 'o-name') { info.name = e.target.value; localStorage.setItem('watad-order-info', JSON.stringify(info)); }
    else if (e.target.id === 'o-city') { info.city = e.target.value; localStorage.setItem('watad-order-info', JSON.stringify(info)); }
    else if (e.target.dataset.note !== undefined) {
      var k = +e.target.dataset.k;
      cart[k].note = e.target.value;
      localStorage.setItem('watad-order', JSON.stringify(cart));
    }
  });

  async function submitOrderInline(btn){
    var cart = [];
    try { cart = JSON.parse(localStorage.getItem('watad-order') || '[]'); } catch(_){}
    var info = {};
    try { info = JSON.parse(localStorage.getItem('watad-order-info') || '{}'); } catch(_){}
    var errEl = document.getElementById('o-send-msg');
    function setMsg(txt){ if(!errEl) return; errEl.textContent = txt||''; errEl.hidden = !txt; }

    if (!info.name || !info.name.trim() || !info.city || !info.city.trim()) {
      setMsg('يرجى كتابة الاسم والبلد قبل الإرسال');
      return;
    }

    var orig = btn.textContent;
    btn.disabled = true; btn.textContent = 'جاري الإرسال...';
    setMsg('');

    var langPath = location.pathname.startsWith('/tr/') ? 'tr' : (location.pathname.startsWith('/en/') ? 'en' : 'ar');

    try {
      var r = await fetch('/api/orders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: info.name.trim(),
          city: info.city.trim(),
          lang: langPath,
          items: cart.map(function(i){
            return { code: i.code, name: i.name, img: i.img, photo: i.photo || 0, qty: i.qty || 1, note: i.note || '' };
          })
        })
      });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      var d = await r.json();
      if (!d.id) throw new Error('no id');
      var UI = window.UI || {};
      var wa = UI.wa || '905314532317';
      var P = window.P || [];
      function priceFor(code){ var p = P.find(function(x){ return x.code === code; }); return p ? (p.priceUsd || 0) : 0; }
      function priceForPkg(code){ var p = P.find(function(x){ return x.code === code; }); return p ? (p.priceUsdPkg || 0) : 0; }
      var sumUnit = cart.reduce(function(s,i){ return s + priceFor(i.code) * i.qty; }, 0);
      var sumPkg = cart.reduce(function(s,i){ return s + priceForPkg(i.code) * i.qty; }, 0);
      var active = sumUnit >= 900;
      var total = active ? sumPkg : sumUnit;
      var lines = ['🛒 ' + (UI.o_head || 'طلب جديد — WATAD')];
      if (info.name) lines.push('👤 ' + info.name);
      if (info.city) lines.push('🌍 ' + info.city);
      lines.push('📦 ' + cart.length + ' قطع');
      lines.push('💰 $' + total + (active ? ' (خصم باكيج -$' + (sumUnit - sumPkg) + ')' : ''));
      lines.push('');
      lines.push('🔗 ' + location.origin + '/o/' + d.id);
      location.href = 'https://wa.me/' + wa + '?text=' + encodeURIComponent(lines.join('\\n'));
    } catch (err) {
      btn.disabled = false; btn.textContent = orig;
      setMsg('تعذّر إرسال الطلب. حاول مرة أخرى.');
    }
  }
})();
</script>
</body>"""

    html = html.replace('</body>', inject, 1)

    out_path = f'/home/claude/watadoff/{folder}cart.html'
    with open(out_path, 'w') as f:
        f.write(html)
    print(f"✅ {out_path}")

for lang in ['ar', 'en', 'tr']:
    build_for_lang(lang)
print("\n✅ 3 cart pages built")
