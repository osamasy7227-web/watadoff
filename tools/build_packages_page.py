#!/usr/bin/env python3
"""Build packages.html (ar/en/tr) with:
- Full window.P (all 222 products) injected
- Package cards with floating price badges
- Modal that opens showing all items in the package with images/prices
- Clear "Add package to cart" CTA
"""
import json, re, os

PKGS = json.load(open('/home/claude/watadoff/tools/packages.json'))
PRICES = json.load(open('/home/claude/watadoff/tools/sale_prices.json'))

T = {
    'ar': {
        'title': 'الباكيجات الفاخرة | وتد — Watad',
        'desc': 'اكتشف 12 باكيج موبيليا فاخر من وتد. وفّر حتى 17.6% عند اختيار باكيج كامل.',
        'hero_title': 'الباكيجات الذهبية',
        'hero_sub': 'أثاث متكامل بأسعار منافسة',
        'hero_desc': 'اختر باكيج جاهز أو ابنِ باكيجك. عند مجموع $900 فأكثر، تحصل على خصم 17.6% تلقائياً على كل القطع.',
        'cta_browse': 'تصفح الباكيجات ↓',
        'cta_build': 'ابنِ باكيجك',
        'badge_save': 'وفر',
        'view_pkg': 'شاهد المحتوى',
        'add_pkg': 'أضف للسلة — ',
        'pkg_price': 'سعر الباكيج',
        'single_price': 'بدل',
        'items_in_pkg': 'محتويات الباكيج',
        'close': 'إغلاق',
        'piece': 'قطعة',
        'pieces': 'قطع',
        'why_title': 'لماذا الباكيج؟',
        'why_1': 'وفّر 17.6%',
        'why_2': 'تنسيق متكامل',
        'why_3': 'شحن وتغليف فاخر',
        'ship_note': '',
        'added': 'تمت الإضافة',
    },
    'en': {
        'title': 'Golden Packages | Watad — Luxury Furniture',
        'desc': 'Discover 12 luxury furniture packages from Watad. Save up to 17.6% on full sets.',
        'hero_title': 'The Golden Packages',
        'hero_sub': 'Complete furniture at competitive prices',
        'hero_desc': 'Pick a ready-made package or build your own. When your cart reaches $900+, you unlock an automatic 17.6% discount on every item.',
        'cta_browse': 'Browse Packages ↓',
        'cta_build': 'Build Your Package',
        'badge_save': 'Save',
        'view_pkg': 'View contents',
        'add_pkg': 'Add to cart — ',
        'pkg_price': 'Package price',
        'single_price': 'Instead of',
        'items_in_pkg': 'Package contents',
        'close': 'Close',
        'piece': 'piece',
        'pieces': 'pieces',
        'why_title': 'Why a Package?',
        'why_1': 'Save 17.6%',
        'why_2': 'Coordinated',
        'why_3': 'Premium shipping',
        'ship_note': '',
        'added': 'Added',
    },
    'tr': {
        'title': 'Altın Paketler | Watad — Lüks Mobilya',
        'desc': "Watad'ın 12 lüks mobilya paketini keşfedin. Tam setlerde %17.6'ya varan tasarruf.",
        'hero_title': 'Altın Paketler',
        'hero_sub': 'Rekabetçi fiyatlarla tam mobilya',
        'hero_desc': 'Hazır paket seçin veya kendi paketinizi oluşturun. Sepetiniz 900 dolara ulaştığında otomatik %17.6 indirim kazanırsınız.',
        'cta_browse': 'Paketlere Göz At ↓',
        'cta_build': 'Paketini Oluştur',
        'badge_save': 'Tasarruf',
        'view_pkg': 'İçeriği gör',
        'add_pkg': 'Sepete ekle — ',
        'pkg_price': 'Paket fiyatı',
        'single_price': 'Yerine',
        'items_in_pkg': 'Paket içeriği',
        'close': 'Kapat',
        'piece': 'parça',
        'pieces': 'parça',
        'why_title': 'Neden Paket?',
        'why_1': '%17.6 tasarruf',
        'why_2': 'Uyumlu parçalar',
        'why_3': 'Lüks paketleme',
        'ship_note': '',
        'added': 'Eklendi',
    },
}

CSS = """
<style>
.pkg-hero{position:relative;min-height:60vh;display:flex;align-items:center;background:linear-gradient(135deg,#1a1510 0%,#2a2117 100%);color:#fff;overflow:hidden}
.pkg-hero::before{content:"";position:absolute;inset:0;background:radial-gradient(circle at 20% 50%,rgba(212,168,85,.2) 0%,transparent 55%)}
.pkg-hero .content{position:relative;z-index:1;max-width:1200px;margin:0 auto;padding:80px 24px;width:100%;text-align:center}
.pkg-hero .sub{display:inline-block;text-transform:uppercase;letter-spacing:4px;font-size:13px;color:#d4a855;font-weight:600;margin-bottom:20px}
.pkg-hero h1{font-size:clamp(36px,6vw,64px);line-height:1.1;margin:0 0 16px;font-weight:800;background:linear-gradient(135deg,#d4a855 0%,#f5d892 50%,#b8945a 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.pkg-hero .lead{font-size:clamp(16px,2vw,19px);line-height:1.6;max-width:720px;margin:0 auto 32px;color:#d8d0c0}
.pkg-hero .ctas{display:flex;gap:14px;flex-wrap:wrap;justify-content:center}
.pkg-hero .cta-primary{background:linear-gradient(135deg,#d4a855 0%,#b8945a 100%);color:#1a1510;padding:16px 36px;border-radius:999px;font-weight:700;font-size:15px;text-decoration:none;box-shadow:0 10px 30px rgba(212,168,85,.4)}
.pkg-hero .cta-secondary{background:rgba(255,255,255,.1);backdrop-filter:blur(10px);color:#fff;padding:16px 32px;border-radius:999px;font-weight:600;font-size:15px;text-decoration:none;border:1px solid rgba(255,255,255,.25)}

.pkg-why{padding:48px 24px;background:#faf7f0}
.pkg-why .grid{max-width:1100px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:24px}
.pkg-why .cell{text-align:center;padding:20px}
.pkg-why .ic{width:60px;height:60px;border-radius:50%;background:linear-gradient(135deg,#d4a855,#b8945a);display:inline-flex;align-items:center;justify-content:center;font-size:28px;margin-bottom:14px;color:#fff}
.pkg-why .cell p{margin:0;color:#5a5346;font-size:15px;line-height:1.6;font-weight:500}

.pkg-grid-wrap{padding:60px 24px;background:#fff}
.pkg-grid-wrap .inner{max-width:1200px;margin:0 auto}
.pkg-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:28px}
.pkg-card{position:relative;background:#fff;border:1px solid #efe9db;border-radius:18px;transition:all .3s;display:flex;flex-direction:column;cursor:default;box-shadow:0 2px 10px rgba(0,0,0,.04)}
.pkg-card:hover{transform:translateY(-6px);box-shadow:0 20px 50px rgba(212,168,85,.25);border-color:#d4a855}
.pkg-card .pic{aspect-ratio:1/1;overflow:hidden;background:linear-gradient(135deg,#faf7f0,#f0e9d5);position:relative;border-radius:18px 18px 0 0}
.pkg-card .pic img{width:100%;height:100%;object-fit:cover;transition:transform .5s;display:block}
.pkg-card:hover .pic img{transform:scale(1.08)}
.pkg-card .price-badge{position:absolute;top:14px;right:14px;z-index:3;background:linear-gradient(135deg,#1a1510,#2a2117);color:#d4a855;padding:10px 16px;border-radius:999px;font-weight:800;font-size:18px;box-shadow:0 6px 20px rgba(0,0,0,.3);display:flex;align-items:center;gap:8px}
html[dir="rtl"] .pkg-card .price-badge{right:auto;left:14px}
.pkg-card .price-badge .old{font-size:12px;color:#8a7b60;text-decoration:line-through;font-weight:500}
.pkg-card .save-badge{position:absolute;top:14px;left:14px;background:#2a7a23;color:#fff;padding:6px 12px;border-radius:999px;font-size:12px;font-weight:700;box-shadow:0 4px 14px rgba(42,122,35,.4);z-index:3}
html[dir="rtl"] .pkg-card .save-badge{left:auto;right:14px}
.pkg-card .info{padding:22px;flex:1;display:flex;flex-direction:column;gap:10px;position:relative!important;background:#fff!important}
.pkg-card h3{margin:0!important;font-size:22px!important;font-weight:700!important;color:#2a2117!important;line-height:1.3!important;position:static!important}
.pkg-card .pkg-tagline{color:#8a7b60!important;font-size:14px!important;margin:0!important;line-height:1.5!important;position:static!important;background:transparent!important;padding:0!important;box-shadow:none!important;display:block!important}
.pkg-card .pkg-thumbs-row{display:flex!important;gap:8px;overflow-x:auto;padding:12px 0 4px;scrollbar-width:none;position:static!important}
.pkg-card .pkg-thumbs-row::-webkit-scrollbar{display:none}
.pkg-card .pkg-thumbs-row .thumb{flex:0 0 52px;width:52px;height:52px;border-radius:10px;overflow:hidden;background:#f0e9d5;border:1px solid #efe9db}
.pkg-card .pkg-thumbs-row .thumb img{width:100%;height:100%;object-fit:cover}
.pkg-card .pkg-thumbs-row .more{flex:0 0 52px;width:52px;height:52px;border-radius:10px;background:#faf7f0;border:1px solid #efe9db;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;color:#8a7b60}
.pkg-card .pkg-count-row{font-size:13px;color:#8a7b60;margin:4px 0;position:static!important}
.pkg-card .btn-add{margin-top:auto;width:100%;background:linear-gradient(135deg,#d4a855 0%,#b8945a 100%)!important;color:#1a1510!important;border:0;padding:16px!important;border-radius:12px!important;font-size:16px!important;font-weight:800!important;cursor:pointer!important;transition:all .2s;box-shadow:0 6px 20px rgba(212,168,85,.35);display:flex!important;align-items:center;justify-content:center;gap:6px;text-align:center;font-family:inherit}
.pkg-card .btn-add:hover{transform:translateY(-2px);box-shadow:0 10px 28px rgba(212,168,85,.5)}
.pkg-card .view-hint{text-align:center;color:#8a7b60;font-size:12px;margin-top:8px;letter-spacing:.3px;font-weight:500}
.pkg-card{cursor:pointer}
.pkg-card .btn-add:hover{transform:translateY(-2px);box-shadow:0 10px 28px rgba(212,168,85,.5)}
.pkg-card.custom{background:linear-gradient(135deg,#faf7f0 0%,#f0e9d5 100%);border:2px dashed #d4a855}
.pkg-card.custom .pic{background:linear-gradient(135deg,#d4a855 0%,#b8945a 100%);display:flex;align-items:center;justify-content:center}
.pkg-card.custom .pic::before{content:"🧩";font-size:80px;filter:drop-shadow(0 4px 12px rgba(0,0,0,.15))}

/* Modal */
.pkg-modal{border:0;background:transparent;padding:0;margin:0;max-width:100vw;max-height:100vh;width:100%;height:100%;overflow:visible}
.pkg-modal::backdrop{background:rgba(0,0,0,.65);backdrop-filter:blur(8px)}
.pkg-modal .mbox{max-width:900px;margin:40px auto;background:#fff;border-radius:18px;overflow:hidden;max-height:90vh;display:flex;flex-direction:column;box-shadow:0 30px 80px rgba(0,0,0,.4)}
.pkg-modal .mhead{padding:24px 28px;border-bottom:1px solid #efe9db;display:flex;justify-content:space-between;align-items:center;background:#faf7f0}
.pkg-modal .mhead h2{margin:0;font-size:22px;color:#2a2117}
.pkg-modal .mhead .x{background:#fff;border:1px solid #efe9db;width:36px;height:36px;border-radius:999px;cursor:pointer;font-size:18px}
.pkg-modal .mbody{padding:24px 28px;overflow-y:auto;flex:1}
.pkg-modal .prices-row{display:flex;justify-content:space-between;align-items:flex-end;padding:16px 20px;background:linear-gradient(135deg,#1a1510,#2a2117);color:#fff;border-radius:14px;margin-bottom:20px}
.pkg-modal .prices-row .lbl{font-size:12px;color:#d4a855;text-transform:uppercase;letter-spacing:1.5px;font-weight:600}
.pkg-modal .prices-row .main{font-size:36px;font-weight:800;color:#d4a855;line-height:1}
.pkg-modal .prices-row .old{font-size:14px;color:#8a7b60;text-decoration:line-through;margin-top:4px;display:block}
.pkg-modal .prices-row .right{text-align:end}
.pkg-modal .prices-row .save{background:#2a7a23;color:#fff;padding:6px 14px;border-radius:999px;font-size:13px;font-weight:700;display:inline-block;margin-top:4px}
.pkg-modal .items-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:14px;margin-bottom:20px}
.pkg-modal .item-card{background:#faf7f0;border:1px solid #efe9db;border-radius:12px;overflow:hidden}
.pkg-modal .item-card .ip{aspect-ratio:1;overflow:hidden;background:#f0e9d5}
.pkg-modal .item-card .ip img{width:100%;height:100%;object-fit:cover}
.pkg-modal .item-card .ii{padding:10px 12px}
.pkg-modal .item-card .ic{font-size:11px;color:#8a7b60;font-weight:600;letter-spacing:.5px}
.pkg-modal .item-card .in{font-size:13px;color:#2a2117;margin:4px 0 6px;line-height:1.3;font-weight:500;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:34px}
.pkg-modal .item-card .ipx{font-size:14px;color:#b8945a;font-weight:700}
.pkg-modal .mfoot{padding:16px 28px;border-top:1px solid #efe9db;background:#faf7f0}
.pkg-modal .mfoot .btn-add-main{width:100%;background:linear-gradient(135deg,#d4a855 0%,#b8945a 100%);color:#1a1510;border:0;padding:18px;border-radius:14px;font-size:17px;font-weight:800;cursor:pointer;box-shadow:0 8px 24px rgba(212,168,85,.4);display:flex;align-items:center;justify-content:center;gap:10px}
.pkg-modal .mfoot .btn-add-main:hover{transform:translateY(-2px);box-shadow:0 12px 32px rgba(212,168,85,.55)}
.pkg-modal .mfoot .btn-add-main.done{background:#2a7a23;color:#fff}

.pkg-foot-note{background:#2a2117;color:#d8d0c0;padding:40px 24px;text-align:center}
.pkg-foot-note p{margin:0 auto;max-width:720px;font-size:15px;line-height:1.7}
.pkg-foot-note strong{color:#d4a855}


@media(max-width:600px){
  .pkg-why{padding:24px 12px}
  .pkg-why .grid{grid-template-columns:repeat(3,1fr);gap:8px;max-width:100%}
  .pkg-why .cell{padding:8px 4px}
  .pkg-why .ic{width:40px;height:40px;font-size:18px;margin-bottom:6px}
  .pkg-why .cell p{font-size:11.5px;line-height:1.35;font-weight:600}
}
@media (max-width:600px){
  .pkg-grid{grid-template-columns:1fr;gap:20px}
  .pkg-card .info{padding:18px}
  .pkg-modal .mbox{margin:16px auto;max-width:calc(100vw - 32px)}
  .pkg-modal .mbody{padding:18px 20px}
  .pkg-modal .items-grid{grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px}
}
</style>
"""

def pkg_hero_image(pkg):
    """Choose a product image from the package items."""
    if pkg.get('custom'): return None
    first = pkg['items'][0] if pkg['items'] else None
    if first:
        return f"img/p/{first.lower()}-1.webp"
    return "img/og.jpg"

def card_html(pkg, lang, t, path_prefix=''):
    if pkg.get('custom'):
        return f"""
<article class="pkg-card custom">
  <div class="pic"></div>
  <div class="info">
    <h3>{pkg['name'][lang]}</h3>
    <p class="pkg-tagline">{pkg['tagline'][lang]}</p>
    <div class="actions">
      <a href="{path_prefix}collections.html" class="btn-add" style="text-decoration:none">{t['cta_build']} →</a>
    </div>
  </div>
</article>"""
    piece_count = len(pkg['items'])
    piece_word = t['pieces'] if piece_count > 1 else t['piece']
    hero_img = f"{path_prefix}{pkg_hero_image(pkg)}"
    # Thumbnails row
    thumbs_html = ''
    for code in pkg['items'][:5]:
        thumbs_html += f'<div class="thumb"><img src="{path_prefix}img/p/{code.lower()}-1.webp" alt="{code}" loading="lazy"></div>'
    if len(pkg['items']) > 5:
        thumbs_html += f'<div class="more">+{len(pkg["items"]) - 5}</div>'

    items_js = json.dumps(pkg['items'])
    return f"""
<article class="pkg-card" data-pkgid="{pkg['id']}" data-viewpkg="{pkg['id']}">
  <div class="pic">
    <img src="{hero_img}" alt="{pkg['name'][lang]}" loading="lazy">
    <span class="save-badge">{t['badge_save']} ${pkg['savings']}</span>
    <span class="price-badge" dir="ltr">${pkg['sale_pkg_total']}</span>
  </div>
  <div class="info">
    <h3>{pkg['name'][lang]}</h3>
    <p class="pkg-tagline">{pkg['tagline'][lang]}</p>
    <div class="pkg-count-row">{piece_count} {piece_word}</div>
    <div class="pkg-thumbs-row">{thumbs_html}</div>
    <button type="button" class="btn-add" data-addpkg="{pkg['id']}" data-items='{items_js}'>{t['add_pkg']}${pkg['sale_pkg_total']}</button>
    <div class="view-hint">👆 {t['view_pkg']}</div>
  </div>
</article>"""


def build_for_lang(lang):
    t = T[lang]
    folder = '' if lang == 'ar' else lang + '/'
    src = f'/home/claude/watadoff/{folder}index.html'
    with open(src) as f:
        html = f.read()
    # Replace title and meta description
    html = re.sub(r'<title>.*?</title>', f'<title>{t["title"]}</title>', html, count=1)
    html = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{t["desc"]}"', html, count=1)
    # Canonicals
    html = re.sub(r'<link rel="canonical" href="[^"]+"', f'<link rel="canonical" href="https://watadlux.com/{folder}packages.html"', html)
    html = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]+"', '<link rel="alternate" hreflang="ar" href="https://watadlux.com/packages.html"', html)
    html = re.sub(r'<link rel="alternate" hreflang="tr" href="[^"]+"', '<link rel="alternate" hreflang="tr" href="https://watadlux.com/tr/packages.html"', html)
    html = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]+"', '<link rel="alternate" hreflang="en" href="https://watadlux.com/en/packages.html"', html)
    html = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]+"', '<link rel="alternate" hreflang="x-default" href="https://watadlux.com/packages.html"', html)

    img_prefix = '' if lang == 'ar' else '../'
    cards = '\n'.join(card_html(pkg, lang, t, img_prefix) for pkg in PKGS)

    main_content = f"""<main>
<section class="pkg-hero">
  <div class="content">
    <span class="sub">✨ {t['hero_sub']}</span>
    <h1>{t['hero_title']}</h1>
    <p class="lead">{t['hero_desc']}</p>
    <div class="ctas">
      <a href="#packages" class="cta-primary">{t['cta_browse']}</a>
      <a href="collections.html" class="cta-secondary">{t['cta_build']}</a>
    </div>
  </div>
</section>

<section class="pkg-why">
  <div class="grid">
    <div class="cell"><div class="ic">💎</div><p>{t['why_1']}</p></div>
    <div class="cell"><div class="ic">🎨</div><p>{t['why_2']}</p></div>
    <div class="cell"><div class="ic">📦</div><p>{t['why_3']}</p></div>
  </div>
</section>

<section class="pkg-grid-wrap" id="packages">
  <div class="inner">
    <div class="pkg-grid">
{cards}
    </div>
  </div>
</section>

<dialog class="pkg-modal" id="pkgModal">
  <div class="mbox">
    <div class="mhead">
      <h2 id="pkgTitle"></h2>
      <button type="button" class="x" data-mclose aria-label="{t['close']}">✕</button>
    </div>
    <div class="mbody" id="pkgBody"></div>
    <div class="mfoot">
      <button type="button" class="btn-add-main" id="pkgAddMain">—</button>
    </div>
  </div>
</dialog>
</main>"""

    html = re.sub(r'<main>.*?</main>', main_content, html, count=1, flags=re.DOTALL)
    html = html.replace('</head>', CSS + '</head>', 1)

    # Inject packages data + handlers before </body>
    pkg_data = json.dumps(PKGS, ensure_ascii=False)
    prices_min = {k: {
        'sale_total_usd': PRICES[k].get('sale_total_usd'),
        'sale_pkg_total_usd': PRICES[k].get('sale_pkg_total_usd'),
    } for k in PRICES}
    prices_data = json.dumps(prices_min, ensure_ascii=False)

    tx = {
        'items_in_pkg': t['items_in_pkg'],
        'pkg_price': t['pkg_price'],
        'single_price': t['single_price'],
        'badge_save': t['badge_save'],
        'add_pkg': t['add_pkg'],
        'added': t['added'],
    }
    tx_json = json.dumps(tx, ensure_ascii=False)

    inject = f"""
<script>
window.PKGS = {pkg_data};
window.PKGPRICES = {prices_data};
window.PKGLABELS = {tx_json};
(function(){{
  var modal = document.getElementById('pkgModal');
  var titleEl = document.getElementById('pkgTitle');
  var bodyEl = document.getElementById('pkgBody');
  var addMainBtn = document.getElementById('pkgAddMain');
  var currentPkg = null;

  function getP(code){{
    return (window.P || []).find(function(x){{ return x.code === code; }});
  }}

  function openPkg(id){{
    var pkg = window.PKGS.find(function(p){{ return p.id === id; }});
    if(!pkg || pkg.custom) return;
    currentPkg = pkg;
    var lang = document.documentElement.lang || 'ar';
    titleEl.textContent = pkg.name[lang];
    var L = window.PKGLABELS;
    var itemsHtml = pkg.items.map(function(code){{
      var p = getP(code);
      var pr = (window.PKGPRICES[code] || {{}}).sale_pkg_total_usd || 0;
      var name = p ? p.name : code;
      var img = p && p.imgs ? p.imgs[0] : ('img/p/' + code.toLowerCase() + '-1.webp');
      return '<div class="item-card"><div class="ip"><img src="' + img + '" alt="' + name + '" loading="lazy"></div>' +
             '<div class="ii"><div class="ic">' + code + '</div><div class="in">' + name + '</div><div class="ipx" dir="ltr">$' + pr + '</div></div></div>';
    }}).join('');
    bodyEl.innerHTML =
      '<div class="prices-row">' +
        '<div><div class="lbl">' + L.pkg_price + '</div><div class="main" dir="ltr">$' + pkg.sale_pkg_total + '</div></div>' +
        '<div class="right"><div class="lbl">' + L.single_price + '</div><span class="old" dir="ltr">$' + pkg.sale_unit_total + '</span>' +
        '<div class="save">' + L.badge_save + ' $' + pkg.savings + '</div></div>' +
      '</div>' +
      '<h3 style="font-size:16px;margin:0 0 12px;color:#2a2117">' + L.items_in_pkg + ' (' + pkg.items.length + ')</h3>' +
      '<div class="items-grid">' + itemsHtml + '</div>';
    addMainBtn.textContent = L.add_pkg + '$' + pkg.sale_pkg_total;
    addMainBtn.classList.remove('done');
    if(!modal.open) modal.showModal();
  }}

  function addPkgToCart(items){{
    var cart = [];
    try{{ cart = JSON.parse(localStorage.getItem('watad-order') || '[]'); }} catch(_){{}}
    items.forEach(function(code){{
      var ex = cart.find(function(x){{ return x.code === code && x.photo === 0; }});
      if(ex){{ ex.qty++; }}
      else{{
        var p = getP(code);
        cart.push({{
          code: code,
          name: p ? p.name : code,
          img: p && p.imgs ? p.imgs[0] : ('img/p/' + code.toLowerCase() + '-1.webp'),
          photo: 0,
          qty: 1,
          note: ''
        }});
      }}
    }});
    try{{ localStorage.setItem('watad-order', JSON.stringify(cart)); }} catch(_){{}}
    var n = cart.reduce(function(s,i){{ return s + (i.qty||1); }}, 0);
    var cn = document.getElementById('cartn');
    if(cn) cn.textContent = n;
    var cb = document.getElementById('cartbtn');
    if(cb){{ cb.dataset.empty = 'false'; cb.classList.remove('bump'); void cb.offsetWidth; cb.classList.add('bump'); }}
    // CRITICAL: Reload so app.js re-reads cart from localStorage
    // Without this, the cart dialog shows empty even though items are saved
    setTimeout(function(){{ location.reload(); }}, 1200);
  }}

  document.addEventListener('click', function(e){{
    // If add button clicked - add to cart (stop propagation)
    var addBtn = e.target.closest('[data-addpkg]');
    if(addBtn){{
      e.preventDefault();
      e.stopPropagation();
      var items = JSON.parse(addBtn.dataset.items || '[]');
      addPkgToCart(items);
      var orig = addBtn.textContent;
      addBtn.textContent = '✓ ' + window.PKGLABELS.added;
      addBtn.style.background = '#2a7a23';
      addBtn.style.color = '#fff';
      setTimeout(function(){{ addBtn.textContent = orig; addBtn.style.background = ''; addBtn.style.color = ''; }}, 1800);
      return;
    }}
    // Click anywhere on card opens details modal
    var card = e.target.closest('[data-viewpkg]');
    if(card){{ e.preventDefault(); openPkg(card.dataset.viewpkg); return; }}
  }});

  if(modal){{
    modal.addEventListener('click', function(e){{
      if(e.target === modal || e.target.closest('[data-mclose]')){{ modal.close(); return; }}
    }});
  }}

  // Open specific package modal if URL has #pkg-XX fragment
  function openFromHash(){{
    var h = location.hash.replace('#', '');
    if(h && h.indexOf('pkg-') === 0){{
      setTimeout(function(){{ openPkg(h); }}, 100);
    }}
  }}
  if(document.readyState === 'loading'){{
    document.addEventListener('DOMContentLoaded', openFromHash);
  }}else{{
    openFromHash();
  }}
  window.addEventListener('hashchange', openFromHash);

  if(addMainBtn){{
    addMainBtn.addEventListener('click', function(){{
      if(!currentPkg) return;
      addPkgToCart(currentPkg.items);
      addMainBtn.textContent = '✓ ' + window.PKGLABELS.added;
      addMainBtn.classList.add('done');
      setTimeout(function(){{ modal.close(); }}, 1200);
    }});
  }}
}})();
</script>
</body>"""
    html = html.replace('</body>', inject, 1)

    out_path = f'/home/claude/watadoff/{folder}packages.html'
    with open(out_path, 'w') as f:
        f.write(html)
    print(f"✅ {out_path}")

for lang in ['ar', 'en', 'tr']:
    build_for_lang(lang)
print("\n✅ 3 packages pages rebuilt")
