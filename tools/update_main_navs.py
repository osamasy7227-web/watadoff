#!/usr/bin/env python3
"""Update the mobile nav in every root HTML (index/collections/about/contact/packages/policy/cart) + TR/EN clones.

Adds SVG icons on every nav item, converts wood dropdown to the 7-series layout,
and inserts a mobile-only back button + title inside each submenu panel.
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent

# SVG icons (keep in sync with gen_wood.py)
ICO_HOME = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-8 9 8M5 10v10h4v-6h6v6h4V10"/></svg>'
ICO_METAL = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12v5h18v-5M5 12V8a2 2 0 012-2h10a2 2 0 012 2v4M5 17v2M19 17v2"/></svg>'
ICO_WOOD = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 20v-8h18v8M3 15h18M7 12V8h5v4M3 12V5M21 12V5"/></svg>'
ICO_PKG = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h18v12H3zM3 8l2-4h14l2 4M12 8v12M8 4l4 4 4-4"/></svg>'
ICO_BLOG = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16v16H4zM8 9h8M8 13h8M8 17h5"/></svg>'
ICO_ABOUT = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8h.01M11 12h1v5h1"/></svg>'
ICO_CONTACT = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3.1a2 2 0 01-2.2 2 19.8 19.8 0 01-8.7-3.1 19.5 19.5 0 01-6-6A20 20 0 012 4.2 2 2 0 014 2h3a2 2 0 012 1.7c.1 1 .4 2 .8 3a2 2 0 01-.5 2L8 10.1a16 16 0 006 6l1.4-1.4a2 2 0 012-.5c1 .4 2 .7 3 .8A2 2 0 0122 17z"/></svg>'
ICO_DOT = '<svg class="dcat-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/></svg>'

# Labels per lang
LABELS = {
    "ar": {
        "home": "الرئيسية", "metal": "موبيليا ميتال", "wood": "موبيليا أخشاب",
        "packages": "الباكيجات ✨", "blog": "المدونة", "about": "من نحن", "contact": "تواصل",
        "back": "رجوع",
        # metal subs
        "dining-tables": "طاولات طعام", "coffee-side-tables": "طاولات وسط وجانبية",
        "consoles": "كونسول ومرايا", "seating-sets": "أطقم جلوس", "chairs": "كراسي",
        "mirrors": "مرايا", "clocks": "ساعات", "lighting": "إضاءة",
        "shelves": "مكتبات ورفوف", "decor": "إكسسوارات وديكور",
        "tv-units": "طاولات شاشة", "swings": "مراجيح", "trolleys": "عربات تقديم",
        # wood series
        "DOGA": "سلسلة الطبيعة", "LUXURY_PREMIUM": "سلسلة لوكس بريميوم",
        "GRAND": "سلسلة Grand", "DELUXE": "سلسلة Deluxe",
        "LUXURY": "سلسلة Luxury", "ICON": "سلسلة Icon",
        "YOUNG": "سلسلة Young — غرف شباب",
        # coffee-side sub panel
        "coffee-side-title": "طاولات وسط وجانبية",
        "coffee-all": "عرض الكل ←",
        "center-only": "طاولة وسط فقط",
        "set-of-2": "طقم 2 جانبية",
        "set-of-3": "طقم 3 جانبية",
        "single-tall-side": "طاولة جانبية فردية طويلة",
        "one-plus-one": "وسط + 1 جانبية",
        "one-plus-two": "وسط + 2 جانبية",
        "one-plus-three": "وسط + 3 جانبية",
        "one-plus-four": "وسط + 4 جانبية",
    },
    "tr": {
        "home": "Anasayfa", "metal": "Metal Mobilya", "wood": "Ahşap Mobilya",
        "packages": "Paketler ✨", "blog": "Blog", "about": "Hakkımızda", "contact": "İletişim",
        "back": "Geri Dön",
        "dining-tables": "Yemek Masaları", "coffee-side-tables": "Orta ve Yan Sehpalar",
        "consoles": "Dresuar ve Konsol", "seating-sets": "Oturma Takımları", "chairs": "Sandalyeler",
        "mirrors": "Aynalar", "clocks": "Saatler", "lighting": "Aydınlatma",
        "shelves": "Kitaplık ve Raflar", "decor": "Aksesuar ve Dekor",
        "tv-units": "TV Üniteleri", "swings": "Salıncaklar", "trolleys": "Servis Arabaları",
        "DOGA": "Doğa Serisi", "LUXURY_PREMIUM": "Luxury Premium Serisi",
        "GRAND": "Grand Serisi", "DELUXE": "Deluxe Serisi",
        "LUXURY": "Luxury Serisi", "ICON": "Icon Serisi",
        "YOUNG": "Young Serisi - Genç Odaları",
        "coffee-side-title": "Orta ve Yan Sehpalar",
        "coffee-all": "Tümünü Gör ←",
        "center-only": "Sadece Orta Sehpa",
        "set-of-2": "2'li Yan Sehpa Takımı",
        "set-of-3": "3'lü Yan Sehpa Takımı",
        "single-tall-side": "Tekli Uzun Yan Sehpa",
        "one-plus-one": "Orta + 1 Yan",
        "one-plus-two": "Orta + 2 Yan",
        "one-plus-three": "Orta + 3 Yan",
        "one-plus-four": "Orta + 4 Yan",
    },
    "en": {
        "home": "Home", "metal": "Metal Furniture", "wood": "Wood Furniture",
        "packages": "Packages ✨", "blog": "Blog", "about": "About", "contact": "Contact",
        "back": "Back",
        "dining-tables": "Dining Tables", "coffee-side-tables": "Coffee & Side Tables",
        "consoles": "Consoles & Mirrors", "seating-sets": "Seating Sets", "chairs": "Chairs",
        "mirrors": "Mirrors", "clocks": "Clocks", "lighting": "Lighting",
        "shelves": "Bookcases & Shelves", "decor": "Accessories & Decor",
        "tv-units": "TV Units", "swings": "Swings", "trolleys": "Serving Trolleys",
        "DOGA": "Doga Series", "LUXURY_PREMIUM": "Luxury Premium Series",
        "GRAND": "Grand Series", "DELUXE": "Deluxe Series",
        "LUXURY": "Luxury Series", "ICON": "Icon Series",
        "YOUNG": "Young Series - Youth Rooms",
        "coffee-side-title": "Coffee & Side Tables",
        "coffee-all": "View All ←",
        "center-only": "Center Table Only",
        "set-of-2": "Set of 2 Side Tables",
        "set-of-3": "Set of 3 Side Tables",
        "single-tall-side": "Single Tall Side Table",
        "one-plus-one": "Center + 1 Side",
        "one-plus-two": "Center + 2 Side",
        "one-plus-three": "Center + 3 Side",
        "one-plus-four": "Center + 4 Side",
    },
}

METAL_SUBS = [
    ("dining-tables", "c/dining-tables.html"),
    ("coffee-side-tables", None),  # marker for sub-trigger button
    ("consoles", "c/consoles.html"),
    ("seating-sets", "c/seating-sets.html"),
    ("chairs", "c/chairs.html"),
    ("mirrors", "c/mirrors.html"),
    ("clocks", "c/clocks.html"),
    ("lighting", "c/lighting.html"),
    ("shelves", "c/shelves.html"),
    ("decor", "c/decor.html"),
    ("tv-units", "c/tv-units.html"),
    ("swings", "c/swings.html"),
    ("trolleys", "c/trolleys.html"),
]
WOOD_SERIES = ["DOGA", "LUXURY_PREMIUM", "GRAND", "DELUXE", "LUXURY", "ICON", "YOUNG"]

COFFEE_PANEL_ITEMS = [
    ("coffee-all", "all.html", True),
    ("center-only", "center-only.html", False),
    ("set-of-2", "set-of-2.html", False),
    ("set-of-3", "set-of-3.html", False),
    ("single-tall-side", "single-tall-side.html", False),
    ("one-plus-one", "one-plus-one.html", False),
    ("one-plus-two", "one-plus-two.html", False),
    ("one-plus-three", "one-plus-three.html", False),
    ("one-plus-four", "one-plus-four.html", False),
]

def build_nav(lang, cur_page, prefix=""):
    """Build the nav block. cur_page is one of: home, metal, wood, packages, blog, about, contact, cart, policy."""
    L = LABELS[lang]
    back_lbl = L["back"]
    # Current markers
    cur = {k: ' aria-current="page"' if k == cur_page else '' for k in ("home","metal","wood","packages","blog","about","contact")}
    on = {k: ' on' if k in ("metal","wood") and k == cur_page else '' for k in ("metal","wood")}

    # Metal items
    metal_cells = []
    for key, href in METAL_SUBS:
        name = L[key]
        if href is None:
            metal_cells.append(f'<button type="button" class="dcat" data-ddsub="WTB">{ICO_DOT}<span>{name}</span><span class="arr">←</span></button>')
        else:
            metal_cells.append(f'<a class="dcat" href="{prefix}{href}">{ICO_DOT}<span>{name}</span><span class="arr">←</span></a>')
    metal_grid = ''.join(metal_cells)
    metal_mback = f'<button class="nav-dd-mback" type="button" data-mback>{back_lbl}</button><div class="nav-dd-mtitle">{L["metal"]}</div>'

    # Wood items (7 series)
    wood_cells = []
    for s in WOOD_SERIES:
        wood_cells.append(f'<a class="dcat" href="{prefix}wood.html#{s}">{ICO_DOT}<span>{L[s]}</span><span class="arr">←</span></a>')
    wood_grid = ''.join(wood_cells)
    wood_mback = f'<button class="nav-dd-mback" type="button" data-mback>{back_lbl}</button><div class="nav-dd-mtitle">{L["wood"]}</div>'

    # Coffee side panel content
    coffee_items = []
    for key, href_leaf, is_all in COFFEE_PANEL_ITEMS:
        cls = ' class="all"' if is_all else ''
        coffee_items.append(f'<a{cls} href="{prefix}c/coffee-side-tables/{href_leaf}">{L[key]}</a>')
    coffee_items_html = ''.join(coffee_items)

    nav = f'''<nav class="nav" id="nav">
<a href="{prefix}index.html"{cur["home"]}>{ICO_HOME}{L["home"]}</a>
<div class="nav-ddwrap" id="ddwrap"><a class="dropdown-trigger{on["metal"]}" href="{prefix}collections.html"{cur["metal"]} aria-haspopup="true">{ICO_METAL}{L["metal"]}<span class="caret">▾</span></a>
<div class="nav-dd" id="megadd"><div class="nav-dd-inner">
<div class="nav-dd-grid">{metal_mback}{metal_grid}</div>
<div class="nav-dd-sub">
<button type="button" class="nav-dd-back" data-ddback>→ {back_lbl}</button>
<div class="nav-dd-sub-panel" data-ddsv="WTB"><h3><a href="{prefix}c/coffee-side-tables.html">{L["coffee-side-title"]}</a></h3><div class="plist">{coffee_items_html}</div></div>
</div>
</div></div></div><div class="nav-ddwrap"><a class="dropdown-trigger{on["wood"]}" href="{prefix}wood.html"{cur["wood"]} aria-haspopup="true">{ICO_WOOD}{L["wood"]}<span class="caret">▾</span></a><div class="nav-dd"><div class="nav-dd-inner"><div class="nav-dd-grid">{wood_mback}{wood_grid}</div></div></div></div>
<a href="{prefix}packages.html"{cur["packages"]}>{ICO_PKG}{L["packages"]}</a><a href="{prefix}blog/index.html"{cur["blog"]}>{ICO_BLOG}{L["blog"]}</a><a href="{prefix}about.html"{cur["about"]}>{ICO_ABOUT}{L["about"]}</a>
<a href="{prefix}contact.html"{cur["contact"]}>{ICO_CONTACT}{L["contact"]}</a>
</nav>'''
    return nav

# Pages to update: (file path, cur_page key, lang, prefix)
def discover_pages():
    """Return list of (path, cur_page, lang, prefix) from the filesystem."""
    pages = []
    # Root-level pages per language
    LANG_DIRS = {"ar": "", "tr": "tr/", "en": "en/"}
    # Map: (root-page basename) -> cur_page key
    ROOT_PAGES = {
        "index.html": "home",
        "collections.html": "metal",
        "about.html": "about",
        "contact.html": "contact",
        "packages.html": "packages",
        "policy.html": "",
        "cart.html": "",
        "wood.html": "wood",
    }
    for lang, ldir in LANG_DIRS.items():
        # To go from a page at depth D inside lang 'ar' back to the root and
        # then to the same-lang section, prefix is "../"*D + ldir
        # Root pages (depth = 0 for AR; depth = 1 for tr/en)
        for name, cur in ROOT_PAGES.items():
            depth = 0 if lang == "ar" else 1
            prefix = "../" * depth + ldir
            path = f"{ldir}{name}"
            if (ROOT / path).exists():
                pages.append((path, cur, lang, prefix))
        # c/*.html (metal subcategory landing pages)
        c_dir = ROOT / f"{ldir}c"
        if c_dir.is_dir():
            depth = 1 if lang == "ar" else 2
            prefix = "../" * depth + ldir
            for f in sorted(c_dir.glob("*.html")):
                rel = str(f.relative_to(ROOT))
                pages.append((rel, "metal", lang, prefix))
            # c/coffee-side-tables/*.html
            sub = c_dir / "coffee-side-tables"
            if sub.is_dir():
                depth2 = 2 if lang == "ar" else 3
                prefix2 = "../" * depth2 + ldir
                for f in sorted(sub.glob("*.html")):
                    rel = str(f.relative_to(ROOT))
                    pages.append((rel, "metal", lang, prefix2))
        # blog/*.html
        blog_dir = ROOT / f"{ldir}blog"
        if blog_dir.is_dir():
            depth = 1 if lang == "ar" else 2
            prefix = "../" * depth + ldir
            for f in sorted(blog_dir.glob("*.html")):
                rel = str(f.relative_to(ROOT))
                pages.append((rel, "blog", lang, prefix))
    return pages

PAGES = discover_pages()

NAV_RE = re.compile(r'<nav class="nav" id="nav">.*?</nav>', re.DOTALL)

changed = 0
for rel, cur, lang, prefix in PAGES:
    path = ROOT / rel
    if not path.exists():
        print(f"- skip (missing): {rel}")
        continue
    html = path.read_text(encoding="utf-8")
    new_nav = build_nav(lang, cur, prefix)
    new_html, n = NAV_RE.subn(new_nav, html, count=1)
    if n == 0:
        print(f"! no match: {rel}")
        continue
    if new_html != html:
        path.write_text(new_html, encoding="utf-8")
        print(f"✓ {rel}")
        changed += 1
    else:
        print(f"= unchanged: {rel}")

print(f"\n{changed} file(s) updated")
