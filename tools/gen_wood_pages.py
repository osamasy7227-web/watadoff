# -*- coding: utf-8 -*-
"""Generate individual product pages for wood products in AR/TR/EN."""
import os, sys, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from wood_data import PRODUCTS, CATS, UI, WHATSAPP
from wood_specs import get_specs
from gen_wood import header_block, footer_block, wa_url

ROOT = Path(__file__).parent.parent


# ========= Set contents (what each ARGE set actually contains) =========
# Each entry: dict of lang → list of items (each item = "عدد × اسم")
def get_set_contents(code, lang):
    """Return list of (item_label, note) tuples describing what the set contains.
    For ARGE products (WB-016+, WD-010+, WLB-005+).
    Returns empty list for non-ARGE products.
    """
    # Determine which ARGE pattern this product uses
    is_arge = False
    pattern = None
    if code.startswith("WB-"):
        num = int(code.split("-")[1])
        if 16 <= num <= 24: pattern="grand_bedroom"; is_arge=True
        elif num in (25, 26): pattern="deluxe_bedroom_std"; is_arge=True  # ATLAS, CAMELIA
        elif 27 <= num <= 34: pattern="deluxe_bedroom_big"; is_arge=True  # OSLO-type
        elif 35 <= num <= 45: pattern="icon_bedroom"; is_arge=True
        elif 46 <= num <= 48: pattern="young_bedroom"; is_arge=True
    elif code.startswith("WD-"):
        num = int(code.split("-")[1])
        if 10 <= num <= 22: pattern="dining"; is_arge=True
    elif code.startswith("WLB-"):
        num = int(code.split("-")[1])
        if 5 <= num <= 10: pattern="luxury_bedroom"; is_arge=True

    if not is_arge:
        return []

    # Contents per pattern (ar / tr / en)
    CONTENTS = {
        "grand_bedroom": {
            "ar": [
                "1× سرير مع قاعدة سرير قابلة للرفع (مقاس المرتبة 160×200)",
                "1× رأس سرير مبطّن مع إضاءة LED",
                "2× كومودينة (مع درج)",
                "1× تسريحة (شفونير) + مرآة دائرية LED",
                "1× دولاب 4 أبواب (منها بابين مرآة)",
                "تصميم مسجّل التصميم (Tasarım Patentli) — خامة MDF 100%",
            ],
            "tr": [
                "1× Baza (160×200 yatak için)",
                "1× LED aydınlatmalı başlık",
                "2× Komodin (çekmeceli)",
                "1× Şifonyer + LED aynalı",
                "1× 4 Kapılı Dolap (2 aynalı)",
                "Tasarım Patentli — %100 MDF",
            ],
            "en": [
                "1× Bed base with lift (fits 160×200 mattress)",
                "1× Upholstered headboard with LED",
                "2× Nightstands (with drawer)",
                "1× Dresser + round LED mirror",
                "1× 4-door wardrobe (2 mirrored)",
                "Patented design — 100% MDF",
            ],
        },
        "deluxe_bedroom_std": {
            "ar": [
                "1× سرير مع قاعدة سرير قابلة للرفع (مقاس المرتبة 160×200)",
                "1× رأس سرير مبطّن مع إضاءة LED (CAMELIA: مركّب من 3 قطع 165+58+58)",
                "2× كومودينة (مع درج)",
                "1× تسريحة (شفونير) + مرآة دائرية LED",
                "1× دولاب 4 أبواب (منها بابين مرآة)",
                "إضاءة LED داخل القسم الأوسط من الدولاب",
                "تصميم مسجّل التصميم (Tasarım Patentli) — خامة MDF 100%",
            ],
            "tr": [
                "1× Baza (160×200)",
                "1× LED başlık (CAMELIA: 165+58+58 bölmeli)",
                "2× Komodin",
                "1× Şifonyer + LED ayna",
                "1× 4 Kapılı Dolap (aynalı)",
                "Orta bölmede LED aydınlatma",
                "Tasarım Patentli — %100 MDF",
            ],
            "en": [
                "1× Bed base (160×200)",
                "1× LED headboard (CAMELIA: 165+58+58 composite)",
                "2× Nightstands",
                "1× Dresser + LED mirror",
                "1× 4-door wardrobe (mirrored)",
                "LED inside the middle wardrobe section",
                "Patented design — 100% MDF",
            ],
        },
        "deluxe_bedroom_big": {
            "ar": [
                "1× سرير مع قاعدة سرير قابلة للرفع (مقاس المرتبة 160×200)",
                "1× رأس سرير عريض 208سم مع إضاءة LED",
                "2× كومودينة كبيرة (مع أدراج)",
                "1× تسريحة Hollywood عالية (شفونير 169سم) + مرآة LED",
                "1× دولاب 4 أبواب عريض 240سم (مع مرآة)",
                "إضاءة LED داخل القسم الأوسط من الدولاب",
                "تصميم مسجّل التصميم (Tasarım Patentli) — خامة MDF 100%",
            ],
            "tr": [
                "1× Baza (160×200)",
                "1× 208 cm geniş LED başlık",
                "2× Büyük komodin",
                "1× Yüksek Hollywood tipi şifonyer (169 cm) + LED ayna",
                "1× 4 Kapılı 240 cm genişlikte dolap (aynalı)",
                "Orta bölmede LED aydınlatma",
                "Tasarım Patentli — %100 MDF",
            ],
            "en": [
                "1× Bed base (160×200)",
                "1× 208 cm wide LED headboard",
                "2× Large nightstands",
                "1× Tall Hollywood dresser (169 cm) + LED mirror",
                "1× 4-door wardrobe 240 cm wide (mirrored)",
                "LED inside the middle wardrobe section",
                "Patented design — 100% MDF",
            ],
        },
        "luxury_bedroom": {
            "ar": [
                "1× قاعدة سرير قابلة للرفع (مقاس المرتبة 160×200)",
                "1× رأس سرير فاخر مرتفع 180سم مع عمود إضاءة جانبي",
                "2× كومودينة طويلة 180سم (بتصميم عمودي مع أدراج ومرآة)",
                "1× تسريحة Hollywood (شفونير 110×96سم) + مرآة LED ذات لمبات ماكياج",
                "1× خزانة عمودية جانبية (Şifonyer Boy Dolap) 45×181سم",
                "1× دولاب 6 أبواب فاخر 260سم (مع مرآة وإضاءة داخلية + منفذ USB و Type-C)",
                "تصميم مسجّل التصميم (Tasarım Patentli) — خامة MDF 100%",
            ],
            "tr": [
                "1× Baza (160×200)",
                "1× 180 cm yükseklikte lüks başlık, yan aydınlatmalı",
                "2× 180 cm yüksek komodin (dikey tasarım, çekmeceli, aynalı)",
                "1× Hollywood tipi şifonyer (110×96) + makyaj lambalı LED ayna",
                "1× Şifonyer Boy Dolap (45×181)",
                "1× 6 Kapılı 260 cm lüks dolap (aynalı, iç aydınlatma, USB + Type-C)",
                "Tasarım Patentli — %100 MDF",
            ],
            "en": [
                "1× Bed base (160×200)",
                "1× Luxury tall headboard 180 cm with side light column",
                "2× Tall nightstands 180 cm (vertical, drawers, mirrored)",
                "1× Hollywood dresser (110×96) + vanity-lamp LED mirror",
                "1× Tall side cabinet (Şifonyer Boy Dolap) 45×181",
                "1× 6-door luxury wardrobe 260 cm (mirrored, interior light, USB + Type-C)",
                "Patented design — 100% MDF",
            ],
        },
        "icon_bedroom": {
            "ar": [
                "1× سرير مع قاعدة سرير قابلة للرفع (مقاس المرتبة 160×200)",
                "1× رأس سرير مبطّن مع إضاءة LED",
                "2× كومودينة (مع درج)",
                "1× تسريحة (شفونير) + مرآة LED",
                "1× دولاب 4 أبواب عرض 230سم (مع مرآة)",
                "تصميم مسجّل التصميم (Tasarım Patentli) — خامة MDF 100%",
            ],
            "tr": [
                "1× Baza (160×200)",
                "1× LED aydınlatmalı başlık",
                "2× Komodin",
                "1× Şifonyer + LED ayna",
                "1× 4 Kapılı 230 cm Dolap (aynalı)",
                "Tasarım Patentli — %100 MDF",
            ],
            "en": [
                "1× Bed base (160×200)",
                "1× LED headboard",
                "2× Nightstands",
                "1× Dresser + LED mirror",
                "1× 4-door wardrobe 230 cm (mirrored)",
                "Patented design — 100% MDF",
            ],
        },
        "young_bedroom": {
            "ar": [
                "1× سرير مفرد مع قاعدة سرير قابلة للرفع (مقاس المرتبة 90×200)",
                "1× رأس سرير مفرد مبطّن",
                "1× كومودينة (مع درج)",
                "1× تسريحة (شفونير) + مرآة دائرية LED",
                "1× دولاب 4 أبواب عرض 154سم (مع مرآة)",
                "1× مكتب دراسة (120سم) مع مكتبة علوية ذات رفوف",
                "تصميم مسجّل التصميم (Tasarım Patentli) — خامة MDF 100%",
            ],
            "tr": [
                "1× Tek kişilik baza (90×200)",
                "1× Tek kişilik başlık",
                "1× Komodin",
                "1× Şifonyer + LED ayna",
                "1× 4 Kapılı 154 cm Dolap (aynalı)",
                "1× Çalışma masası (120 cm) + üst kitaplık",
                "Tasarım Patentli — %100 MDF",
            ],
            "en": [
                "1× Single bed base (90×200)",
                "1× Single headboard",
                "1× Nightstand",
                "1× Dresser + round LED mirror",
                "1× 4-door wardrobe 154 cm (mirrored)",
                "1× Study desk (120 cm) with upper bookcase shelves",
                "Patented design — 100% MDF",
            ],
        },
        "dining": {
            "ar": [
                "1× طاولة طعام قابلة للتمديد (170سم)",
                "6× كراسي طعام مبطّنة",
                "1× كونسول مع أرجل ذهبية ومرآة دائرية LED",
                "1× طاولة تلفزيون (180سم) مع رف جانبي علوي",
                "تصميم مسجّل التصميم (Tasarım Patentli) — خامة MDF 100%",
            ],
            "tr": [
                "1× Açılır yemek masası (170 cm)",
                "6× Yemek sandalyesi",
                "1× Konsol + LED yuvarlak ayna",
                "1× TV Ünitesi (180 cm) + duvar rafı",
                "Tasarım Patentli — %100 MDF",
            ],
            "en": [
                "1× Extendable dining table (170 cm)",
                "6× Upholstered dining chairs",
                "1× Console + round LED mirror",
                "1× TV Unit (180 cm) + side shelf",
                "Patented design — 100% MDF",
            ],
        },
    }
    return CONTENTS.get(pattern, {}).get(lang, [])


def product_page(p, lang):
    """Generate a single product page."""
    ui = UI[lang]
    code = p["code"]
    code_lower = code.lower()
    name = p[f"name_{lang}"]
    finish = p[f"finish_{lang}"]
    cat = p["cat"]
    cat_name = CATS[cat][lang]

    # Paths
    # Product pages live in /p/ (ar) or /tr/p/ or /en/p/
    img_base = "../img"  # Product pages are always one level deep

    # Image list
    imgs = [f"{img_base}/wood/{p['folder']}/{p['folder']}_{pg}.jpg" for pg in p["pages"]]
    img_urls_abs = [f"https://watadlux.com/img/wood/{p['folder']}/{p['folder']}_{pg}.jpg" for pg in p["pages"]]

    # Canonical
    if lang == "ar":
        canonical = f"https://watadlux.com/p/{code_lower}.html"
    else:
        canonical = f"https://watadlux.com/{lang}/p/{code_lower}.html"

    # Alternates
    alt_ar = f"https://watadlux.com/p/{code_lower}.html"
    alt_tr = f"https://watadlux.com/tr/p/{code_lower}.html"
    alt_en = f"https://watadlux.com/en/p/{code_lower}.html"

    # Localized descriptions
    if lang == "ar":
        back_cat = {"WB": "غرف نوم", "WD": "غرف طعام", "WLB": "غرف نوم فاخرة", "WLD": "غرف طعام فاخرة"}[cat]
        from wood_data import SERIES as _SERIES
        series_key = p.get("series","")
        series_name_ar = _SERIES[series_key]["ar"] if series_key in _SERIES else ""
        back_href = f"../wood.html#{series_key}" if series_key else f"../wood.html#{cat}"
        intro = f'{name} — من كتالوج 2026، تصميم تركي راقٍ. من {series_name_ar} ضمن مجموعة WATAD. مصنوعة في أعرق معامل إسطنبول بأعلى معايير الجودة.'
        if "فاخرة" in name:
            intro += f' تشطيبات لك بانيل ممتازة، تفاصيل راقية، ومقاسات مناسبة للغرف الفسيحة.'
        feats_list = [
            f"السلسلة: {series_name_ar}" if series_name_ar else None,
            f"الفئة: {back_cat}",
            f"اللون / الطلاء: {finish}",
            f"الاسم التركي: {p['name_tr']}",
            ui["designed_in"],
        ]
        feats_list = [x for x in feats_list if x]
        desc_long = f"{intro}"
        back_label = f"← رجوع إلى {back_cat}"
        hero_alt_template = f'{name} {code} – WATAD'
        title = f"{name} ({code}) | WATAD"
        meta_desc = f"{name} — طقم خشبي تركي فاخر من مجموعة WATAD 2026. تصميم {p['name_tr']} بتشطيب {finish}. مصنوع في إسطنبول."
    elif lang == "tr":
        back_cat = {"WB": "Yatak Odaları", "WD": "Yemek Odaları", "WLB": "Lüks Yatak Odaları", "WLD": "Lüks Yemek Odaları"}[cat]
        from wood_data import SERIES as _SERIES
        series_key = p.get("series","")
        series_name_tr = _SERIES[series_key]["tr"] if series_key in _SERIES else ""
        back_href = f"../wood.html#{series_key}" if series_key else f"../wood.html#{cat}"
        intro = f'{name} — 2026 kataloğundan, şık Türk tasarımı. WATAD koleksiyonundan {series_name_tr}. İstanbul\'un seçkin atölyelerinde en yüksek kalite standartlarında üretildi.'
        if "Lüks" in name:
            intro += f' Üstün lak panel kaplamalar, zarif detaylar ve geniş odalar için uygun ölçüler.'
        feats_list = [
            f"Seri: {series_name_tr}" if series_name_tr else None,
            f"Kategori: {back_cat}",
            f"Renk / Kaplama: {finish}",
            f"Türkçe İsim: {p['name_tr']}",
            ui["designed_in"],
        ]
        feats_list = [x for x in feats_list if x]
        back_label = f"← {back_cat}'ye Dön"
        hero_alt_template = f'{name} {code} – WATAD'
        title = f"{name} ({code}) | WATAD"
        meta_desc = f"{name} — WATAD 2026 koleksiyonundan lüks Türk ahşap takım. {p['name_tr']} tasarımı, {finish} kaplama. İstanbul üretimi."
    else:
        back_cat = {"WB": "Bedrooms", "WD": "Dining Rooms", "WLB": "Luxury Bedrooms", "WLD": "Luxury Dining Rooms"}[cat]
        from wood_data import SERIES as _SERIES
        series_key = p.get("series","")
        series_name_en = _SERIES[series_key]["en"] if series_key in _SERIES else ""
        back_href = f"../wood.html#{series_key}" if series_key else f"../wood.html#{cat}"
        intro = f'{name} — from the 2026 catalog, a refined Turkish design. Part of the WATAD collection {series_name_en}. Crafted in Istanbul\'s finest workshops to the highest quality standards.'
        if "Luxury" in name:
            intro += f' Premium lacquer panel finishes, refined detailing, and sizes suited to spacious rooms.'
        feats_list = [
            f"Series: {series_name_en}" if series_name_en else None,
            f"Category: {back_cat}",
            f"Color / Finish: {finish}",
            f"Turkish Name: {p['name_tr']}",
            ui["designed_in"],
        ]
        feats_list = [x for x in feats_list if x]
        back_label = f"← Back to {back_cat}"
        hero_alt_template = f'{name} {code} – WATAD'
        title = f"{name} ({code}) | WATAD"
        meta_desc = f"{name} — luxury Turkish wood set from WATAD 2026 collection. {p['name_tr']} design in {finish} finish. Made in Istanbul."

    # WhatsApp link
    wa_text = f'{ui["wa_hi"]} {code} — {name}'
    wa_href = wa_url(wa_text)
    wa_hi_href = wa_url(ui["wa_hi"])

    # Gallery HTML
    gallery = []
    for i, img in enumerate(imgs, 1):
        alt = f'{name} {code} - {i}'
        gallery.append(f'<figure class="pgal-item"><img src="{img}" alt="{alt}" loading="lazy" width="1600" height="900"></figure>')
    gallery_html = "".join(gallery)

    # Feats HTML
    feats_html = "".join(f'<li>{f}</li>' for f in feats_list)

    # Specs table (dimensions)
    specs = get_specs(code, lang)
    if specs:
        if lang == "ar":
            specs_header = "<tr><th>القطعة</th><th>الأبعاد (العرض × العمق × الارتفاع)</th></tr>"
        elif lang == "tr":
            specs_header = "<tr><th>Parça</th><th>Boyutlar (G × D × Y)</th></tr>"
        else:
            specs_header = "<tr><th>Piece</th><th>Dimensions (W × D × H)</th></tr>"
        specs_rows = "".join(f'<tr><td>{p}</td><td><span dir="ltr">{d}</span></td></tr>' for p, d in specs)
        specs_html = f'<table class="spec-tbl"><thead>{specs_header}</thead><tbody>{specs_rows}</tbody></table>'
    else:
        specs_html = ""

    # Set contents (what the ARGE set actually contains)
    contents_list = get_set_contents(code, lang)
    if contents_list:
        if lang == "ar":
            contents_title = "محتويات الطقم"
        elif lang == "tr":
            contents_title = "Takımın İçeriği"
        else:
            contents_title = "What's in the set"
        contents_items = "".join(f'<li>{item}</li>' for item in contents_list)
        contents_html = f'<h2>{contents_title}</h2><ul class="feats">{contents_items}</ul>'
    else:
        contents_html = ""

    # JSON-LD
    import json
    breadcrumb_items = []
    if lang == "ar":
        breadcrumb_items = [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": "https://watadlux.com/"},
            {"@type": "ListItem", "position": 2, "name": "موبيليا الأخشاب", "item": "https://watadlux.com/wood.html"},
            {"@type": "ListItem", "position": 3, "name": back_cat, "item": f"https://watadlux.com/wood.html#{cat}"},
            {"@type": "ListItem", "position": 4, "name": name, "item": canonical},
        ]
    elif lang == "tr":
        breadcrumb_items = [
            {"@type": "ListItem", "position": 1, "name": "Anasayfa", "item": "https://watadlux.com/tr/"},
            {"@type": "ListItem", "position": 2, "name": "Ahşap Mobilya", "item": "https://watadlux.com/tr/wood.html"},
            {"@type": "ListItem", "position": 3, "name": back_cat, "item": f"https://watadlux.com/tr/wood.html#{cat}"},
            {"@type": "ListItem", "position": 4, "name": name, "item": canonical},
        ]
    else:
        breadcrumb_items = [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://watadlux.com/en/"},
            {"@type": "ListItem", "position": 2, "name": "Wood Furniture", "item": "https://watadlux.com/en/wood.html"},
            {"@type": "ListItem", "position": 3, "name": back_cat, "item": f"https://watadlux.com/en/wood.html#{cat}"},
            {"@type": "ListItem", "position": 4, "name": name, "item": canonical},
        ]

    breadcrumb_json = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": breadcrumb_items}, ensure_ascii=False)

    product_json = json.dumps({
        "@context": "https://schema.org",
        "@type": "Product",
        "name": name,
        "sku": code,
        "image": img_urls_abs,
        "description": intro,
        "brand": {"@type": "Brand", "name": "WATAD"},
        "category": back_cat,
        "offers": {
            "@type": "Offer",
            "priceCurrency": "USD",
            "price": "0",
            "availability": "https://schema.org/InStock",
            "url": canonical,
            "seller": {"@type": "Organization", "name": "WATAD"},
            "priceSpecification": {"@type": "PriceSpecification", "priceCurrency": "USD", "valueAddedTaxIncluded": False}
        }
    }, ensure_ascii=False)

    # Build head
    head = f'''<!DOCTYPE html>
<html lang="{lang}" dir="{'rtl' if lang=='ar' else 'ltr'}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><!-- meta-pixel:start --><script>!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','1678755086978155');fbq('track','PageView');
document.addEventListener('DOMContentLoaded',function(){{
  document.querySelectorAll('a[href*="wa.me/"],a[href*="whatsapp.com/"]').forEach(function(a){{
    a.addEventListener('click',function(){{try{{fbq('track','Contact');fbq('track','Lead');}}catch(e){{}}}});
  }});
  var m=location.pathname.match(/\\/p\\/([a-z0-9-]+)\\.html$/i);
  if(m){{try{{fbq('track','ViewContent',{{content_ids:[m[1].toUpperCase()],content_type:'product'}});}}catch(e){{}}}}
}});</script>
<noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id=1678755086978155&ev=PageView&noscript=1"/></noscript><!-- meta-pixel:end -->
<title>{title}</title>
<meta name="description" content="{meta_desc}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="ar" href="{alt_ar}">
<link rel="alternate" hreflang="tr" href="{alt_tr}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_ar}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="WATAD">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{meta_desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{img_urls_abs[0]}">
<meta property="og:locale" content="{lang}_{'AR' if lang=='ar' else lang.upper()}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0e0e0f">
<link rel="icon" href="../img/favicon.ico" sizes="any">
<link rel="icon" href="../img/brand/watad-icon-256.png" type="image/png" sizes="256x256">
<link rel="apple-touch-icon" href="../img/brand/watad-icon-256.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Urbanist:ital,wght@0,300..800;1,300..600&family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/style.css?v=20261213w9">
<script type="application/ld+json">{breadcrumb_json}</script>
<script type="application/ld+json">{product_json}</script>
<style>
.pdet{{max-width:1200px;margin:0 auto;padding:24px 20px 64px}}
.pdet .back{{display:inline-block;margin-bottom:16px;color:#b8945a;text-decoration:none;font-weight:500}}
.pdet h1{{font-size:28px;margin:8px 0 6px}}
.pdet .pcode{{opacity:.6;font-size:14px;letter-spacing:.5px;margin-bottom:24px;font-family:monospace}}
.pdet .pgal{{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:12px;margin:16px 0}}
.pdet .pgal-item{{margin:0;border-radius:12px;overflow:hidden;background:#f5f1e8}}
.pdet .pgal-item img{{width:100%;height:auto;display:block}}
.pdet h2{{font-size:20px;margin:28px 0 12px}}
.pdet p.intro{{line-height:1.7;font-size:16px;color:#333;white-space:pre-wrap}}
.pdet .feats{{padding-{'right' if lang=='ar' else 'left'}:20px;line-height:1.9}}
.pdet .cta-row{{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}}
.pdet .cta-add{{flex:1;min-width:180px;background:linear-gradient(135deg,#d4a855,#b8945a);color:#1a1510;padding:14px 28px;border-radius:12px;border:0;font:inherit;font-weight:700;font-size:15px;cursor:pointer;box-shadow:0 4px 14px rgba(184,148,90,.3);transition:transform .15s,box-shadow .15s}}
.pdet .cta-add:hover{{transform:translateY(-1px);box-shadow:0 8px 20px rgba(184,148,90,.42)}}
.pdet .cta-add.added{{background:#2e7d32;color:#fff}}
.pdet .cta-wa{{flex:1;min-width:180px;display:inline-flex;align-items:center;justify-content:center;background:#25D366;color:#fff;padding:14px 28px;border-radius:12px;text-decoration:none;font-weight:700;font-size:15px;transition:background .15s}}
.pdet .cta-wa:hover{{background:#1ebe57}}
.pdet .spec-tbl{{width:100%;border-collapse:collapse;margin:12px 0;background:#faf7f0;border-radius:10px;overflow:hidden}}
.pdet .spec-tbl th,.pdet .spec-tbl td{{text-align:start;padding:12px 16px;border-bottom:1px solid #eee;vertical-align:middle}}
.pdet .spec-tbl thead th{{background:#b8945a;color:#fff;font-weight:600;font-size:13px;letter-spacing:.2px}}
.pdet .spec-tbl thead th:first-child{{width:50%}}
.pdet .spec-tbl thead th:last-child{{text-align:end}}
.pdet .spec-tbl tbody td:first-child{{font-weight:600;color:#1a1510;width:50%}}
.pdet .spec-tbl tbody td:last-child{{font-size:14px;color:#3d3a34;text-align:end;white-space:nowrap}}
.pdet .spec-tbl tbody tr:last-child td{{border-bottom:none}}
.pdet .spec-tbl tbody tr:hover{{background:rgba(184,148,90,.06)}}
</style>
</head>'''

    # Header (for product pages, we're in /p/ so path_prefix is "../" and this page isn't 'wood' or 'metal' specifically)
    # Use header_block but for product pages, it expects path_prefix one level up
    header = header_block(lang, "wood", path_prefix="../")

    # Localized add-to-order button label
    if lang == "ar":
        add_label = "أضف للطلب +"
    elif lang == "tr":
        add_label = "Siparişe Ekle +"
    else:
        add_label = "Add to Order +"

    # UI strings for cart system
    if lang == "ar":
        ui_js = '{"photo_n": "صورة", "close": "إغلاق", "wa_hi": "مرحباً وتد، بدي استفسر عن القطعة", "none": "ما في نتائج لهالبحث.", "add": "أضف للطلب", "added": "انضافت", "my_order": "طلبي", "empty_cart": "ما في قطع بطلبك لسا. كبس «أضف للطلب» على أي قطعة.", "qty": "الكمية", "remove": "حذف", "o_note": "ملاحظة (اختياري)", "o_name": "الاسم", "o_city": "المدينة والبلد", "o_send": "إرسال الطلب عبر واتساب", "o_clear": "تفريغ الطلب", "o_head": "طلب جديد من موقع وتد", "ask": "اسأل عن القطعة", "o_need_info": "يرجى كتابة الاسم والبلد قبل الإرسال", "o_dup": "هذا الطلب تم إرساله قبل قليل. عدّل شي قبل الإرسال مرة ثانية.", "o_clear_confirm": "تفريغ السلة بالكامل؟", "o_sending": "جاري الإرسال...", "o_send_fail": "تعذّر إرسال الطلب. حاول مرة أخرى.", "wa": "905314532317", "pol_agree": "بإرسال الطلب أوافق على", "pol_t": "سياسة الإلغاء والاسترجاع", "pol_href": "../policy.html"}'
    elif lang == "tr":
        ui_js = '{"photo_n": "Fotoğraf", "close": "Kapat", "wa_hi": "Merhaba Watad, bu ürün hakkında bilgi almak istiyorum", "none": "Arama sonucu bulunamadı.", "add": "Siparişe Ekle", "added": "Eklendi", "my_order": "Siparişim", "empty_cart": "Sepetinizde henüz ürün yok.", "qty": "Miktar", "remove": "Kaldır", "o_note": "Not (isteğe bağlı)", "o_name": "Ad Soyad", "o_city": "Şehir ve Ülke", "o_send": "WhatsApp ile Sipariş Gönder", "o_clear": "Sepeti Temizle", "o_head": "Watad Sitesinden Yeni Sipariş", "ask": "Ürün Hakkında Soru Sor", "o_need_info": "Göndermeden önce ad ve ülke bilgisini doldurun", "o_dup": "Bu sipariş az önce gönderildi.", "o_clear_confirm": "Sepeti tamamen temizlemek istiyor musunuz?", "o_sending": "Gönderiliyor...", "o_send_fail": "Sipariş gönderilemedi.", "wa": "905314532317", "pol_agree": "Sipariş göndererek kabul ediyorum", "pol_t": "İptal ve İade Politikası", "pol_href": "../policy.html"}'
    else:
        ui_js = '{"photo_n": "Photo", "close": "Close", "wa_hi": "Hi Watad, I\'d like to inquire about this item", "none": "No results.", "add": "Add to Order", "added": "Added", "my_order": "My Order", "empty_cart": "Your cart is empty.", "qty": "Qty", "remove": "Remove", "o_note": "Note (optional)", "o_name": "Name", "o_city": "City and Country", "o_send": "Send Order via WhatsApp", "o_clear": "Clear Cart", "o_head": "New Order from Watad Site", "ask": "Ask about this product", "o_need_info": "Please enter your name and country before sending", "o_dup": "This order was sent moments ago.", "o_clear_confirm": "Clear the entire cart?", "o_sending": "Sending...", "o_send_fail": "Failed to send order.", "wa": "905314532317", "pol_agree": "By sending, I agree to the", "pol_t": "Cancellation & Return Policy", "pol_href": "../policy.html"}'

    # Product data for cart (minimal)
    import json
    p_data = [{
        "code": code,
        "cat": back_cat,
        "name": name,
        "set": "",
        "frame": False,
        "tops": [],
        "fabric": False,
        "surfaces": [],
        "img_descs": [],
        "imgs": imgs,
        "specs": [],
        "desc": {"intro": intro, "feats": feats_list},
        "variants": None,
    }]
    p_json = json.dumps(p_data, ensure_ascii=False)

    body = f'''<main>
<section class="pdet">
<a class="back" href="{back_href}">{back_label}</a>
<h1>{name}</h1>
<div class="pcode" dir="ltr">{code}</div>
<div class="pgal">{gallery_html}</div>
<h2>{ui["description"]}</h2>
<p class="intro">{intro}</p>
{contents_html}
{f'<h2>{ui["spec_table"]}</h2>{specs_html}' if specs_html else ''}
<ul class="feats">{feats_html}</ul>
<div class="cta-row">
<button class="cta-add" type="button" data-addopts="{code}">{add_label}</button>
<a class="cta-wa" href="{wa_href}">{ui["whatsapp_inquire"]}</a>
</div>
</section>
</main>
{footer_block(lang, path_prefix="../")}
<dialog id="pd" class="pd"></dialog>
<button id="cartbtn" class="cartbtn" type="button" aria-label="سلة المشتريات"><svg class="ct-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 002 1.61h9.72a2 2 0 002-1.61L23 6H6"/></svg><span class="ct"></span><b id="cartn">0</b></button>
<dialog id="cart" class="cart"></dialog>
<script>
window.UI={ui_js};
window.P={p_json};
document.addEventListener('DOMContentLoaded',function(){{
  // Burger menu
  var burger=document.querySelector('.burger');
  var nav=document.getElementById('nav');
  if(burger&&nav){{
    burger.addEventListener('click',function(){{
      var isOpen=nav.classList.toggle('open');
      burger.setAttribute('aria-expanded',isOpen);
    }});
  }}
  // Dropdown triggers
  document.querySelectorAll('.nav-ddwrap').forEach(function(wrap){{
    var trigger=wrap.querySelector('.dropdown-trigger');
    if(!trigger) return;
    trigger.addEventListener('click',function(e){{
      if(window.innerWidth<900){{
        e.preventDefault();
        wrap.classList.toggle('open');
      }}
    }});
  }});
  // Add-to-order button feedback
  document.querySelector('.cta-add')?.addEventListener('click',function(){{
    var btn=this;
    var original=btn.textContent;
    btn.textContent=(window.UI&&window.UI.added?window.UI.added:'Added')+' ✓';
    btn.classList.add('added');
    setTimeout(function(){{btn.textContent=original;btn.classList.remove('added');}},1400);
  }});
}});
</script>
<script src="../assets/app.js?v=20261211w3" defer></script>
</body>
</html>'''

    return head + "\n" + header + body


def main():
    count = 0
    for p in PRODUCTS:
        for lang in ["ar", "tr", "en"]:
            html = product_page(p, lang)
            if lang == "ar":
                path = ROOT / "p" / f"{p['code'].lower()}.html"
            else:
                path = ROOT / lang / "p" / f"{p['code'].lower()}.html"
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(html)
            count += 1
    print(f"✅ {count} product pages generated ({len(PRODUCTS)} products × 3 languages)")


if __name__ == "__main__":
    main()
