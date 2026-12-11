# -*- coding: utf-8 -*-
"""Step 2: enhance homepage with:
- 4 large category tiles
- Wood "جديد" carousel
- Complete sets carousel
- Replace existing "ik" section
Applies to index.html (ar), tr/index.html, en/index.html
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent

# ============================================================
# CSS additions (goes at end of inline style block in <main>)
# ============================================================

CSS_ADDITIONS = '''
/* Step 2: Large category tiles */
.big-tiles{background:#faf6ee;padding:60px 0}
.big-tiles .head{text-align:center;margin-bottom:40px}
.big-tiles .head h2{font-size:clamp(26px,3.5vw,38px);margin:0 0 10px;color:#1a1510;font-weight:700}
.big-tiles .head p{color:#7a7268;font-size:15px;margin:0}
.big-tiles .tiles-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;max-width:1400px;margin:0 auto;padding:0 20px}
.big-tiles .tile{position:relative;aspect-ratio:3/4;border-radius:14px;overflow:hidden;display:block;text-decoration:none;box-shadow:0 4px 20px rgba(60,55,45,.08);transition:transform .3s,box-shadow .3s}
.big-tiles .tile:hover{transform:translateY(-4px);box-shadow:0 12px 32px rgba(60,55,45,.18)}
.big-tiles .tile img{width:100%;height:100%;object-fit:cover;transition:transform .5s}
.big-tiles .tile:hover img{transform:scale(1.05)}
.big-tiles .tile .overlay{position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,.85) 0%,rgba(0,0,0,.4) 40%,transparent 70%);display:flex;flex-direction:column;justify-content:flex-end;padding:24px;color:#fff}
.big-tiles .tile h3{font-size:clamp(18px,2vw,24px);margin:0 0 6px;font-weight:700;letter-spacing:-.3px}
.big-tiles .tile p{font-size:13px;margin:0 0 14px;color:rgba(255,255,255,.88);line-height:1.5}
.big-tiles .tile .browse{display:inline-flex;align-items:center;gap:6px;font-size:14px;font-weight:600;color:#d4a855;transition:gap .2s}
.big-tiles .tile:hover .browse{gap:10px}
.big-tiles .tile .badge-new{position:absolute;top:16px;inset-inline-start:16px;background:#b8945a;color:#fff;padding:5px 12px;border-radius:999px;font-size:12px;font-weight:700;letter-spacing:.5px;z-index:2;box-shadow:0 4px 12px rgba(184,148,90,.4)}
@media(max-width:900px){.big-tiles .tiles-grid{grid-template-columns:repeat(2,1fr);gap:14px}}
@media(max-width:560px){.big-tiles{padding:40px 0}.big-tiles .tile{aspect-ratio:4/5}.big-tiles .tile .overlay{padding:16px}}

/* Step 2: Carousel sections (new wood + sets) */
.cwrap{padding:70px 0;background:#fff}
.cwrap.alt{background:#faf6ee}
.cwrap .wrap-i{max-width:1400px;margin:0 auto;padding:0 20px}
.cwrap .chead{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:28px;gap:20px;flex-wrap:wrap}
.cwrap .chead-left{flex:1;min-width:250px}
.cwrap .chead h2{font-size:clamp(24px,3vw,34px);margin:0 0 8px;color:#1a1510;font-weight:700;letter-spacing:-.3px}
.cwrap .chead .chead-tag{display:inline-block;padding:4px 12px;background:#b8945a;color:#fff;font-size:12px;font-weight:700;letter-spacing:.5px;border-radius:999px;margin-bottom:10px}
.cwrap .chead .chead-tag.gold{background:linear-gradient(135deg,#d4a855,#b8945a);box-shadow:0 2px 8px rgba(212,168,85,.3)}
.cwrap .chead p{color:#7a7268;font-size:14px;margin:0}
.cwrap .chead .see-all{color:#b8945a;text-decoration:none;font-weight:600;font-size:14px;display:inline-flex;align-items:center;gap:6px;transition:gap .2s}
.cwrap .chead .see-all:hover{gap:10px}
.cwrap .carousel{position:relative}
.cwrap .carousel .track{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-behavior:smooth;padding:4px 0 20px;scrollbar-width:none;-ms-overflow-style:none}
.cwrap .carousel .track::-webkit-scrollbar{display:none}
.cwrap .carousel .item{flex:0 0 280px;scroll-snap-align:start;position:relative;border-radius:12px;overflow:hidden;background:#f5f1e8;box-shadow:0 2px 12px rgba(60,55,45,.06);transition:transform .3s,box-shadow .3s}
.cwrap .carousel .item:hover{transform:translateY(-3px);box-shadow:0 10px 24px rgba(60,55,45,.14)}
.cwrap .carousel .item a{display:block;color:inherit;text-decoration:none}
.cwrap .carousel .item .pic{aspect-ratio:4/3;background:#f0ebe1;overflow:hidden;position:relative}
.cwrap .carousel .item .pic img{width:100%;height:100%;object-fit:cover;transition:transform .5s}
.cwrap .carousel .item:hover .pic img{transform:scale(1.05)}
.cwrap .carousel .item .badge{position:absolute;top:12px;inset-inline-start:12px;padding:4px 10px;border-radius:999px;font-size:11px;font-weight:700;letter-spacing:.5px;z-index:2}
.cwrap .carousel .item .badge-new{background:#b8945a;color:#fff;box-shadow:0 2px 8px rgba(184,148,90,.3)}
.cwrap .carousel .item .badge-set{background:linear-gradient(135deg,#d4a855,#b8945a);color:#fff;box-shadow:0 2px 8px rgba(212,168,85,.35)}
.cwrap .carousel .item .meta{padding:14px 16px}
.cwrap .carousel .item .cat{display:block;font-size:12px;color:#7a7268;margin-bottom:5px;font-weight:500}
.cwrap .carousel .item h3{font-size:15px;margin:0;color:#1a1510;font-weight:600;line-height:1.3}
.cwrap .carousel .nav-arrows{position:absolute;top:50%;transform:translateY(-50%);width:100%;display:flex;justify-content:space-between;pointer-events:none;z-index:3;padding:0 -8px}
.cwrap .carousel .nav-arrows button{pointer-events:auto;width:44px;height:44px;border-radius:50%;background:#fff;border:1px solid rgba(60,55,45,.1);color:#1a1510;font-size:20px;cursor:pointer;box-shadow:0 4px 16px rgba(60,55,45,.15);display:flex;align-items:center;justify-content:center;transition:transform .2s,box-shadow .2s}
.cwrap .carousel .nav-arrows button:hover{transform:scale(1.08);box-shadow:0 6px 20px rgba(60,55,45,.22)}
.cwrap .carousel .nav-arrows button:disabled{opacity:.3;cursor:not-allowed}
@media(max-width:700px){.cwrap{padding:50px 0}.cwrap .carousel .item{flex-basis:220px}.cwrap .carousel .nav-arrows{display:none}}
'''

# ============================================================
# Big tiles section (4 large category cards)
# ============================================================

BIG_TILES_AR = '''<section class="big-tiles">
<div class="head">
<h2>تسوّق حسب القسم</h2>
<p>أربعة أقسام كبرى تجمع تشكيلة وتد الكاملة</p>
</div>
<div class="tiles-grid">
<a class="tile" href="c/dining-tables.html">
<img src="img/p/wdt-001-1.webp" alt="طاولات طعام — WATAD" loading="lazy">
<div class="overlay">
<h3>طاولات طعام</h3>
<p>أطقم فاخرة بهيكل معدني + كراسي مخمل</p>
<span class="browse">تصفح الآن <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
<a class="tile" href="c/consoles.html">
<img src="img/p/wcn-003-1.webp" alt="كونسول ومرايا — WATAD" loading="lazy">
<div class="overlay">
<h3>كونسول ومرايا</h3>
<p>كونسولات مداخل بإطار حديد وسطح زجاج</p>
<span class="browse">تصفح الآن <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
<a class="tile" href="c/seating-sets.html">
<img src="img/p/wst-002-1.webp" alt="أطقم جلوس — WATAD" loading="lazy">
<div class="overlay">
<h3>أطقم جلوس</h3>
<p>كنب وكراسي بإطارات معدنية وأقمشة مخملية</p>
<span class="browse">تصفح الآن <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
<a class="tile" href="wood.html">
<span class="badge-new">جديد</span>
<img src="img/wood/WLB-002_ICON/WLB-002_ICON_p56.jpg" alt="موبيليا الأخشاب — WATAD" loading="lazy">
<div class="overlay">
<h3>موبيليا الأخشاب</h3>
<p>غرف نوم وطعام تركية فاخرة من كتالوج 2026</p>
<span class="browse">تصفح الآن <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
</div>
</section>'''

BIG_TILES_TR = '''<section class="big-tiles">
<div class="head">
<h2>Kategoriye Göre Alışveriş</h2>
<p>Watad'ın tüm koleksiyonunu kapsayan dört ana kategori</p>
</div>
<div class="tiles-grid">
<a class="tile" href="c/dining-tables.html">
<img src="../img/p/wdt-001-1.webp" alt="Yemek Masaları — WATAD" loading="lazy">
<div class="overlay">
<h3>Yemek Masaları</h3>
<p>Metal gövdeli lüks takımlar + kadife sandalyeler</p>
<span class="browse">Şimdi İncele <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
<a class="tile" href="c/consoles.html">
<img src="../img/p/wcn-003-1.webp" alt="Konsol ve Aynalar — WATAD" loading="lazy">
<div class="overlay">
<h3>Konsol ve Aynalar</h3>
<p>Metal çerçeveli, cam tablalı giriş konsolları</p>
<span class="browse">Şimdi İncele <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
<a class="tile" href="c/seating-sets.html">
<img src="../img/p/wst-002-1.webp" alt="Oturma Grupları — WATAD" loading="lazy">
<div class="overlay">
<h3>Oturma Grupları</h3>
<p>Metal çerçeveli, kadife kaplamalı koltuk takımları</p>
<span class="browse">Şimdi İncele <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
<a class="tile" href="wood.html">
<span class="badge-new">Yeni</span>
<img src="../img/wood/WLB-002_ICON/WLB-002_ICON_p56.jpg" alt="Ahşap Mobilya — WATAD" loading="lazy">
<div class="overlay">
<h3>Ahşap Mobilya</h3>
<p>2026 kataloğundan lüks Türk yatak ve yemek odaları</p>
<span class="browse">Şimdi İncele <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
</div>
</section>'''

BIG_TILES_EN = '''<section class="big-tiles">
<div class="head">
<h2>Shop by Category</h2>
<p>Four major categories that cover the full Watad collection</p>
</div>
<div class="tiles-grid">
<a class="tile" href="c/dining-tables.html">
<img src="../img/p/wdt-001-1.webp" alt="Dining Tables — WATAD" loading="lazy">
<div class="overlay">
<h3>Dining Tables</h3>
<p>Luxury sets with metal frames + velvet chairs</p>
<span class="browse">Browse Now <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
<a class="tile" href="c/consoles.html">
<img src="../img/p/wcn-003-1.webp" alt="Consoles & Mirrors — WATAD" loading="lazy">
<div class="overlay">
<h3>Consoles & Mirrors</h3>
<p>Metal-framed entryway consoles with glass tops</p>
<span class="browse">Browse Now <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
<a class="tile" href="c/seating-sets.html">
<img src="../img/p/wst-002-1.webp" alt="Seating Sets — WATAD" loading="lazy">
<div class="overlay">
<h3>Seating Sets</h3>
<p>Metal-frame sofa and armchair sets with velvet upholstery</p>
<span class="browse">Browse Now <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
<a class="tile" href="wood.html">
<span class="badge-new">New</span>
<img src="../img/wood/WLB-002_ICON/WLB-002_ICON_p56.jpg" alt="Wood Furniture — WATAD" loading="lazy">
<div class="overlay">
<h3>Wood Furniture</h3>
<p>Luxury Turkish bedrooms and dining rooms from the 2026 catalog</p>
<span class="browse">Browse Now <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
</div>
</a>
</div>
</section>'''


# ============================================================
# Wood "جديد" carousel (new wood collection showcase)
# ============================================================

WOOD_SHOWCASE_PRODUCTS = [
    ("WB-001", "WB-001_ORKIDE", "p04"),
    ("WB-003", "WB-003_PAPATYA", "p12"),
    ("WLB-002", "WLB-002_ICON", "p56"),
    ("WLB-001", "WLB-001_HIRA", "p51"),
    ("WD-001", "WD-001_ORKIDE", "p06"),
    ("WD-003", "WD-003_PAPATYA", "p14"),
    ("WLD-001", "WLD-001_HIRA", "p54"),
    ("WLD-002", "WLD-002_ICON", "p59"),
]


def wood_carousel(lang):
    """Build the new wood products carousel."""
    labels = {
        "ar": {"tag": "جديد", "h": "موبيليا الأخشاب — كتالوج 2026",
               "sub": "32 منتج جديد بتصاميم تركية راقية من أعرق معامل إسطنبول",
               "see": "شوف كل التشكيلة",
               "names": {
                   "WB-001": ("غرفة نوم أوركيدا", "غرف نوم"),
                   "WB-003": ("غرفة نوم باباتيا", "غرف نوم"),
                   "WLB-002": ("غرفة نوم إيكون — فاخرة", "غرف نوم فاخرة"),
                   "WLB-001": ("غرفة نوم حراء — فاخرة", "غرف نوم فاخرة"),
                   "WD-001": ("غرفة طعام أوركيدا", "غرف طعام"),
                   "WD-003": ("غرفة طعام باباتيا", "غرف طعام"),
                   "WLD-001": ("غرفة طعام حراء — فاخرة", "غرف طعام فاخرة"),
                   "WLD-002": ("غرفة طعام إيكون — فاخرة", "غرف طعام فاخرة"),
               }},
        "tr": {"tag": "Yeni", "h": "Ahşap Mobilya — 2026 Kataloğu",
               "sub": "İstanbul'un seçkin atölyelerinden 32 yeni şık Türk tasarımı",
               "see": "Tüm koleksiyonu gör",
               "names": {
                   "WB-001": ("ORKİDE Yatak Odası", "Yatak Odaları"),
                   "WB-003": ("PAPATYA Yatak Odası", "Yatak Odaları"),
                   "WLB-002": ("İCON Lüks Yatak Odası", "Lüks Yatak Odaları"),
                   "WLB-001": ("HİRA Lüks Yatak Odası", "Lüks Yatak Odaları"),
                   "WD-001": ("ORKİDE Yemek Odası", "Yemek Odaları"),
                   "WD-003": ("PAPATYA Yemek Odası", "Yemek Odaları"),
                   "WLD-001": ("HİRA Lüks Yemek Odası", "Lüks Yemek Odaları"),
                   "WLD-002": ("İCON Lüks Yemek Odası", "Lüks Yemek Odaları"),
               }},
        "en": {"tag": "New", "h": "Wood Furniture — 2026 Collection",
               "sub": "32 new refined Turkish designs from Istanbul's finest workshops",
               "see": "See full collection",
               "names": {
                   "WB-001": ("ORKIDE Bedroom", "Bedrooms"),
                   "WB-003": ("PAPATYA Bedroom", "Bedrooms"),
                   "WLB-002": ("ICON Luxury Bedroom", "Luxury Bedrooms"),
                   "WLB-001": ("HIRA Luxury Bedroom", "Luxury Bedrooms"),
                   "WD-001": ("ORKIDE Dining Room", "Dining Rooms"),
                   "WD-003": ("PAPATYA Dining Room", "Dining Rooms"),
                   "WLD-001": ("HIRA Luxury Dining", "Luxury Dining Rooms"),
                   "WLD-002": ("ICON Luxury Dining", "Luxury Dining Rooms"),
               }},
    }[lang]

    # Image path prefix
    img_prefix = "img" if lang == "ar" else "../img"
    p_prefix = "p" if lang == "ar" else "p"
    wood_href = "wood.html"
    see_arrow = "←" if lang == "ar" else "→"

    items = []
    for code, folder, page in WOOD_SHOWCASE_PRODUCTS:
        name, cat = labels["names"][code]
        img_src = f"{img_prefix}/wood/{folder}/{folder}_{page}.jpg"
        p_href = f"{p_prefix}/{code.lower()}.html"
        items.append(f'''<article class="item" data-reveal>
<a href="{p_href}" aria-label="{name}">
<div class="pic"><span class="badge badge-new">{labels["tag"]}</span><img src="{img_src}" alt="{name} {code}" loading="lazy"></div>
<div class="meta"><span class="cat">{cat}</span><h3>{name}</h3></div>
</a>
</article>''')

    items_html = "\n".join(items)

    return f'''<section class="cwrap">
<div class="wrap-i">
<div class="chead">
<div class="chead-left">
<span class="chead-tag">{labels["tag"]}</span>
<h2>{labels["h"]}</h2>
<p>{labels["sub"]}</p>
</div>
<a class="see-all" href="{wood_href}">{labels["see"]} {see_arrow}</a>
</div>
<div class="carousel" data-carousel>
<div class="track">
{items_html}
</div>
<div class="nav-arrows">
<button type="button" class="prev" aria-label="prev">‹</button>
<button type="button" class="next" aria-label="next">›</button>
</div>
</div>
</div>
</section>'''


# ============================================================
# Complete sets carousel (luxury wood)
# ============================================================

SETS_PRODUCTS = [
    # Luxury sets - using WLB codes
    ("WLB-001", "WLB-001_HIRA", "p52"),
    ("WLB-002", "WLB-002_ICON", "p57"),
    ("WLB-003", "WLB-003_LINA", "p62"),
    ("WLB-004", "WLB-004_IRONY", "p67"),
    ("WLD-001", "WLD-001_HIRA", "p54"),
    ("WLD-002", "WLD-002_ICON", "p59"),
    ("WLD-003", "WLD-003_LINA", "p64"),
    ("WLD-004", "WLD-004_IRONY", "p70"),
]


def sets_carousel(lang):
    """Build the complete sets carousel."""
    labels = {
        "ar": {"tag": "طقم موفّر", "h": "أطقم فاخرة كاملة — حصري",
               "sub": "أطقم موبيليا فاخرة كاملة بتشطيبات لك بانيل ممتازة",
               "see": "شوف كل الأطقم",
               "names": {
                   "WLB-001": ("طقم غرفة نوم حراء — فاخر", "غرف نوم فاخرة"),
                   "WLB-002": ("طقم غرفة نوم إيكون — فاخر", "غرف نوم فاخرة"),
                   "WLB-003": ("طقم غرفة نوم لينا — فاخر", "غرف نوم فاخرة"),
                   "WLB-004": ("طقم غرفة نوم أيروني — فاخر", "غرف نوم فاخرة"),
                   "WLD-001": ("طقم غرفة طعام حراء — فاخر", "غرف طعام فاخرة"),
                   "WLD-002": ("طقم غرفة طعام إيكون — فاخر", "غرف طعام فاخرة"),
                   "WLD-003": ("طقم غرفة طعام لينا — فاخر", "غرف طعام فاخرة"),
                   "WLD-004": ("طقم غرفة طعام أيروني — فاخر", "غرف طعام فاخرة"),
               }},
        "tr": {"tag": "Komple Set", "h": "Komple Lüks Takımlar — Özel",
               "sub": "Üstün lak panel kaplamalı komple lüks mobilya takımları",
               "see": "Tüm takımları gör",
               "names": {
                   "WLB-001": ("HİRA Lüks Yatak Takımı", "Lüks Yatak Odaları"),
                   "WLB-002": ("İCON Lüks Yatak Takımı", "Lüks Yatak Odaları"),
                   "WLB-003": ("LİNA Lüks Yatak Takımı", "Lüks Yatak Odaları"),
                   "WLB-004": ("İRONY Lüks Yatak Takımı", "Lüks Yatak Odaları"),
                   "WLD-001": ("HİRA Lüks Yemek Takımı", "Lüks Yemek Odaları"),
                   "WLD-002": ("İCON Lüks Yemek Takımı", "Lüks Yemek Odaları"),
                   "WLD-003": ("LİNA Lüks Yemek Takımı", "Lüks Yemek Odaları"),
                   "WLD-004": ("İRONY Lüks Yemek Takımı", "Lüks Yemek Odaları"),
               }},
        "en": {"tag": "Complete Set", "h": "Complete Luxury Sets — Exclusive",
               "sub": "Complete luxury furniture sets with premium lacquer panel finishes",
               "see": "See all sets",
               "names": {
                   "WLB-001": ("HIRA Luxury Bedroom Set", "Luxury Bedrooms"),
                   "WLB-002": ("ICON Luxury Bedroom Set", "Luxury Bedrooms"),
                   "WLB-003": ("LINA Luxury Bedroom Set", "Luxury Bedrooms"),
                   "WLB-004": ("IRONY Luxury Bedroom Set", "Luxury Bedrooms"),
                   "WLD-001": ("HIRA Luxury Dining Set", "Luxury Dining Rooms"),
                   "WLD-002": ("ICON Luxury Dining Set", "Luxury Dining Rooms"),
                   "WLD-003": ("LINA Luxury Dining Set", "Luxury Dining Rooms"),
                   "WLD-004": ("IRONY Luxury Dining Set", "Luxury Dining Rooms"),
               }},
    }[lang]

    img_prefix = "img" if lang == "ar" else "../img"
    p_prefix = "p"
    wood_href = "wood.html#WLB"
    see_arrow = "←" if lang == "ar" else "→"

    items = []
    for code, folder, page in SETS_PRODUCTS:
        name, cat = labels["names"][code]
        img_src = f"{img_prefix}/wood/{folder}/{folder}_{page}.jpg"
        p_href = f"{p_prefix}/{code.lower()}.html"
        items.append(f'''<article class="item" data-reveal>
<a href="{p_href}" aria-label="{name}">
<div class="pic"><span class="badge badge-set">{labels["tag"]}</span><img src="{img_src}" alt="{name} {code}" loading="lazy"></div>
<div class="meta"><span class="cat">{cat}</span><h3>{name}</h3></div>
</a>
</article>''')

    items_html = "\n".join(items)

    return f'''<section class="cwrap alt">
<div class="wrap-i">
<div class="chead">
<div class="chead-left">
<span class="chead-tag gold">{labels["tag"]}</span>
<h2>{labels["h"]}</h2>
<p>{labels["sub"]}</p>
</div>
<a class="see-all" href="{wood_href}">{labels["see"]} {see_arrow}</a>
</div>
<div class="carousel" data-carousel>
<div class="track">
{items_html}
</div>
<div class="nav-arrows">
<button type="button" class="prev" aria-label="prev">‹</button>
<button type="button" class="next" aria-label="next">›</button>
</div>
</div>
</div>
</section>'''


# Carousel JS - simple scroll-based arrows
CAROUSEL_JS = '''<script>
(function(){
  document.querySelectorAll('[data-carousel]').forEach(function(car){
    var track=car.querySelector('.track');
    var prev=car.querySelector('.prev');
    var next=car.querySelector('.next');
    if(!track||!prev||!next) return;
    function scrollBy(dir){
      var item=track.querySelector('.item');
      var w=item?item.offsetWidth+16:320;
      track.scrollBy({left:dir*w*2,behavior:'smooth'});
    }
    prev.addEventListener('click',function(){
      var rtl=document.documentElement.dir==='rtl';
      scrollBy(rtl?1:-1);
    });
    next.addEventListener('click',function(){
      var rtl=document.documentElement.dir==='rtl';
      scrollBy(rtl?-1:1);
    });
  });
})();
</script>'''


# ============================================================
# Patcher
# ============================================================

def patch_index(filepath: Path, lang: str):
    """Patch index.html in place."""
    content = filepath.read_text(encoding='utf-8')

    # 1. Add CSS before closing of inline <style>
    # Find a marker to insert CSS: </style> that follows the main's inline styles
    # The hero CSS is in an inline <style> block in main. Append our CSS before its </style>.
    # Use the last </style> before <section class="hero-new"> or directly after hero CSS
    if 'step2-css-added' not in content:
        # Find the </style> that closes the big inline style block
        style_marker = content.find('</style>')
        if style_marker > 0:
            # We insert our CSS before </style>, adding a marker comment
            addition = '/* step2-css-added */' + CSS_ADDITIONS
            content = content[:style_marker] + addition + content[style_marker:]

    # 2. Replace <section class="ik"> ... </section> with the new 4 big tiles
    # Look for the section with class "ik"
    ik_pattern = re.compile(r'<section class="ik">.*?</section>', re.DOTALL)
    big_tiles = {"ar": BIG_TILES_AR, "tr": BIG_TILES_TR, "en": BIG_TILES_EN}[lang]
    content = ik_pattern.sub(big_tiles, content, count=1)

    # 3. Add wood carousel AFTER the big tiles
    wood_car = wood_carousel(lang)
    sets_car = sets_carousel(lang)

    # Insert after big-tiles section
    big_tiles_end = content.find('</section>', content.find('<section class="big-tiles">'))
    if big_tiles_end > 0:
        insert_pos = big_tiles_end + len('</section>')
        content = content[:insert_pos] + '\n' + wood_car + '\n' + sets_car + content[insert_pos:]

    # 4. Add carousel JS before </body>
    if 'data-carousel' in content and 'carousel-js-added' not in content:
        body_close = content.rfind('</body>')
        if body_close > 0:
            marker = '<!-- carousel-js-added -->'
            content = content[:body_close] + marker + CAROUSEL_JS + content[body_close:]

    filepath.write_text(content, encoding='utf-8')
    return True


def main():
    for lang, path in [("ar", "index.html"), ("tr", "tr/index.html"), ("en", "en/index.html")]:
        fp = ROOT / path
        if fp.exists():
            patch_index(fp, lang)
            print(f"✓ {path}")
        else:
            print(f"✗ {path} not found")

    print("\n✅ Step 2 homepage enhancement complete")


if __name__ == "__main__":
    main()
