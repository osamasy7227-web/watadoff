#!/usr/bin/env python3
"""Build packages.html for ar/en/tr languages using index.html as template.
Replaces main content with the luxury packages layout.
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
        'price_single': 'بالقطع',
        'price_pkg': 'سعر الباكيج',
        'items': 'المحتويات',
        'add_pkg': 'أضف الباكيج للسلة',
        'piece': 'قطعة',
        'pieces': 'قطع',
        'why_title': 'لماذا الباكيج؟',
        'why_1': 'توفير حتى 17.6% من السعر',
        'why_2': 'تنسيق كامل بين قطع صممت لتكون معاً',
        'why_3': 'شحن موحد وتغليف احترافي',
        'ship_note': 'التغليف شامل · الشحن حسب الدولة',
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
        'price_single': 'If bought separately',
        'price_pkg': 'Package price',
        'items': "What's included",
        'add_pkg': 'Add package to cart',
        'piece': 'piece',
        'pieces': 'pieces',
        'why_title': 'Why a Package?',
        'why_1': 'Save up to 17.6% on total price',
        'why_2': 'Perfect coordination between pieces',
        'why_3': 'Unified shipping and premium packaging',
        'ship_note': 'Packaging included · Shipping per country',
    },
    'tr': {
        'title': 'Altın Paketler | Watad — Lüks Mobilya',
        'desc': 'Watad\'ın 12 lüks mobilya paketini keşfedin. Tam setlerde %17.6\'ya varan tasarruf.',
        'hero_title': 'Altın Paketler',
        'hero_sub': 'Rekabetçi fiyatlarla tam mobilya',
        'hero_desc': 'Hazır paket seçin veya kendi paketinizi oluşturun. Sepetiniz 900 dolara ulaştığında otomatik %17.6 indirim kazanırsınız.',
        'cta_browse': 'Paketlere Göz At ↓',
        'cta_build': 'Paketini Oluştur',
        'badge_save': 'Tasarruf',
        'price_single': 'Ayrı ayrı alınırsa',
        'price_pkg': 'Paket fiyatı',
        'items': 'İçerik',
        'add_pkg': 'Paketi sepete ekle',
        'piece': 'parça',
        'pieces': 'parça',
        'why_title': 'Neden Paket?',
        'why_1': 'Toplam fiyatın %17.6\'sına kadar tasarruf',
        'why_2': 'Parçalar arasında mükemmel uyum',
        'why_3': 'Birleşik nakliye ve lüks paketleme',
        'ship_note': 'Ambalaj dahil · Nakliye ülkeye göre',
    },
}

CSS = """
<style>
/* Packages page */
.pkg-hero{position:relative;min-height:60vh;display:flex;align-items:center;background:linear-gradient(135deg,#1a1510 0%,#2a2117 100%);color:#fff;overflow:hidden}
.pkg-hero::before{content:"";position:absolute;inset:0;background:radial-gradient(circle at 20% 50%,rgba(212,168,85,.15) 0%,transparent 50%)}
.pkg-hero .content{position:relative;z-index:1;max-width:1200px;margin:0 auto;padding:80px 24px;width:100%;text-align:center}
.pkg-hero .sub{display:inline-block;text-transform:uppercase;letter-spacing:4px;font-size:13px;color:#d4a855;font-weight:600;margin-bottom:20px}
.pkg-hero h1{font-size:clamp(36px,6vw,64px);line-height:1.1;margin:0 0 16px;font-weight:800;background:linear-gradient(135deg,#d4a855 0%,#f5d892 50%,#b8945a 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.pkg-hero .lead{font-size:clamp(16px,2vw,19px);line-height:1.6;max-width:720px;margin:0 auto 32px;color:#d8d0c0}
.pkg-hero .ctas{display:flex;gap:14px;flex-wrap:wrap;justify-content:center}
.pkg-hero .cta-primary{background:linear-gradient(135deg,#d4a855 0%,#b8945a 100%);color:#1a1510;padding:16px 36px;border-radius:999px;font-weight:700;font-size:15px;text-decoration:none;box-shadow:0 10px 30px rgba(212,168,85,.4)}
.pkg-hero .cta-secondary{background:rgba(255,255,255,.1);backdrop-filter:blur(10px);color:#fff;padding:16px 32px;border-radius:999px;font-weight:600;font-size:15px;text-decoration:none;border:1px solid rgba(255,255,255,.25)}

.pkg-why{padding:48px 24px;background:#faf7f0}
.pkg-why .grid{max-width:1100px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:24px}
.pkg-why h2{font-size:28px;margin:0 0 32px;text-align:center;color:#2a2117}
.pkg-why .cell{text-align:center;padding:20px}
.pkg-why .ic{width:60px;height:60px;border-radius:50%;background:linear-gradient(135deg,#d4a855,#b8945a);display:inline-flex;align-items:center;justify-content:center;font-size:28px;margin-bottom:14px;color:#fff}
.pkg-why .cell p{margin:0;color:#5a5346;font-size:15px;line-height:1.6}

.pkg-grid-wrap{padding:60px 24px;background:#fff}
.pkg-grid-wrap .inner{max-width:1200px;margin:0 auto}
.pkg-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:28px}
.pkg-card{position:relative;background:#fff;border:1px solid #efe9db;border-radius:18px;overflow:hidden;transition:all .3s;display:flex;flex-direction:column}
.pkg-card:hover{transform:translateY(-6px);box-shadow:0 20px 50px rgba(212,168,85,.2);border-color:#d4a855}
.pkg-card .pic{aspect-ratio:4/3;overflow:hidden;background:linear-gradient(135deg,#faf7f0,#f0e9d5);position:relative}
.pkg-card .pic img{width:100%;height:100%;object-fit:cover;transition:transform .5s}
.pkg-card:hover .pic img{transform:scale(1.08)}
.pkg-card .save-badge{position:absolute;top:16px;right:16px;background:#2a7a23;color:#fff;padding:6px 14px;border-radius:999px;font-size:13px;font-weight:700;box-shadow:0 4px 14px rgba(42,122,35,.4)}
html[dir="rtl"] .pkg-card .save-badge{right:auto;left:16px}
.pkg-card .info{padding:24px;flex:1;display:flex;flex-direction:column;gap:12px}
.pkg-card h3{margin:0;font-size:22px;font-weight:700;color:#2a2117;line-height:1.3}
.pkg-card .tag{color:#8a7b60;font-size:14px;margin:0;line-height:1.5}
.pkg-card .items{background:#faf7f0;border-radius:10px;padding:12px 14px;margin:4px 0}
.pkg-card .items .lbl{font-size:12px;color:#8a7b60;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;font-weight:600}
.pkg-card .items .list{font-size:13px;color:#4a4036;line-height:1.7}
.pkg-card .prices{margin-top:auto;padding-top:14px;border-top:1px solid #efe9db}
.pkg-card .prices .old{font-size:13px;color:#999;text-decoration:line-through}
.pkg-card .prices .new{font-size:28px;font-weight:800;color:#b8945a;letter-spacing:.5px;display:block}
.pkg-card .prices .label{font-size:12px;color:#8a7b60;text-transform:uppercase;letter-spacing:1px;margin-bottom:2px;font-weight:600}
.pkg-card .add-btn{margin-top:14px;background:linear-gradient(135deg,#d4a855,#b8945a);color:#fff;border:0;padding:14px;border-radius:12px;font-size:15px;font-weight:700;cursor:pointer;transition:all .2s;box-shadow:0 6px 20px rgba(212,168,85,.3)}
.pkg-card .add-btn:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(212,168,85,.45)}
.pkg-card.custom{background:linear-gradient(135deg,#faf7f0 0%,#f0e9d5 100%);border:2px dashed #d4a855}
.pkg-card.custom .pic{background:linear-gradient(135deg,#d4a855 0%,#b8945a 100%);display:flex;align-items:center;justify-content:center}
.pkg-card.custom .pic::before{content:"🧩";font-size:80px;filter:drop-shadow(0 4px 12px rgba(0,0,0,.15))}
.pkg-card.custom .pic img{display:none}
.pkg-card.custom .add-btn{background:#2a2117;color:#d4a855}

.pkg-foot-note{background:#2a2117;color:#d8d0c0;padding:40px 24px;text-align:center}
.pkg-foot-note p{margin:0 auto;max-width:720px;font-size:15px;line-height:1.7}
.pkg-foot-note strong{color:#d4a855}

@media (max-width:600px){
  .pkg-grid{grid-template-columns:1fr;gap:20px}
  .pkg-card .info{padding:20px}
}
</style>
"""

def card_html(pkg, lang, t):
    """Build one package card."""
    if pkg.get('custom'):
        return f"""
<article class="pkg-card custom">
  <div class="pic"></div>
  <div class="info">
    <h3>{pkg['name'][lang]}</h3>
    <p class="tag">{pkg['tagline'][lang]}</p>
    <div style="margin-top:auto">
      <a href="collections.html" class="add-btn" style="text-decoration:none;display:block;text-align:center">{t['cta_build']} →</a>
    </div>
  </div>
</article>"""
    # Normal package
    items_str = ' · '.join(pkg['items'])
    piece_count = len(pkg['items'])
    piece_word = t['pieces'] if piece_count > 1 else t['piece']
    img_path = f"img/p/{pkg['hero_image']}" if lang == 'ar' else f"../img/p/{pkg['hero_image']}"
    items_js = json.dumps(pkg['items'])
    return f"""
<article class="pkg-card">
  <div class="pic">
    <img src="{img_path}" alt="{pkg['name'][lang]}" loading="lazy">
    <span class="save-badge">{t['badge_save']} ${pkg['savings']}</span>
  </div>
  <div class="info">
    <h3>{pkg['name'][lang]}</h3>
    <p class="tag">{pkg['tagline'][lang]}</p>
    <div class="items">
      <div class="lbl">{t['items']} ({piece_count} {piece_word})</div>
      <div class="list" dir="ltr">{items_str}</div>
    </div>
    <div class="prices">
      <div class="label">{t['price_single']}: <span class="old" dir="ltr">${pkg['sale_unit_total']}</span></div>
      <div class="label" style="margin-top:6px">{t['price_pkg']}</div>
      <span class="new" dir="ltr">${pkg['sale_pkg_total']}</span>
    </div>
    <button type="button" class="add-btn" data-addpkg='{pkg["id"]}' data-items='{items_js}'>{t['add_pkg']} +</button>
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
    # Replace canonical
    html = re.sub(r'<link rel="canonical" href="[^"]+"', f'<link rel="canonical" href="https://watadlux.com/{folder}packages.html"', html)
    # Replace alternates
    html = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]+"', '<link rel="alternate" hreflang="ar" href="https://watadlux.com/packages.html"', html)
    html = re.sub(r'<link rel="alternate" hreflang="tr" href="[^"]+"', '<link rel="alternate" hreflang="tr" href="https://watadlux.com/tr/packages.html"', html)
    html = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]+"', '<link rel="alternate" hreflang="en" href="https://watadlux.com/en/packages.html"', html)
    html = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]+"', '<link rel="alternate" hreflang="x-default" href="https://watadlux.com/packages.html"', html)

    # Build cards
    cards = '\n'.join(card_html(pkg, lang, t) for pkg in PKGS)

    # Build main content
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

<section class="pkg-foot-note">
  <p>🚚 <strong>{t['ship_note']}</strong></p>
</section>
</main>"""

    # Replace <main>...</main>
    html = re.sub(r'<main>.*?</main>', main_content, html, count=1, flags=re.DOTALL)

    # Inject CSS before </head>
    html = html.replace('</head>', CSS + '</head>', 1)

    # Inject packages data + add-package JS before </body>
    pkg_data = json.dumps(PKGS, ensure_ascii=False)
    prices_data = json.dumps({k: {'name': PRICES[k].get('section', ''), 'img': f'wtb1-001-1.webp'} for k in PRICES}, ensure_ascii=False)
    inject = f"""
<script>
window.PKGS = {pkg_data};
(function(){{
  // Resolve product to name+img from window.P (loaded by collections data) OR fallback to code
  document.addEventListener('click', function(e){{
    var btn = e.target.closest('[data-addpkg]');
    if(!btn) return;
    e.preventDefault();
    var items = JSON.parse(btn.dataset.items || '[]');
    var cart = [];
    try{{ cart = JSON.parse(localStorage.getItem('watad-order') || '[]'); }} catch(_){{}}
    items.forEach(function(code){{
      var ex = cart.find(function(x){{ return x.code === code && x.photo === 0; }});
      if(ex){{ ex.qty++; }}
      else{{
        var P = window.P || [];
        var p = P.find(function(x){{ return x.code === code; }});
        cart.push({{
          code: code,
          name: p ? p.name : code,
          img: p && p.imgs ? p.imgs[0] : '',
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
    var orig = btn.textContent;
    btn.textContent = '✓';
    btn.style.background = '#2a7a23';
    setTimeout(function(){{ btn.textContent = orig; btn.style.background = ''; }}, 1500);
  }});
}})();
</script>
</body>"""
    html = html.replace('</body>', inject, 1)

    # Write file
    out_path = f'/home/claude/watadoff/{folder}packages.html'
    with open(out_path, 'w') as f:
        f.write(html)
    print(f"✅ {out_path}")

for lang in ['ar', 'en', 'tr']:
    build_for_lang(lang)
print("\n✅ All 3 packages pages built")
