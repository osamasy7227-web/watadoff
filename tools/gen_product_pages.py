#!/usr/bin/env python3
"""
Generate individual product pages at /p/{code}.html for each of 3 languages.
Each page is SEO-complete with Product + Breadcrumb schema, uses existing CSS,
and shows the product's details with a WhatsApp CTA.
"""
import os, re, json, html as htmllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://watadlux.com"
WA_PHONE = "905314532317"

# Category slug map (ar cat name → c/ URL slug)
CAT_SLUG = {
    # Arabic
    "طاولات طعام": "dining-tables",
    "طاولات وسط وجانبية": "coffee-side-tables",
    "كونسول ومرايا": "consoles",
    "أطقم جلوس": "seating-sets",
    "كراسي": "chairs",
    "مرايا": "mirrors",
    "ساعات": "clocks",
    "إضاءة": "lighting",
    "مكتبات ورفوف": "shelves",
    "إكسسوارات وديكور": "decor",
    "طاولات شاشة": "tv-units",
    "مراجيح": "swings",
    "عربات تقديم": "trolleys",
    # English
    "Dining Tables": "dining-tables",
    "Coffee & Side Tables": "coffee-side-tables",
    "Consoles & Mirrors": "consoles",
    "Seating Sets": "seating-sets",
    "Chairs": "chairs",
    "Mirrors": "mirrors",
    "Clocks": "clocks",
    "Lighting": "lighting",
    "Shelves": "shelves",
    "Decor": "decor",
    "TV Units": "tv-units",
    "Swings": "swings",
    "Serving Trolleys": "trolleys",
    # Turkish
    "Yemek Masaları": "dining-tables",
    "Orta ve Yan Sehpalar": "coffee-side-tables",
    "Dresuar ve Aynalar": "consoles",
    "Oturma Grupları": "seating-sets",
    "Sandalyeler": "chairs",
    "Aynalar": "mirrors",
    "Saatler": "clocks",
    "Aydınlatma": "lighting",
    "Kitaplık ve Raflar": "shelves",
    "Aksesuar ve Dekor": "decor",
    "TV Üniteleri": "tv-units",
    "Salıncaklar": "swings",
    "Servis Arabaları": "trolleys",
}

LANG_INFO = {
    "ar": {
        "dir": "rtl", "locale": "ar_AR",
        "home": "الرئيسية", "collections": "المجموعات",
        "about": "من نحن", "contact": "تواصل",
        "want_quote": "اطلب عرض سعر", "whatsapp": "WhatsApp",
        "description": "الوصف",
        "specs": "المواصفات", "surfaces": "خيارات السطح",
        "all_cat": "عرض كل المجموعة",
        "features": "المميزات",
        "ask_about": "اسأل عنها عبر واتساب",
        "back_to": "رجوع إلى",
        "brand_tag": "وتد — WATAD · أثاث معدني فاخر من إسطنبول",
        "footer_tag": "أثاث معدني فاخر من إسطنبول.",
        "policies": "سياساتنا",
        "cancel_policy": "سياسة الإلغاء والاسترجاع",
        "wa_prefill": f"مرحباً وتد، بدي استفسر عن القطعة",
    },
    "en": {
        "dir": "ltr", "locale": "en_US",
        "home": "Home", "collections": "Collections",
        "about": "About", "contact": "Contact",
        "want_quote": "Request a quote", "whatsapp": "WhatsApp",
        "description": "Description",
        "specs": "Specifications", "surfaces": "Surface options",
        "all_cat": "View full collection",
        "features": "Features",
        "ask_about": "Ask about this piece on WhatsApp",
        "back_to": "Back to",
        "brand_tag": "WATAD · Luxury metal furniture from Istanbul",
        "footer_tag": "Luxury metal furniture from Istanbul.",
        "policies": "Policies",
        "cancel_policy": "Returns & cancellation policy",
        "wa_prefill": "Hi WATAD, I'd like to ask about",
    },
    "tr": {
        "dir": "ltr", "locale": "tr_TR",
        "home": "Ana sayfa", "collections": "Koleksiyonlar",
        "about": "Hakkımızda", "contact": "İletişim",
        "want_quote": "Fiyat teklifi iste", "whatsapp": "WhatsApp",
        "description": "Açıklama",
        "specs": "Özellikler", "surfaces": "Yüzey seçenekleri",
        "all_cat": "Tüm koleksiyonu gör",
        "features": "Özellikler",
        "ask_about": "WhatsApp'tan bu parçayı sor",
        "back_to": "Geri dön",
        "brand_tag": "WATAD · İstanbul'dan lüks metal mobilya",
        "footer_tag": "İstanbul'dan lüks metal mobilya.",
        "policies": "Politikalarımız",
        "cancel_policy": "İptal ve iade politikası",
        "wa_prefill": "Merhaba WATAD, şu ürün hakkında bilgi almak istiyorum",
    },
}


def load_products(lang):
    path = ROOT / "collections.html" if lang == "ar" else ROOT / lang / "collections.html"
    text = path.read_text(encoding="utf-8")
    m = re.search(r'window\.P\s*=\s*(\[.+?\]);\s*</script>', text, re.DOTALL)
    return json.loads(m.group(1))


def clean_md(text):
    """Strip simple markdown bold/italic markers and keep plain text."""
    if not text:
        return ""
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
    text = re.sub(r'\*([^*]+)\*', r'\1', text)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    return text.strip()


def esc(s):
    return htmllib.escape(s if s is not None else "", quote=True)


def resolve_cat_url(lang_prefix, cat_name, depth_prefix):
    slug = CAT_SLUG.get(cat_name, "")
    if not slug:
        return f"{depth_prefix}collections.html"
    return f"{depth_prefix}c/{slug}.html"


def build_page(lang, prod, all_langs_codes):
    """Generate one product page."""
    L = LANG_INFO[lang]
    code = prod["code"]
    code_lower = code.lower()
    name = prod["name"]
    cat = prod.get("cat", "")
    cat_slug = CAT_SLUG.get(cat, "")
    desc = prod.get("desc") or {}
    intro = clean_md(desc.get("intro", ""))
    feats = [clean_md(f) for f in (desc.get("feats") or [])]
    # Normalize image paths: strip leading ../ so they start with "img/"
    raw_imgs = prod.get("imgs") or []
    imgs = []
    for im in raw_imgs:
        # Strip leading ../ segments
        im = re.sub(r'^(\.\./)+', '', im)
        if not im.startswith('img/') and not im.startswith('/'):
            # Fallback: keep as-is
            pass
        imgs.append(im)
    specs = prod.get("specs") or []
    surfaces = prod.get("surfaces") or []

    # Depth prefix: /p/foo.html → "../"
    depth_prefix = "../"
    img_prefix = "../"

    # Page URL
    lang_url_prefix = "" if lang == "ar" else f"/{lang}"
    page_url = f"{BASE}{lang_url_prefix}/p/{code_lower}.html"

    # Hreflang URLs (same product in other languages)
    hreflangs = {
        "ar": f"{BASE}/p/{code_lower}.html",
        "en": f"{BASE}/en/p/{code_lower}.html",
        "tr": f"{BASE}/tr/p/{code_lower}.html",
    }
    hreflang_tags = "".join(
        f'<link rel="alternate" hreflang="{k}" href="{v}">'
        for k, v in hreflangs.items()
    ) + f'<link rel="alternate" hreflang="x-default" href="{hreflangs["ar"]}">'

    # Meta description — intro trimmed to 160 chars, no markdown
    meta_desc = intro[:160] if intro else f"{name} — {L['brand_tag']}"
    meta_desc = meta_desc.replace('\n', ' ').replace('  ', ' ')

    # Primary image
    primary_img = imgs[0] if imgs else "img/og.jpg"
    og_img = f"{BASE}/{primary_img}"

    # WhatsApp URL
    import urllib.parse
    wa_msg = f"{L['wa_prefill']} {code} — {name}"
    wa_url = f"https://wa.me/{WA_PHONE}?text={urllib.parse.quote(wa_msg)}"

    # Breadcrumb + Product schema
    breadcrumb_items = [
        {"@type": "ListItem", "position": 1, "name": L["home"], "item": f"{BASE}{lang_url_prefix}/"},
        {"@type": "ListItem", "position": 2, "name": L["collections"], "item": f"{BASE}{lang_url_prefix}/collections.html"},
    ]
    if cat_slug:
        breadcrumb_items.append({
            "@type": "ListItem", "position": 3, "name": cat,
            "item": f"{BASE}{lang_url_prefix}/c/{cat_slug}.html",
        })
    breadcrumb_items.append({
        "@type": "ListItem", "position": len(breadcrumb_items) + 1,
        "name": name, "item": page_url,
    })

    breadcrumb_schema = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": breadcrumb_items,
    }

    product_schema = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": name,
        "sku": code,
        "image": [f"{BASE}/{img}" for img in imgs],
        "description": intro or name,
        "brand": {"@type": "Brand", "name": "WATAD"},
        "category": cat,
        "offers": {
            "@type": "Offer",
            "priceCurrency": "USD",
            "price": "0",
            "availability": "https://schema.org/InStock",
            "url": page_url,
            "seller": {"@type": "Organization", "name": "WATAD"},
            "priceSpecification": {
                "@type": "PriceSpecification",
                "priceCurrency": "USD",
                "valueAddedTaxIncluded": False,
            },
        },
    }

    # Gallery HTML
    gallery_html = ""
    for i, img in enumerate(imgs):
        alt_text = f"{esc(name)} {code} - {i+1}"
        gallery_html += (
            f'<figure class="pgal-item">'
            f'<img src="{img_prefix}{esc(img)}" alt="{alt_text}" loading="lazy" width="800" height="1000">'
            f'</figure>'
        )

    # Specs HTML
    specs_html = ""
    if specs:
        specs_html = f'<h2>{L["specs"]}</h2><table class="spec-tbl">'
        for s in specs:
            section = s.get("s", "")
            label = s.get("l", "")
            value = s.get("v", "")
            if section:
                specs_html += f'<tr><th>{esc(section)}</th><td>{esc(label)}: {esc(value)}</td></tr>'
            else:
                specs_html += f'<tr><th>{esc(label)}</th><td>{esc(value)}</td></tr>'
        specs_html += "</table>"

    # Features HTML
    feats_html = ""
    if feats:
        feats_html = f'<h2>{L["features"]}</h2><ul class="feats">'
        for f in feats:
            feats_html += f'<li>{esc(f)}</li>'
        feats_html += '</ul>'

    # Surfaces HTML
    surfaces_html = ""
    if surfaces:
        surfaces_html = f'<p class="surf"><strong>{L["surfaces"]}:</strong> {esc(", ".join(surfaces))}</p>'

    # Back-to-category link
    back_html = ""
    if cat_slug:
        back_html = f'<a class="back" href="{depth_prefix}c/{cat_slug}.html">← {L["back_to"]} {esc(cat)}</a>'

    # Build simple nav - matches existing pages' pattern
    nav_links = (
        f'<a href="{depth_prefix}index.html">{L["home"]}</a>'
        f'<a href="{depth_prefix}collections.html">{L["collections"]}</a>'
        f'<a href="{depth_prefix}about.html">{L["about"]}</a>'
        f'<a href="{depth_prefix}contact.html">{L["contact"]}</a>'
    )

    # Language switcher links to same product in each language
    lang_switcher = (
        f'<a href="{depth_prefix if lang=="ar" else depth_prefix+"../"}p/{code_lower}.html" lang="ar"{" aria-current=true" if lang=="ar" else ""}>AR</a>'
        f'<a href="{depth_prefix if lang=="tr" else depth_prefix+"../"}tr/p/{code_lower}.html" lang="tr"{" aria-current=true" if lang=="tr" else ""}>TR</a>'
        f'<a href="{depth_prefix if lang=="en" else depth_prefix+"../"}en/p/{code_lower}.html" lang="en"{" aria-current=true" if lang=="en" else ""}>EN</a>'
    )

    # Fix: language switcher — always start from root
    def lang_link(target_lang):
        prefix = "" if target_lang == "ar" else f"{target_lang}/"
        return f'{depth_prefix}{prefix}p/{code_lower}.html' if target_lang == "ar" else f'{depth_prefix}{prefix}p/{code_lower}.html'
    # Build switch by pointing to /lang/p/code.html paths relative from /{lang}/p/
    # From /p/x.html → ../en/p/x.html
    # From /en/p/x.html → ../../p/x.html, ../../tr/p/x.html
    def rel_lang_path(from_lang, to_lang, slug):
        from_depth = 1 if from_lang == "ar" else 2
        up = "../" * from_depth
        lang_seg = "" if to_lang == "ar" else f"{to_lang}/"
        return f"{up}{lang_seg}p/{slug}.html"

    lang_switcher = (
        f'<a href="{rel_lang_path(lang,"ar",code_lower)}" lang="ar"{" aria-current=true" if lang=="ar" else ""}>AR</a>'
        f'<a href="{rel_lang_path(lang,"tr",code_lower)}" lang="tr"{" aria-current=true" if lang=="tr" else ""}>TR</a>'
        f'<a href="{rel_lang_path(lang,"en",code_lower)}" lang="en"{" aria-current=true" if lang=="en" else ""}>EN</a>'
    )

    # Image depth also depends on lang
    if lang == "ar":
        img_prefix = "../"
        depth_prefix = "../"
    else:
        img_prefix = "../../"
        depth_prefix = "../../"
    # Rebuild gallery / back / nav with corrected prefix
    gallery_html = ""
    for i, img in enumerate(imgs):
        alt_text = f"{esc(name)} {code} - {i+1}"
        gallery_html += (
            f'<figure class="pgal-item">'
            f'<img src="{img_prefix}{esc(img)}" alt="{alt_text}" loading="lazy" width="800" height="1000">'
            f'</figure>'
        )
    if cat_slug:
        back_html = f'<a class="back" href="{depth_prefix}c/{cat_slug}.html">← {L["back_to"]} {esc(cat)}</a>'
    nav_links = (
        f'<a href="{depth_prefix}index.html">{L["home"]}</a>'
        f'<a href="{depth_prefix}collections.html">{L["collections"]}</a>'
        f'<a href="{depth_prefix}about.html">{L["about"]}</a>'
        f'<a href="{depth_prefix}contact.html">{L["contact"]}</a>'
    )

    # Footer category links
    footer_cats_html = "".join(
        f'<a href="{depth_prefix}c/{slug}.html">{esc(label)}</a>'
        for label, slug in [
            ((cat if lang=="ar" else cat), cat_slug),
        ] if slug
    )

    html_out = f'''<!DOCTYPE html>
<html lang="{lang}" dir="{L['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(name)} ({code}) | WATAD</title>
<meta name="description" content="{esc(meta_desc)}">
<link rel="canonical" href="{page_url}">
{hreflang_tags}
<meta property="og:type" content="product">
<meta property="og:site_name" content="WATAD">
<meta property="og:title" content="{esc(name)} ({code}) | WATAD">
<meta property="og:description" content="{esc(meta_desc)}">
<meta property="og:url" content="{page_url}">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="{L['locale']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0e0e0f">
<link rel="icon" href="{depth_prefix}img/favicon.ico" sizes="any">
<link rel="icon" href="{depth_prefix}img/brand/watad-icon-256.png" type="image/png" sizes="256x256">
<link rel="apple-touch-icon" href="{depth_prefix}img/brand/watad-icon-256.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Urbanist:ital,wght@0,300..800;1,300..600&family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{depth_prefix}assets/style.css?v=20261213w9">
<script type="application/ld+json">{json.dumps(breadcrumb_schema, ensure_ascii=False, separators=(",",":"))}</script>
<script type="application/ld+json">{json.dumps(product_schema, ensure_ascii=False, separators=(",",":"))}</script>
<style>
.pdet{{max-width:1200px;margin:0 auto;padding:24px 20px 64px}}
.pdet .back{{display:inline-block;margin-bottom:16px;color:var(--pri,#b8945a);text-decoration:none;font-weight:500}}
.pdet h1{{font-size:28px;margin:8px 0 6px}}
.pdet .pcode{{opacity:.6;font-size:14px;letter-spacing:.5px;margin-bottom:24px;font-family:monospace}}
.pdet .pgal{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px;margin:16px 0}}
.pdet .pgal-item{{margin:0;border-radius:12px;overflow:hidden;background:#f5f1e8}}
.pdet .pgal-item img{{width:100%;height:auto;display:block}}
.pdet h2{{font-size:20px;margin:28px 0 12px}}
.pdet p.intro{{line-height:1.7;font-size:16px;color:#333;white-space:pre-wrap}}
.pdet .feats{{padding-right:20px;line-height:1.9}}
.pdet .spec-tbl{{width:100%;border-collapse:collapse;margin:12px 0}}
.pdet .spec-tbl th,.pdet .spec-tbl td{{text-align:start;padding:10px 12px;border-bottom:1px solid #eee}}
.pdet .spec-tbl th{{background:#faf7f0;width:40%;font-weight:600;color:#555}}
.pdet .surf{{background:#faf7f0;padding:12px 16px;border-radius:8px;margin:16px 0}}
.pdet .cta-wa{{display:inline-block;background:#25D366;color:#fff;padding:14px 28px;border-radius:999px;text-decoration:none;font-weight:600;margin-top:24px}}
.pdet .cta-wa:hover{{background:#1ebe57}}
.pdet .all-cat{{display:inline-block;margin:24px 16px 0 0;color:#666;text-decoration:underline}}
</style>
</head>
<body><header class="top"><div class="wrap bar">
<a class="logo" href="{depth_prefix}index.html" aria-label="WATAD"><img src="{depth_prefix}img/brand/watad-logo.webp" alt="WATAD — وتد" class="logo-img"></a>
<nav class="nav">{nav_links}</nav>
<div class="tools">
<a class="qbtn" href="{wa_url}">{L['want_quote']}</a>
<div class="langs">{lang_switcher}</div>
<a class="wa-btn" href="{wa_url}" aria-label="WhatsApp">💬</a>
</div>
</div></header><main>
<section class="pdet">
{back_html}
<h1>{esc(name)}</h1>
<div class="pcode" dir="ltr">{code}</div>
<div class="pgal">{gallery_html}</div>
<h2>{L['description']}</h2>
<p class="intro">{esc(intro)}</p>
{surfaces_html}
{feats_html}
{specs_html}
<a class="cta-wa" href="{wa_url}">{L['ask_about']}</a>
{f'<a class="all-cat" href="{depth_prefix}c/{cat_slug}.html">{L["all_cat"]} →</a>' if cat_slug else ''}
</section>
</main><footer class="foot"><div class="wrap fg">
<div><a class="logo" href="{depth_prefix}index.html"><img src="{depth_prefix}img/brand/watad-logo.webp" alt="WATAD — وتد" class="logo-img"></a><p>{L['footer_tag']}</p></div>
<div><h3>{L['collections']}</h3><div class="flinks"><a href="{depth_prefix}collections.html">{L['collections']}</a></div></div>
<div><h3>{L['policies']}</h3><div class="flinks one"><a href="{depth_prefix}policy.html">{L['cancel_policy']}</a></div></div>
<div><h3>{L['contact']}</h3><p dir="ltr" class="ph"><a href="{wa_url}">+90 531 453 23 17</a></p><p>Istanbul, Türkiye</p></div>
</div><div class="wrap small">© 2026 WATAD</div></footer>
</body></html>'''
    return html_out


def main():
    # Load product data per language
    products_by_lang = {lang: {p["code"]: p for p in load_products(lang)} for lang in ["ar", "en", "tr"]}

    # Codes union
    all_codes = set()
    for d in products_by_lang.values():
        all_codes.update(d.keys())

    count = 0
    product_urls = []
    for lang in ["ar", "en", "tr"]:
        lang_dir = ROOT if lang == "ar" else ROOT / lang
        p_dir = lang_dir / "p"
        p_dir.mkdir(parents=True, exist_ok=True)
        for code in all_codes:
            prod = products_by_lang[lang].get(code)
            if not prod:
                continue
            page_html = build_page(lang, prod, all_codes)
            out_path = p_dir / f"{code.lower()}.html"
            out_path.write_text(page_html, encoding="utf-8")
            count += 1
            if lang == "ar":
                product_urls.append(code.lower())
    print(f"Generated {count} product pages")
    return product_urls


def update_sitemap(product_codes):
    """Add product URLs (ar/en/tr) to sitemap.xml, replacing any prior product block."""
    sm_path = ROOT / "sitemap.xml"
    text = sm_path.read_text(encoding="utf-8")

    MARK_BEGIN = "<!--products:start-->"
    MARK_END = "<!--products:end-->"

    # Remove old block if exists
    text = re.sub(re.escape(MARK_BEGIN) + r".*?" + re.escape(MARK_END), "", text, flags=re.DOTALL)

    parts = [MARK_BEGIN]
    for code in sorted(product_codes):
        ar_u = f"{BASE}/p/{code}.html"
        en_u = f"{BASE}/en/p/{code}.html"
        tr_u = f"{BASE}/tr/p/{code}.html"
        for loc in (ar_u, tr_u, en_u):
            parts.append(
                f'<url><loc>{loc}</loc>'
                f'<xhtml:link rel="alternate" hreflang="ar" href="{ar_u}"/>'
                f'<xhtml:link rel="alternate" hreflang="tr" href="{tr_u}"/>'
                f'<xhtml:link rel="alternate" hreflang="en" href="{en_u}"/>'
                f'</url>'
            )
    parts.append(MARK_END)
    block = "".join(parts)

    # Inject before </urlset>
    if "</urlset>" in text:
        text = text.replace("</urlset>", block + "</urlset>")
    sm_path.write_text(text, encoding="utf-8")
    print(f"sitemap.xml: added {len(product_codes) * 3} product URLs")


if __name__ == "__main__":
    urls = main()
    print(f"Unique product URLs: {len(urls)}")
    update_sitemap(urls)
