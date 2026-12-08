#!/usr/bin/env python3
"""
Redesign the home page body (between <main> and </main>) with a clean, luxury-focused layout:
- Hero: single striking image + tagline + 2 CTAs
- Trust bar: 4 brand promises
- Featured categories (6)
- Bestsellers (8 curated picks)
- Latest blog articles (3)
- Info card (keep original: why/how/FAQ)
- WhatsApp CTA

Preserves head, header, footer, and all scripts.
"""
import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WA_PHONE = "905314532317"

# Hero slideshow — 5 wide landscape furniture scenes
HERO_SLIDES = [
    "img/hero/hero-1.webp",
    "img/hero/hero-2.webp",
    "img/hero/hero-3.webp",
    "img/hero/hero-4.webp",
    "img/hero/hero-5.webp",
]

# Bestsellers: 8 curated products
BESTSELLERS = ["WDT-003", "WDT-001", "WCN-001", "WCN-003", "WST-002", "WTV-001", "WTB1-017", "WCH-001"]

# Latest blog articles
BLOG_ARTICLES = [
    ("how-to-choose-dining-table", "img/p/wdt-003-1.webp"),
    ("metal-coffee-tables-guide", "img/p/wtb1-017-1.webp"),
    ("console-entrance-guide", "img/p/wcn-001-1.webp"),
]

# Translations
L10N = {
    "ar": {
        "dir": "rtl",
        "hero_sub": "أثاث معدني فاخر من إسطنبول",
        "hero_h1": "لمسة ذهبية تحوّل بيتك لتحفة",
        "hero_desc": "تصاميم حصرية بإطار حديد مطلي، تُصنع يدوياً في إسطنبول وتُشحن لكل أوروبا.",
        "cta_shop": "تصفّح الكتالوج",
        "cta_wa": "استفسر على واتساب",
        "wa_prefill": "مرحباً وتد، بدي استفسر عن القطعة",
        "trust_1_t": "تصنيع إسطنبول",
        "trust_1_s": "من المعمل مباشرة",
        "trust_2_t": "شحن لكل أوروبا",
        "trust_2_s": "تغليف احترافي + تأمين",
        "trust_3_t": "جملة ومفرق",
        "trust_3_s": "أسعار خاصة للتجار",
        "trust_4_t": "رد سريع",
        "trust_4_s": "واتساب على مدار الساعة",
        "cat_h": "تسوّق حسب القسم",
        "cat_see": "شوف الكل ←",
        "best_h": "الأكثر طلباً",
        "best_sub": "قطع مختارة تخطف الأنظار",
        "best_see": "شوف كل التشكيلة ←",
        "blog_h": "آخر مقالات المدونة",
        "blog_see": "كل المقالات ←",
        "read": "اقرأ ←",
        "view_product": "شوف التفاصيل",
    },
    "en": {
        "dir": "ltr",
        "hero_sub": "Luxury metal furniture from Istanbul",
        "hero_h1": "A golden touch that turns your home into a masterpiece",
        "hero_desc": "Exclusive designs with coated steel frames, handcrafted in Istanbul and shipped across Europe.",
        "cta_shop": "Browse the catalog",
        "cta_wa": "Ask on WhatsApp",
        "wa_prefill": "Hi WATAD, I'd like to ask about",
        "trust_1_t": "Istanbul manufacturing",
        "trust_1_s": "Direct from the factory",
        "trust_2_t": "Europe-wide shipping",
        "trust_2_s": "Professional packaging + insurance",
        "trust_3_t": "Wholesale & retail",
        "trust_3_s": "Special pricing for traders",
        "trust_4_t": "Fast response",
        "trust_4_s": "WhatsApp around the clock",
        "cat_h": "Shop by category",
        "cat_see": "See all →",
        "best_h": "Bestsellers",
        "best_sub": "Hand-picked pieces that steal the show",
        "best_see": "Browse the full collection →",
        "blog_h": "Latest from the blog",
        "blog_see": "All articles →",
        "read": "Read →",
        "view_product": "View details",
    },
    "tr": {
        "dir": "ltr",
        "hero_sub": "İstanbul'dan lüks metal mobilya",
        "hero_h1": "Evinizi bir başyapıta dönüştüren altın dokunuş",
        "hero_desc": "Kaplanmış çelik çerçeveli özel tasarımlar, İstanbul'da el yapımı ve Avrupa'ya kargo.",
        "cta_shop": "Kataloğu incele",
        "cta_wa": "WhatsApp'tan sor",
        "wa_prefill": "Merhaba WATAD, şu ürün hakkında bilgi almak istiyorum",
        "trust_1_t": "İstanbul üretimi",
        "trust_1_s": "Doğrudan fabrikadan",
        "trust_2_t": "Avrupa'ya kargo",
        "trust_2_s": "Profesyonel paketleme + sigorta",
        "trust_3_t": "Toptan ve perakende",
        "trust_3_s": "Tüccarlar için özel fiyat",
        "trust_4_t": "Hızlı yanıt",
        "trust_4_s": "WhatsApp 7/24",
        "cat_h": "Kategoriye göre alışveriş",
        "cat_see": "Tümünü gör →",
        "best_h": "En Çok Satanlar",
        "best_sub": "Sahneyi çalan özenle seçilmiş parçalar",
        "best_see": "Tüm koleksiyonu gör →",
        "blog_h": "Blogdan son yazılar",
        "blog_see": "Tüm yazılar →",
        "read": "Oku →",
        "view_product": "Detayları gör",
    },
}

BLOG_TITLES = {
    "how-to-choose-dining-table": {
        "ar": "كيف تختار طاولة الطعام المناسبة",
        "en": "How to Choose the Right Dining Table",
        "tr": "Doğru Yemek Masası Nasıl Seçilir",
    },
    "metal-coffee-tables-guide": {
        "ar": "طاولات الوسط المعدنية: دليل كامل",
        "en": "Metal Coffee Tables: A Complete Guide",
        "tr": "Metal Orta Sehpalar: Tam Rehber",
    },
    "console-entrance-guide": {
        "ar": "الكونسول: القطعة الذهبية للمدخل",
        "en": "The Console: The Golden Entrance Piece",
        "tr": "Dresuar: Giriş İçin Altın Parça",
    },
}

PRODUCT_LABELS_BY_LANG = {
    "ar": {
        "WDT-003": ("طقم طاولة طعام مستطيلة HKC أبيض + 8 كراسي", "طاولات طعام"),
        "WDT-001": ("طقم طاولة طعام بيضاوية HKC + 6 كراسي", "طاولات طعام"),
        "WCN-001": ("كونسول فازة", "كونسول ومرايا"),
        "WCN-003": ("كونسول شلال + مرآة", "كونسول ومرايا"),
        "WST-002": ("طقم جلوس صدفي مخمل + طاولة قهوة", "أطقم جلوس"),
        "WTV-001": ("طاولة شاشة فاخرة بشاشة LED ديكورية*", "طاولات شاشة"),
        "WTB1-017": ("طاولة وسط بأعمدة أورغان فنية", "طاولات وسط"),
        "WCH-001": ("كرسي بلاتنر فاخر (زوج)", "كراسي"),
    },
    "en": {
        "WDT-003": ("White HKC Rectangular Dining Set + 8 Velvet Chairs", "Dining Tables"),
        "WDT-001": ("Oval HKC Dining Set + 6 Chairs", "Dining Tables"),
        "WCN-001": ("Vase Console", "Consoles & Mirrors"),
        "WCN-003": ("Waterfall Console + Mirror", "Consoles & Mirrors"),
        "WST-002": ("Scallop Velvet Seating Set + Coffee Table", "Seating Sets"),
        "WTV-001": ("Luxury TV Unit with Decorative LED*", "TV Units"),
        "WTB1-017": ("Center Table with Orgue Columns", "Coffee Tables"),
        "WCH-001": ("Luxury Platner Armchair (pair)", "Chairs"),
    },
    "tr": {
        "WDT-003": ("Beyaz HKC Dikdörtgen Yemek Takımı + 8 Kadife Sandalye", "Yemek Masaları"),
        "WDT-001": ("Oval HKC Yemek Takımı + 6 Sandalye", "Yemek Masaları"),
        "WCN-001": ("Vazo Dresuar", "Dresuar ve Aynalar"),
        "WCN-003": ("Şelale Dresuar + Ayna", "Dresuar ve Aynalar"),
        "WST-002": ("Kadife Scallop Oturma Takımı + Orta Sehpa", "Oturma Grupları"),
        "WTV-001": ("Dekoratif LED'li Lüks TV Ünitesi*", "TV Üniteleri"),
        "WTB1-017": ("Orgue Sütunlu Orta Sehpa", "Orta Sehpalar"),
        "WCH-001": ("Lüks Platner Berjer (çift)", "Sandalyeler"),
    },
}

NEW_STYLES = '''<style>
/* ---------- Home page redesign ---------- */
.hero-new{position:relative;min-height:90vh;display:flex;align-items:center;overflow:hidden}
.hero-new .slides{position:absolute;inset:0;z-index:0}
.hero-new .slide{position:absolute;inset:0;opacity:0;transition:opacity 1.2s ease-in-out}
.hero-new .slide.active{opacity:1}
.hero-new .slide img{width:100%;height:100%;object-fit:cover;display:block}
.hero-new .slides::after{content:"";position:absolute;inset:0;z-index:2;pointer-events:none;background:linear-gradient(to right,rgba(10,8,5,.78) 0%,rgba(10,8,5,.45) 60%,rgba(10,8,5,.15) 100%)}
html[dir="rtl"] .hero-new .slides::after{background:linear-gradient(to left,rgba(10,8,5,.78) 0%,rgba(10,8,5,.45) 60%,rgba(10,8,5,.15) 100%)}
.hero-new .dots{position:absolute;bottom:20px;left:50%;transform:translateX(-50%);z-index:3;display:flex;gap:8px}
.hero-new .dot{width:28px;height:3px;background:rgba(255,255,255,.4);border:0;border-radius:2px;cursor:pointer;padding:0;transition:background .3s}
.hero-new .dot.on{background:#d4a855}
.hero-new .text{position:relative;z-index:1;max-width:1200px;margin:0 auto;padding:80px 24px 20px;width:100%;color:#fff}
.hero-new .sub{display:inline-block;text-transform:uppercase;letter-spacing:3px;font-size:13px;color:#d4a855;font-weight:600;margin-bottom:16px}
.hero-new h1{font-size:clamp(32px,5vw,56px);line-height:1.15;margin:0 0 20px;font-weight:700;max-width:720px;color:#fff}
.hero-new .desc{font-size:clamp(15px,1.8vw,18px);line-height:1.6;max-width:580px;margin:0 0 0;color:#e8e2d5;opacity:.95}
.hero-new .ctas{position:relative;z-index:1;max-width:1200px;margin:0 auto;padding:0 24px 80px;display:flex;gap:12px;flex-wrap:wrap}
.hero-new .btn-primary{background:linear-gradient(135deg,#d4a855 0%,#b8945a 100%);color:#1a1510;padding:16px 32px;border-radius:999px;font-weight:700;font-size:15px;text-decoration:none;display:inline-flex;align-items:center;gap:8px;box-shadow:0 8px 24px rgba(212,168,85,.35);transition:transform .2s,box-shadow .2s}
.hero-new .btn-primary:hover{transform:translateY(-2px);box-shadow:0 12px 28px rgba(212,168,85,.45)}
.hero-new .btn-secondary{background:rgba(255,255,255,.12);backdrop-filter:blur(10px);color:#fff;padding:16px 28px;border-radius:999px;font-weight:600;font-size:15px;text-decoration:none;border:1px solid rgba(255,255,255,.25);display:inline-flex;align-items:center;gap:8px}
.hero-new .btn-secondary:hover{background:rgba(255,255,255,.22)}

.trust-bar{background:#faf7f0;padding:40px 24px;border-bottom:1px solid #e9e2d1}
.trust-bar .grid{max-width:1200px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:24px}
.trust-bar .item{display:flex;align-items:center;gap:14px}
.trust-bar .ic{width:44px;height:44px;border-radius:50%;background:linear-gradient(135deg,#d4a855 0%,#b8945a 100%);display:flex;align-items:center;justify-content:center;color:#1a1510;font-size:22px;flex-shrink:0}
.trust-bar .t{font-weight:700;font-size:15px;color:#2a2a2a;margin:0}
.trust-bar .s{font-size:13px;color:#777;margin:2px 0 0}

.best-section{padding:60px 24px;background:#fff}
.best-section .wrap-i{max-width:1200px;margin:0 auto}
.best-section .head{display:flex;align-items:end;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:32px;border-bottom:1px solid #eee;padding-bottom:16px}
.best-section .head h2{font-size:28px;margin:0 0 6px}
.best-section .head .sub{color:#888;font-size:14px;margin:0}
.best-section .head .see{color:#b8945a;text-decoration:none;font-weight:600;font-size:14px}
.best-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px}
.best-card{background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.06);transition:transform .25s,box-shadow .25s;display:flex;flex-direction:column}
.best-card:hover{transform:translateY(-6px);box-shadow:0 12px 32px rgba(0,0,0,.12)}
.best-card .pic{position:relative;aspect-ratio:1/1;overflow:hidden;background:#faf7f0}
.best-card .pic img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s}
.best-card:hover .pic img{transform:scale(1.05)}
.best-card .code-badge{position:absolute;top:10px;inset-inline-start:10px;background:#fff;color:#1a1510;padding:4px 10px;border-radius:6px;font-family:monospace;font-size:11px;font-weight:700;letter-spacing:.5px}
.best-card .info{padding:16px;flex:1;display:flex;flex-direction:column;gap:6px}
.best-card .cat{font-size:11px;color:#b8945a;text-transform:uppercase;letter-spacing:1px;font-weight:600}
.best-card .name{font-size:14px;line-height:1.5;color:#2a2a2a;font-weight:500;margin:0;flex:1}
.best-card .view{margin-top:10px;color:#b8945a;text-decoration:none;font-size:13px;font-weight:600}

.blog-section{padding:60px 24px;background:#faf7f0}
.blog-section .wrap-i{max-width:1200px;margin:0 auto}
.blog-section .head{display:flex;align-items:end;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:32px}
.blog-section .head h2{font-size:28px;margin:0}
.blog-section .head .see{color:#b8945a;text-decoration:none;font-weight:600;font-size:14px}
.blog-section .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px}
.blog-section .card{background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.05);transition:transform .25s}
.blog-section .card:hover{transform:translateY(-4px)}
.blog-section .card img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block}
.blog-section .card .body{padding:18px}
.blog-section .card h3{font-size:17px;margin:0 0 12px;line-height:1.4}
.blog-section .card h3 a{color:#2a2a2a;text-decoration:none}
.blog-section .card .read{color:#b8945a;text-decoration:none;font-weight:600;font-size:14px}

@media (max-width:720px){
  /* Hero: slider + overlaid text at top → buttons below (no dark bar) */
  .hero-new{display:flex;flex-direction:column;min-height:auto;align-items:stretch;position:relative}
  /* slider: a defined block (not absolute fill) */
  .hero-new .slides{order:1;position:relative;inset:auto;height:62vh;min-height:420px}
  /* keep a soft top gradient behind the overlaid text for readability */
  .hero-new .slides::after,html[dir="rtl"] .hero-new .slides::after{background:linear-gradient(to bottom,rgba(10,8,5,.72) 0%,rgba(10,8,5,.35) 30%,rgba(10,8,5,0) 55%)}
  /* text: overlay inside the slider area, pinned to top */
  .hero-new .text{order:0;position:absolute;top:0;inset-inline-start:0;inset-inline-end:0;z-index:2;padding:18px 18px 10px;max-width:100%;background:transparent;text-align:start;pointer-events:none}
  .hero-new .text .sub{font-size:10px;letter-spacing:1.5px;margin-bottom:6px}
  .hero-new h1{font-size:22px;line-height:1.3;margin:0 0 6px;max-width:100%;text-align:start}
  .hero-new .desc{font-size:12.5px;line-height:1.5;margin:0;max-width:100%;text-align:start;opacity:.95}
  .hero-new .dots{bottom:10px}
  .hero-new .dot{width:18px;height:2px}
  /* buttons: clean row under the slider, transparent on page background */
  .hero-new .ctas{order:2;padding:14px 18px 6px;background:transparent;justify-content:stretch;gap:10px;max-width:100%}
  .hero-new .btn-primary,.hero-new .btn-secondary{padding:12px 14px;font-size:13px;flex:1;justify-content:center;max-width:none;white-space:nowrap;box-shadow:0 3px 10px rgba(212,168,85,.25)}
  .hero-new .btn-secondary{background:#1a1510;color:#fff;border-color:#1a1510;box-shadow:none}
  /* Trust bar: 2-col grid, centered items */
  .trust-bar{padding:24px 16px}
  .trust-bar .grid{grid-template-columns:repeat(2,1fr);gap:16px}
  .trust-bar .item{flex-direction:column;align-items:center;text-align:center;gap:8px}
  .trust-bar .ic{width:38px;height:38px;font-size:18px}
  .trust-bar .t{font-size:13px}
  .trust-bar .s{font-size:11px;line-height:1.4}
  /* Sections: tighter */
  .best-section,.blog-section{padding:40px 16px}
  .best-section .head,.blog-section .head{margin-bottom:20px;padding-bottom:12px}
  .best-section .head h2,.blog-section .head h2{font-size:22px}
  .best-section .head .sub{font-size:13px}
  .best-grid{grid-template-columns:repeat(2,1fr);gap:10px}
  .best-card{border-radius:10px}
  .best-card .info{padding:10px}
  .best-card .code-badge{padding:3px 7px;font-size:10px}
  .best-card .cat{font-size:10px;letter-spacing:.5px}
  .best-card .name{font-size:12px;line-height:1.4}
  .best-card .view{font-size:12px;margin-top:6px}
  .blog-section .grid{grid-template-columns:1fr;gap:14px}
  .blog-section .card h3{font-size:16px}
}
</style>'''


def build_hero(lang, L):
    url_prefix = "../" if lang != "ar" else ""
    collections_href = f"collections.html"
    wa_url = f"https://wa.me/{WA_PHONE}?text={urllib.parse.quote(L['wa_prefill'])}"

    slides_html = ""
    dots_html = ""
    for i, src in enumerate(HERO_SLIDES):
        active = " active" if i == 0 else ""
        on = " on" if i == 0 else ""
        loading = "eager" if i == 0 else "lazy"
        slides_html += f'<div class="slide{active}"><img src="{url_prefix}{src}" alt="WATAD luxury scene {i+1}" loading="{loading}"></div>'
        dots_html += f'<button class="dot{on}" data-i="{i}" aria-label="slide {i+1}"></button>'

    return f'''<section class="hero-new">
<div class="slides" id="heroSlides">{slides_html}</div>
<div class="dots" id="heroDots">{dots_html}</div>
<div class="text">
<span class="sub">{L['hero_sub']}</span>
<h1>{L['hero_h1']}</h1>
<p class="desc">{L['hero_desc']}</p>
</div>
<div class="ctas">
<a class="btn-primary" href="{collections_href}">{L['cta_shop']} →</a>
<a class="btn-secondary" href="{wa_url}">💬 {L['cta_wa']}</a>
</div>
<script>(function(){{var s=document.querySelectorAll('#heroSlides .slide'),d=document.querySelectorAll('#heroDots .dot'),i=0,t;function go(n){{s[i].classList.remove('active');d[i].classList.remove('on');i=(n+s.length)%s.length;s[i].classList.add('active');d[i].classList.add('on');}}function next(){{go(i+1);}}function reset(){{clearInterval(t);t=setInterval(next,5500);}}d.forEach(function(b){{b.addEventListener('click',function(){{go(+b.dataset.i);reset();}});}});reset();}})();</script>
</section>'''


def build_trust(L):
    return f'''<section class="trust-bar">
<div class="grid">
<div class="item"><div class="ic">🏭</div><div><p class="t">{L['trust_1_t']}</p><p class="s">{L['trust_1_s']}</p></div></div>
<div class="item"><div class="ic">🚚</div><div><p class="t">{L['trust_2_t']}</p><p class="s">{L['trust_2_s']}</p></div></div>
<div class="item"><div class="ic">🏷️</div><div><p class="t">{L['trust_3_t']}</p><p class="s">{L['trust_3_s']}</p></div></div>
<div class="item"><div class="ic">💬</div><div><p class="t">{L['trust_4_t']}</p><p class="s">{L['trust_4_s']}</p></div></div>
</div>
</section>'''


def build_bestsellers(lang, L):
    url_prefix = "../" if lang != "ar" else ""
    labels = PRODUCT_LABELS_BY_LANG[lang]

    cards = ""
    for code in BESTSELLERS:
        name, cat = labels.get(code, (code, ""))
        img = f"img/p/{code.lower()}-1.webp"
        p_href = f"p/{code.lower()}.html"
        cards += f'''<a class="best-card" href="{p_href}">
<div class="pic"><span class="code-badge">{code}</span><img src="{url_prefix}{img}" alt="{name}" loading="lazy"></div>
<div class="info"><span class="cat">{cat}</span><p class="name">{name}</p><span class="view">{L['view_product']} →</span></div>
</a>'''

    return f'''<section class="best-section">
<div class="wrap-i">
<div class="head">
<div><h2>{L['best_h']}</h2><p class="sub">{L['best_sub']}</p></div>
<a class="see" href="collections.html">{L['best_see']}</a>
</div>
<div class="best-grid">{cards}</div>
</div>
</section>'''


def build_blog_section(lang, L):
    url_prefix = "../" if lang != "ar" else ""
    cards = ""
    for slug, cover in BLOG_ARTICLES:
        title = BLOG_TITLES[slug][lang]
        cards += f'''<article class="card">
<a href="blog/{slug}.html"><img src="{url_prefix}{cover}" alt="{title}" loading="lazy"></a>
<div class="body"><h3><a href="blog/{slug}.html">{title}</a></h3><a class="read" href="blog/{slug}.html">{L['read']}</a></div>
</article>'''

    return f'''<section class="blog-section">
<div class="wrap-i">
<div class="head"><h2>{L['blog_h']}</h2><a class="see" href="blog/index.html">{L['blog_see']}</a></div>
<div class="grid">{cards}</div>
</div>
</section>'''


def extract_existing_sections(text, keep_section_names):
    """Pull out specific existing <section class="..."> blocks from the text."""
    kept = []
    for cls in keep_section_names:
        pattern = re.compile(
            r'<section class="' + re.escape(cls) + r'"[^>]*>.*?</section>',
            re.DOTALL
        )
        m = pattern.search(text)
        if m:
            kept.append(m.group(0))
    return kept


def process(path, lang):
    text = path.read_text(encoding="utf-8")
    L = L10N[lang]

    # Find main content boundaries
    main_m = re.search(r'(<main>)(.*?)(</main>)', text, re.DOTALL)
    if not main_m:
        print(f"  ! {path.name}: no <main> found, skipping")
        return False
    main_open, main_inner, main_close = main_m.group(1), main_m.group(2), main_m.group(3)

    # Keep the existing "band light" (info card) and "cta" sections
    kept_bands = extract_existing_sections(main_inner, ["band light", "cta"])

    # Build the new sections
    new_main_inner = (
        NEW_STYLES
        + "\n" + build_hero(lang, L)
        + "\n" + build_trust(L)
        # Keep the existing ik category section (6 category cards) by extracting it from original
        + "\n" + (extract_existing_sections(main_inner, ["ik"])[0] if "ik" in main_inner else "")
        + "\n" + build_bestsellers(lang, L)
        + "\n" + build_blog_section(lang, L)
        + "\n" + "\n".join(kept_bands)
    )

    new_text = text.replace(main_m.group(0), main_open + new_main_inner + main_close)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
        return True
    return False


def main():
    paths = [
        (ROOT / "index.html", "ar"),
        (ROOT / "en" / "index.html", "en"),
        (ROOT / "tr" / "index.html", "tr"),
    ]
    for p, lang in paths:
        if process(p, lang):
            print(f"  ✓ {p.name} ({lang}) redesigned")
        else:
            print(f"  - {p.name} ({lang}) no change")


if __name__ == "__main__":
    main()
