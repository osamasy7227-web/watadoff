#!/usr/bin/env python3
"""
SEO enhancer for watadlux.com
- Injects Product + ItemList JSON-LD into every page that shows product cards
- Injects BreadcrumbList JSON-LD into every page
- Generates image-sitemap.xml from img/p/*.webp
- Works for AR (/), EN (/en/) and TR (/tr/) versions
"""
import os, re, json, sys, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://watadlux.com"

# ---------- Breadcrumb labels per language ----------
LABELS = {
    "ar": {
        "home": "الرئيسية", "collections": "المجموعات",
        "c/dining-tables": "طاولات طعام",
        "c/coffee-side-tables": "طاولات وسط وجانبية",
        "c/consoles": "كونسول ومرايا",
        "c/seating-sets": "أطقم جلوس",
        "c/chairs": "كراسي",
        "c/mirrors": "مرايا",
        "c/clocks": "ساعات",
        "c/lighting": "إضاءة",
        "c/shelves": "مكتبات ورفوف",
        "c/decor": "إكسسوارات وديكور",
        "c/tv-units": "طاولات شاشة",
        "c/swings": "مراجيح",
        "c/trolleys": "عربات تقديم",
        "c/coffee-side-tables/center-only": "طاولة وسط فقط",
        "c/coffee-side-tables/set-of-2": "طقم 2 جانبية",
        "c/coffee-side-tables/set-of-3": "طقم 3 جانبية",
        "c/coffee-side-tables/single-tall-side": "طاولة جانبية فردية",
        "c/coffee-side-tables/one-plus-one": "وسط + 1 جانبية",
        "c/coffee-side-tables/one-plus-two": "وسط + 2 جانبية",
        "c/coffee-side-tables/one-plus-three": "وسط + 3 جانبية",
        "c/coffee-side-tables/one-plus-four": "وسط + 4 جانبية",
        "c/coffee-side-tables/all": "عرض الكل",
        "about": "من نحن", "contact": "تواصل", "policy": "سياسة الإلغاء",
    },
    "en": {
        "home": "Home", "collections": "Collections",
        "c/dining-tables": "Dining Tables",
        "c/coffee-side-tables": "Coffee & Side Tables",
        "c/consoles": "Consoles & Mirrors",
        "c/seating-sets": "Seating Sets",
        "c/chairs": "Chairs",
        "c/mirrors": "Mirrors",
        "c/clocks": "Clocks",
        "c/lighting": "Lighting",
        "c/shelves": "Shelves",
        "c/decor": "Decor",
        "c/tv-units": "TV Units",
        "c/swings": "Swings",
        "c/trolleys": "Trolleys",
        "c/coffee-side-tables/center-only": "Center only",
        "c/coffee-side-tables/set-of-2": "Set of 2",
        "c/coffee-side-tables/set-of-3": "Set of 3",
        "c/coffee-side-tables/single-tall-side": "Single tall side",
        "c/coffee-side-tables/one-plus-one": "1 + 1",
        "c/coffee-side-tables/one-plus-two": "1 + 2",
        "c/coffee-side-tables/one-plus-three": "1 + 3",
        "c/coffee-side-tables/one-plus-four": "1 + 4",
        "c/coffee-side-tables/all": "View all",
        "about": "About", "contact": "Contact", "policy": "Returns policy",
    },
    "tr": {
        "home": "Ana sayfa", "collections": "Koleksiyonlar",
        "c/dining-tables": "Yemek Masaları",
        "c/coffee-side-tables": "Orta ve Yan Sehpalar",
        "c/consoles": "Dresuar ve Aynalar",
        "c/seating-sets": "Oturma Grupları",
        "c/chairs": "Sandalyeler",
        "c/mirrors": "Aynalar",
        "c/clocks": "Saatler",
        "c/lighting": "Aydınlatma",
        "c/shelves": "Kitaplık ve Raflar",
        "c/decor": "Aksesuar ve Dekor",
        "c/tv-units": "TV Üniteleri",
        "c/swings": "Salıncaklar",
        "c/trolleys": "Servis Arabaları",
        "c/coffee-side-tables/center-only": "Yalnızca orta sehpa",
        "c/coffee-side-tables/set-of-2": "2'li yan sehpa seti",
        "c/coffee-side-tables/set-of-3": "3'lü yan sehpa seti",
        "c/coffee-side-tables/single-tall-side": "Tek uzun yan sehpa",
        "c/coffee-side-tables/one-plus-one": "1 + 1",
        "c/coffee-side-tables/one-plus-two": "1 + 2",
        "c/coffee-side-tables/one-plus-three": "1 + 3",
        "c/coffee-side-tables/one-plus-four": "1 + 4",
        "c/coffee-side-tables/all": "Tümünü gör",
        "about": "Hakkımızda", "contact": "İletişim", "policy": "İade politikası",
    },
}

ART_RX = re.compile(
    r'<article\s+class="card"[^>]*?data-code="([A-Z0-9-]+)"[^>]*>'
    r'.*?<img\s+src="([^"]+)"\s+alt="([^"]*)"[^>]*>'
    r'.*?<h3>([^<]+)</h3>'
    r'(?:.*?<p\s+class="ccat">([^<]*)</p>)?'
    r'.*?</article>',
    re.DOTALL
)

JSONLD_MARK_BEGIN = '<!-- seo-enhance:start -->'
JSONLD_MARK_END = '<!-- seo-enhance:end -->'


def extract_products(html_text: str, base_prefix: str):
    """Return list of product dicts from static HTML cards."""
    out = []
    for m in ART_RX.finditer(html_text):
        code, img_rel, img_alt, name, cat = m.groups()
        img_abs = img_rel
        if not img_abs.startswith("http"):
            img_abs = f"{BASE}{base_prefix}/{img_rel.lstrip('./')}".replace(f"{BASE}/{BASE}", BASE)
            # simpler: resolve manually
            if img_rel.startswith('../'):
                img_abs = f"{BASE}/{img_rel.lstrip('./')}"
            elif img_rel.startswith('img/'):
                img_abs = f"{BASE}/{img_rel}"
            elif img_rel.startswith('/'):
                img_abs = f"{BASE}{img_rel}"
            else:
                img_abs = f"{BASE}/{img_rel}"
        out.append({
            "code": code,
            "img": img_abs,
            "alt": html.unescape(img_alt),
            "name": html.unescape(name).strip(),
            "cat": html.unescape(cat or "").strip(),
        })
    return out


def build_breadcrumb(lang: str, url_path: str, page_title: str):
    """Build BreadcrumbList schema."""
    lbl = LABELS[lang]
    prefix = f"/{lang}" if lang != "ar" else ""
    items = [
        {"@type": "ListItem", "position": 1, "name": lbl["home"], "item": f"{BASE}{prefix}/"}
    ]
    # Strip leading /lang/ and trailing /
    p = url_path
    if lang != "ar" and p.startswith(f"/{lang}/"):
        p = p[len(f"/{lang}"):]
    p = p.strip("/").removesuffix(".html")
    if p in ("", "index"):
        return {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": items,
        }
    # Build cumulative path labels. Pages under /c/ get a "Collections" step first.
    parts = p.split("/")
    pos = 2
    if parts and parts[0] == "c":
        # Skip bare 'c' (it's a folder not a page); insert Collections step
        items.append({
            "@type": "ListItem", "position": pos,
            "name": lbl["collections"],
            "item": f"{BASE}{prefix}/collections.html",
        })
        pos += 1
        parts = parts[1:]
        # Remaining parts are keyed by 'c/<slug>' not just '<slug>'
        key_prefix = "c/"
    else:
        key_prefix = ""
    acc_path = "c" if key_prefix else ""
    for seg in parts:
        acc_path = seg if not acc_path else f"{acc_path}/{seg}"
        key = key_prefix + "/".join(acc_path.split("/")[1:]) if key_prefix else acc_path
        label = lbl.get(key, seg.replace("-", " ").title())
        full_url = f"{BASE}{prefix}/{acc_path}.html"
        items.append({"@type": "ListItem", "position": pos, "name": label, "item": full_url})
        pos += 1
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": items,
    }


def build_itemlist(products, page_url, page_name):
    """Build ItemList of Products."""
    if not products:
        return None
    list_items = []
    for i, p in enumerate(products, 1):
        list_items.append({
            "@type": "ListItem",
            "position": i,
            "item": {
                "@type": "Product",
                "name": p["name"],
                "sku": p["code"],
                "image": p["img"],
                "brand": {"@type": "Brand", "name": "WATAD"},
                "category": p["cat"] or None,
                "description": p["alt"] or p["name"],
                "offers": {
                    "@type": "Offer",
                    "priceCurrency": "USD",
                    "price": "0",
                    "availability": "https://schema.org/InStock",
                    "priceSpecification": {
                        "@type": "PriceSpecification",
                        "priceCurrency": "USD",
                        "valueAddedTaxIncluded": False,
                    },
                    "url": page_url,
                    "seller": {"@type": "Organization", "name": "WATAD"},
                }
            }
        })
        # Remove None category
        if list_items[-1]["item"]["category"] is None:
            del list_items[-1]["item"]["category"]
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": page_name,
        "numberOfItems": len(products),
        "itemListElement": list_items,
    }


def inject_jsonld(html_text: str, schemas: list):
    """Insert JSON-LD <script> blocks before </head>, replacing any previous block."""
    # Remove old block
    html_text = re.sub(
        re.escape(JSONLD_MARK_BEGIN) + r'.*?' + re.escape(JSONLD_MARK_END),
        '', html_text, flags=re.DOTALL
    )
    blocks = []
    for s in schemas:
        if not s:
            continue
        blocks.append('<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False, separators=(',', ':')) + '</script>')
    payload = JSONLD_MARK_BEGIN + ''.join(blocks) + JSONLD_MARK_END
    if '</head>' in html_text:
        return html_text.replace('</head>', payload + '</head>', 1)
    return html_text + payload


def process_html_file(abs_path: Path):
    rel = abs_path.relative_to(ROOT).as_posix()
    # Determine language
    if rel.startswith("en/"):
        lang = "en"
    elif rel.startswith("tr/"):
        lang = "tr"
    else:
        lang = "ar"

    url_path = "/" + rel
    page_url = BASE + url_path
    text = abs_path.read_text(encoding="utf-8")

    # Extract page title
    title_m = re.search(r'<title>([^<]+)</title>', text)
    page_name = title_m.group(1).strip() if title_m else rel

    # Base prefix for resolving relative image URLs
    # e.g. page at c/consoles.html → images are 'img/p/..' resolved as /c/img/p..
    # BUT pages use ../ for category pages
    base_prefix = "/" + "/".join(rel.split("/")[:-1]) if "/" in rel else ""

    products = extract_products(text, base_prefix)
    schemas = []
    schemas.append(build_breadcrumb(lang, url_path, page_name))
    if products:
        schemas.append(build_itemlist(products, page_url, page_name))

    new_text = inject_jsonld(text, schemas)
    if new_text != text:
        abs_path.write_text(new_text, encoding="utf-8")
        return len(products)
    return -1


def find_html_pages():
    """All HTML pages that should get schema."""
    pages = []
    patterns = [
        "index.html", "collections.html", "about.html", "contact.html", "policy.html",
    ]
    for pat in patterns:
        p = ROOT / pat
        if p.exists():
            pages.append(p)
    for base in ["c", "en", "tr", "en/c", "tr/c"]:
        d = ROOT / base
        if d.is_dir():
            pages.extend(sorted(d.rglob("*.html")))
    return pages


def build_image_sitemap():
    """Generate image-sitemap.xml listing all product images."""
    img_dir = ROOT / "img" / "p"
    if not img_dir.is_dir():
        print("No img/p/ folder; skipping image sitemap")
        return
    # Group images by product code
    imgs_by_code = {}
    for f in sorted(img_dir.glob("*.webp")):
        name = f.stem  # e.g. wtb1-001-1
        # Split into code and index: last -N is index
        m = re.match(r'^(.+)-(\d+)$', name)
        if not m:
            continue
        code = m.group(1).upper()
        imgs_by_code.setdefault(code, []).append(f.name)

    # Output: one <url> entry per collections page, with <image:image> for each
    out = ['<?xml version="1.0" encoding="UTF-8"?>']
    out.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">')

    # One entry for collections.html containing all images
    out.append(f'<url><loc>{BASE}/collections.html</loc>')
    for code, imgs in sorted(imgs_by_code.items()):
        for img in imgs:
            out.append(f'<image:image><image:loc>{BASE}/img/p/{img}</image:loc><image:title>{html.escape(code)}</image:title></image:image>')
    out.append('</url>')

    out.append('</urlset>')
    (ROOT / "sitemap-images.xml").write_text("\n".join(out), encoding="utf-8")
    print(f"image sitemap: {sum(len(v) for v in imgs_by_code.values())} images across {len(imgs_by_code)} codes")


def update_root_sitemap_index():
    """Create/update sitemap-index.xml that references both sitemaps."""
    content = f'''<?xml version="1.0" encoding="UTF-8"?>
<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<sitemap><loc>{BASE}/sitemap.xml</loc></sitemap>
<sitemap><loc>{BASE}/sitemap-images.xml</loc></sitemap>
</sitemapindex>
'''
    (ROOT / "sitemap-index.xml").write_text(content, encoding="utf-8")


def update_robots():
    """Point robots.txt to the sitemap index."""
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\n"
        f"Sitemap: {BASE}/sitemap.xml\n"
        f"Sitemap: {BASE}/sitemap-images.xml\n",
        encoding="utf-8"
    )


def main():
    pages = find_html_pages()
    total_products = 0
    changed = 0
    for p in pages:
        r = process_html_file(p)
        if r >= 0:
            changed += 1
            total_products += r
    print(f"updated {changed} pages, {total_products} total product schemas written")

    build_image_sitemap()
    update_root_sitemap_index()
    update_robots()
    print("sitemap-images.xml + sitemap-index.xml + robots.txt updated")


if __name__ == "__main__":
    main()
