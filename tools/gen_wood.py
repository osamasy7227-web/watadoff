# -*- coding: utf-8 -*-
"""Generate wood.html + individual product pages in AR/TR/EN."""
import os, sys, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from wood_data import PRODUCTS, CATS, UI, WHATSAPP

ROOT = Path(__file__).parent.parent
WA_LINK_BASE = f"https://wa.me/{WHATSAPP}"


def wa_url(text):
    return f"{WA_LINK_BASE}?text={urllib.parse.quote(text)}"


# ============================================================
# Shared head + header + footer for wood.html (list page)
# ============================================================

def common_head(lang, canonical_path, title, desc):
    """Head block with meta pixel, GTM, styles."""
    assets_base = "../assets" if lang != "ar" else "assets"
    img_base = "../img" if lang != "ar" else "img"
    return f'''<!DOCTYPE html>
<html lang="{lang}" dir="{'rtl' if lang=='ar' else 'ltr'}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><!-- meta-pixel:start --><script>!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','1678755086978155');fbq('track','PageView');
document.addEventListener('DOMContentLoaded',function(){{
  document.querySelectorAll('a[href*="wa.me/"],a[href*="whatsapp.com/"]').forEach(function(a){{
    a.addEventListener('click',function(){{try{{fbq('track','Contact');fbq('track','Lead');}}catch(e){{}}}});
  }});
  document.addEventListener('click',function(e){{
    var t=e.target.closest('[data-addopts],[data-add],.add-btn');
    if(t){{try{{fbq('track','AddToCart');}}catch(err){{}}}}
  }});
}});</script>
<noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id=1678755086978155&ev=PageView&noscript=1"/></noscript><!-- meta-pixel:end -->
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://watadlux.com{canonical_path}">
<link rel="alternate" hreflang="ar" href="https://watadlux.com/wood.html">
<link rel="alternate" hreflang="tr" href="https://watadlux.com/tr/wood.html">
<link rel="alternate" hreflang="en" href="https://watadlux.com/en/wood.html">
<link rel="alternate" hreflang="x-default" href="https://watadlux.com/wood.html">
<meta property="og:type" content="website">
<meta property="og:site_name" content="WATAD">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://watadlux.com{canonical_path}">
<meta property="og:image" content="https://watadlux.com/img/og.jpg">
<meta property="og:locale" content="{lang}_{'AR' if lang=='ar' else lang.upper()}">
<meta name="theme-color" content="#0e0e0f">
<link rel="icon" href="{img_base}/favicon.ico" sizes="any">
<link rel="icon" href="{img_base}/brand/watad-icon-256.png" type="image/png" sizes="256x256">
<link rel="apple-touch-icon" href="{img_base}/brand/watad-icon-256.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Urbanist:ital,wght@0,300..800;1,300..600&family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{assets_base}/style.css?v=20261214a1">
</head>'''


def header_block(lang, cur_page, path_prefix=""):
    """Site header with new nav structure.
    cur_page: 'wood' | 'metal' | 'home' | 'about' | 'contact' | 'blog'
    path_prefix: '' for AR root, '../' for TR/EN
    """
    ui = UI[lang]
    # URL paths
    home_url = f"{path_prefix}index.html"
    wood_url = f"{path_prefix}wood.html"
    metal_url = f"{path_prefix}collections.html"
    pkg_url = f"{path_prefix}packages.html"
    blog_url = f"{path_prefix}blog/index.html"
    about_url = f"{path_prefix}about.html"
    contact_url = f"{path_prefix}contact.html"

    # Logo path
    img_base = "../img" if lang != "ar" or path_prefix else "img"
    if lang == "ar" and not path_prefix:
        img_base = "img"
    elif lang == "ar" and path_prefix:
        img_base = "../img"
    else:
        img_base = "../img" if path_prefix else "../img"

    # Simpler logic
    if path_prefix == "":
        # At root or nested same-lang
        img_base = "img" if lang == "ar" else "../img"
    else:
        img_base = "../img"

    # Metal section sub-items (iron categories)
    if lang == "ar":
        metal_subs = [
            ("طاولات طعام", "c/dining-tables.html"),
            ("طاولات وسط وجانبية", "c/coffee-side-tables.html"),
            ("كونسول ومرايا", "c/consoles.html"),
            ("أطقم جلوس", "c/seating-sets.html"),
            ("كراسي", "c/chairs.html"),
            ("مرايا", "c/mirrors.html"),
            ("ساعات", "c/clocks.html"),
            ("إضاءة", "c/lighting.html"),
            ("مكتبات ورفوف", "c/shelves.html"),
            ("إكسسوارات وديكور", "c/decor.html"),
            ("طاولات شاشة", "c/tv-units.html"),
            ("مراجيح", "c/swings.html"),
            ("عربات تقديم", "c/trolleys.html"),
        ]
        wood_subs = [
            ("سلسلة الطبيعة", "wood.html#DOGA"),
            ("سلسلة لوكس بريميوم", "wood.html#LUXURY_PREMIUM"),
            ("سلسلة Grand", "wood.html#GRAND"),
            ("سلسلة Deluxe", "wood.html#DELUXE"),
            ("سلسلة Luxury", "wood.html#LUXURY"),
            ("سلسلة Icon", "wood.html#ICON"),
            ("سلسلة Young — غرف شباب", "wood.html#YOUNG"),
        ]
    elif lang == "tr":
        metal_subs = [
            ("Yemek Masaları", "c/dining-tables.html"),
            ("Orta Sehpalar", "c/coffee-side-tables.html"),
            ("Konsol & Ayna", "c/consoles.html"),
            ("Oturma Grupları", "c/seating-sets.html"),
            ("Sandalyeler", "c/chairs.html"),
            ("Aynalar", "c/mirrors.html"),
            ("Saatler", "c/clocks.html"),
            ("Aydınlatma", "c/lighting.html"),
            ("Raf & Kitaplık", "c/shelves.html"),
            ("Aksesuar & Dekor", "c/decor.html"),
            ("TV Üniteleri", "c/tv-units.html"),
            ("Salıncaklar", "c/swings.html"),
            ("Servis Arabaları", "c/trolleys.html"),
        ]
        wood_subs = [
            ("Doğa Serisi", "wood.html#DOGA"),
            ("Luxury Premium Serisi", "wood.html#LUXURY_PREMIUM"),
            ("Grand Serisi", "wood.html#GRAND"),
            ("Deluxe Serisi", "wood.html#DELUXE"),
            ("Luxury Serisi", "wood.html#LUXURY"),
            ("Icon Serisi", "wood.html#ICON"),
            ("Young Serisi - Genç Odaları", "wood.html#YOUNG"),
        ]
    else:  # en
        metal_subs = [
            ("Dining Tables", "c/dining-tables.html"),
            ("Coffee & Side Tables", "c/coffee-side-tables.html"),
            ("Consoles & Mirrors", "c/consoles.html"),
            ("Seating Sets", "c/seating-sets.html"),
            ("Chairs", "c/chairs.html"),
            ("Mirrors", "c/mirrors.html"),
            ("Clocks", "c/clocks.html"),
            ("Lighting", "c/lighting.html"),
            ("Shelves & Bookcases", "c/shelves.html"),
            ("Decor & Accessories", "c/decor.html"),
            ("TV Units", "c/tv-units.html"),
            ("Swings", "c/swings.html"),
            ("Service Trolleys", "c/trolleys.html"),
        ]
        wood_subs = [
            ("Doga Series", "wood.html#DOGA"),
            ("Luxury Premium Series", "wood.html#LUXURY_PREMIUM"),
            ("Grand Series", "wood.html#GRAND"),
            ("Deluxe Series", "wood.html#DELUXE"),
            ("Luxury Series", "wood.html#LUXURY"),
            ("Icon Series", "wood.html#ICON"),
            ("Young Series - Youth Rooms", "wood.html#YOUNG"),
        ]

    # SVG icon templates (mobile-only; hidden on desktop)
    ICO_HOME = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-8 9 8M5 10v10h4v-6h6v6h4V10"/></svg>'
    ICO_METAL = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12v5h18v-5M5 12V8a2 2 0 012-2h10a2 2 0 012 2v4M5 17v2M19 17v2"/></svg>'
    ICO_WOOD = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 20v-8h18v8M3 15h18M7 12V8h5v4M3 12V5M21 12V5"/></svg>'
    ICO_PKG = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h18v12H3zM3 8l2-4h14l2 4M12 8v12M8 4l4 4 4-4"/></svg>'
    ICO_BLOG = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16v16H4zM8 9h8M8 13h8M8 17h5"/></svg>'
    ICO_ABOUT = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8h.01M11 12h1v5h1"/></svg>'
    ICO_CONTACT = '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3.1a2 2 0 01-2.2 2 19.8 19.8 0 01-8.7-3.1 19.5 19.5 0 01-6-6A20 20 0 012 4.2 2 2 0 014 2h3a2 2 0 012 1.7c.1 1 .4 2 .8 3a2 2 0 01-.5 2L8 10.1a16 16 0 006 6l1.4-1.4a2 2 0 012-.5c1 .4 2 .7 3 .8A2 2 0 0122 17z"/></svg>'

    # Generic SVG for sub-items (small chevron-like decoration)
    ICO_DOT = '<svg class="dcat-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/></svg>'

    # Mobile back button label per lang
    back_lbl = {"ar": "رجوع", "tr": "Geri Dön", "en": "Back"}[lang]
    metal_title = ui["metal"]
    wood_title = ui["wood"]

    # Build dropdown items HTML (with mobile back button + title at the top, hidden on desktop)
    metal_items_html = ''.join(f'<a class="dcat" href="{path_prefix}{u}">{ICO_DOT}<span>{name}</span><span class="arr">←</span></a>'
                               for name, u in metal_subs)
    wood_items_html = ''.join(f'<a class="dcat" href="{path_prefix}{u}">{ICO_DOT}<span>{name}</span><span class="arr">←</span></a>'
                              for name, u in wood_subs)
    metal_items = f'<button class="nav-dd-mback" type="button" data-mback>{back_lbl}</button><div class="nav-dd-mtitle">{metal_title}</div>{metal_items_html}'
    wood_items = f'<button class="nav-dd-mback" type="button" data-mback>{back_lbl}</button><div class="nav-dd-mtitle">{wood_title}</div>{wood_items_html}'

    # Current item highlight
    metal_curr = ' aria-current="page"' if cur_page == 'metal' else ''
    wood_curr = ' aria-current="page"' if cur_page == 'wood' else ''
    home_curr = ' aria-current="page"' if cur_page == 'home' else ''
    blog_curr = ' aria-current="page"' if cur_page == 'blog' else ''
    about_curr = ' aria-current="page"' if cur_page == 'about' else ''
    contact_curr = ' aria-current="page"' if cur_page == 'contact' else ''

    # WhatsApp quick link
    wa_hi = wa_url(ui["wa_hi"])
    wa_quote = wa_url(f"{ui['wa_hi']} - {ui['quote']}")

    # Lang switcher URLs (point to the equivalent page in other langs)
    if cur_page == 'wood':
        lang_ar = f"{path_prefix}wood.html" if lang != 'ar' else "wood.html"
        lang_tr = "../tr/wood.html" if lang == 'ar' else (f"{path_prefix.replace('../','../tr/')}wood.html" if path_prefix else "wood.html")
        lang_en = "../en/wood.html" if lang == 'ar' else "wood.html"
    else:
        lang_ar = home_url
        lang_tr = home_url
        lang_en = home_url

    # For wood.html list page we can do direct lang switch
    if lang == 'ar':
        lang_links = '<a href="wood.html" lang="ar" aria-current=true>AR</a><a href="tr/wood.html" lang="tr">TR</a><a href="en/wood.html" lang="en">EN</a>'
    elif lang == 'tr':
        lang_links = '<a href="../wood.html" lang="ar">AR</a><a href="../tr/wood.html" lang="tr" aria-current=true>TR</a><a href="../en/wood.html" lang="en">EN</a>'
    else:
        lang_links = '<a href="../wood.html" lang="ar">AR</a><a href="../tr/wood.html" lang="tr">TR</a><a href="../en/wood.html" lang="en" aria-current=true>EN</a>'

    return f'''<body><header class="top"><div class="wrap bar">
<a class="logo" href="{home_url}" aria-label="WATAD"><img src="{img_base}/brand/watad-logo.webp" alt="WATAD — وتد" class="logo-img"></a>
<nav class="nav" id="nav">
<a href="{home_url}"{home_curr}>{ICO_HOME}{ui["home"]}</a>
<div class="nav-ddwrap"><a class="dropdown-trigger" href="{metal_url}"{metal_curr} aria-haspopup="true">{ICO_METAL}{ui["metal"]}<span class="caret">▾</span></a>
<div class="nav-dd"><div class="nav-dd-inner">
<div class="nav-dd-grid">{metal_items}</div>
</div></div></div>
<div class="nav-ddwrap"><a class="dropdown-trigger" href="{wood_url}"{wood_curr} aria-haspopup="true">{ICO_WOOD}{ui["wood"]}<span class="caret">▾</span></a>
<div class="nav-dd"><div class="nav-dd-inner">
<div class="nav-dd-grid">{wood_items}</div>
</div></div></div>
<a href="{pkg_url}">{ICO_PKG}{ui["packages"]}</a>
<a href="{blog_url}"{blog_curr}>{ICO_BLOG}{ui["blog"]}</a>
<a href="{about_url}"{about_curr}>{ICO_ABOUT}{ui["about"]}</a>
<a href="{contact_url}"{contact_curr}>{ICO_CONTACT}{ui["contact"]}</a>
</nav>
<div class="tools"><a class="qbtn" href="{wa_quote}">{ui["quote"]}</a>
<div class="langs">{lang_links}</div>
<a class="wa-btn" href="{wa_hi}" aria-label="WhatsApp"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.3-.4.8-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.4.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.1-1.2l-.5-.2Z"/></svg></a>
<button class="burger" aria-label="menu" aria-controls="nav" aria-expanded="false"><span></span><span></span><span></span></button></div>
</div></header>'''


def footer_block(lang, path_prefix=""):
    ui = UI[lang]
    img_base = "img" if lang == "ar" and not path_prefix else "../img"
    wa_hi = wa_url(ui["wa_hi"])
    policy = f"{path_prefix}policy.html"
    collections = f"{path_prefix}collections.html"
    wood = f"{path_prefix}wood.html"
    index = f"{path_prefix}index.html"
    if lang == "ar":
        return f'''<footer class="foot"><div class="wrap fgrid">
<div><a class="logo" href="{index}"><img src="{img_base}/brand/watad-logo.webp" alt="WATAD — وتد" class="logo-img"></a><p>أثاث فاخر من إسطنبول — حديد وأخشاب.</p></div>
<div><h3>مجموعاتنا</h3><div class="flinks"><a href="{collections}">{ui["metal"]}</a><a href="{wood}">{ui["wood"]}</a></div></div>
<div><h3>سياساتنا</h3><div class="flinks one"><a href="{policy}">سياسة الإلغاء والاسترجاع</a></div></div>
<div><h3>تواصل</h3><p dir="ltr" class="ph"><a href="{wa_hi}">+90 531 453 23 17</a></p><p>إسطنبول، تركيا</p></div>
</div><div class="wrap small">© 2026 WATAD · جميع الحقوق محفوظة</div></footer>'''
    elif lang == "tr":
        return f'''<footer class="foot"><div class="wrap fgrid">
<div><a class="logo" href="{index}"><img src="{img_base}/brand/watad-logo.webp" alt="WATAD — وتد" class="logo-img"></a><p>İstanbul'dan lüks mobilya — metal ve ahşap.</p></div>
<div><h3>Koleksiyonlarımız</h3><div class="flinks"><a href="{collections}">{ui["metal"]}</a><a href="{wood}">{ui["wood"]}</a></div></div>
<div><h3>Politikalarımız</h3><div class="flinks one"><a href="{policy}">İptal ve İade Politikası</a></div></div>
<div><h3>İletişim</h3><p dir="ltr" class="ph"><a href="{wa_hi}">+90 531 453 23 17</a></p><p>İstanbul, Türkiye</p></div>
</div><div class="wrap small">© 2026 WATAD · Tüm hakları saklıdır</div></footer>'''
    else:
        return f'''<footer class="foot"><div class="wrap fgrid">
<div><a class="logo" href="{index}"><img src="{img_base}/brand/watad-logo.webp" alt="WATAD — وتد" class="logo-img"></a><p>Luxury furniture from Istanbul — metal and wood.</p></div>
<div><h3>Our Collections</h3><div class="flinks"><a href="{collections}">{ui["metal"]}</a><a href="{wood}">{ui["wood"]}</a></div></div>
<div><h3>Our Policies</h3><div class="flinks one"><a href="{policy}">Cancellation & Return Policy</a></div></div>
<div><h3>Contact</h3><p dir="ltr" class="ph"><a href="{wa_hi}">+90 531 453 23 17</a></p><p>Istanbul, Turkey</p></div>
</div><div class="wrap small">© 2026 WATAD · All rights reserved</div></footer>'''


def product_card(p, lang, path_prefix=""):
    """Render a product card for the wood.html listing."""
    ui = UI[lang]
    code = p["code"]
    name = p[f"name_{lang}"]
    cat = p["cat"]
    cat_name = CATS[cat][lang]
    img_base = "img" if lang == "ar" and not path_prefix else "../img"

    # First image = hero, second = alt (hover)
    first_img = f"{img_base}/wood/{p['folder']}/{p['folder']}_{p['pages'][0]}.jpg"
    second_img = f"{img_base}/wood/{p['folder']}/{p['folder']}_{p['pages'][-1]}.jpg"

    # Product page link
    code_lower = code.lower()
    pd_url = f"{path_prefix}p/{code_lower}.html"

    # ARIA labels
    aria_add = f'{ui["add_order"]} {code}'
    aria_details = f'{ui["details"]} {code}'
    alt_text = f'{name} {code} – WATAD'

    series = p.get("series","")
    return f'''<article class="card" data-reveal data-cat="{cat}" data-series="{series}" data-code="{code}">
<span class="code-badge" dir="ltr">{code}</span>
<button class="add-btn" type="button" data-addopts="{code}" aria-label="{aria_add}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="2.5" fill="none" stroke-linecap="round"/></svg></button>
<a class="pic" href="{pd_url}" aria-label="{aria_details}"><img src="{first_img}" alt="{alt_text}" loading="lazy" width="600" height="750"><img class="alt" src="{second_img}" alt="" loading="lazy" aria-hidden="true"></a>
<div class="meta"><h3>{name}</h3><p class="ccat">{cat_name}</p></div>
</article>'''


def generate_wood_page(lang):
    """Generate wood.html for the given language."""
    ui = UI[lang]
    path_prefix = "" if lang == "ar" else "../"
    canonical = "/wood.html" if lang == "ar" else f"/{lang}/wood.html"

    title = ui["title"]
    desc = ui["lead"]

    # Head
    head = common_head(lang, canonical, title, desc)

    # Header
    header = header_block(lang, "wood", path_prefix="")  # Use relative paths for list pages

    # Filter chips: الكل + 7 series (DOGA, LUXURY_PREMIUM, GRAND, DELUXE, LUXURY, ICON, YOUNG)
    from wood_data import SERIES, SERIES_ORDER
    chips = [f'<button class="chip on" data-f="">{ui["all"]}</button>']
    for skey in SERIES_ORDER:
        chips.append(f'<button class="chip" data-f="{skey}">{SERIES[skey][lang]}</button>')
    chips_html = "".join(chips)

    # Product cards
    cards = []
    for p in PRODUCTS:
        cards.append(product_card(p, lang, path_prefix=""))
    cards_html = "\n\n".join(cards)

    # Footer
    footer = footer_block(lang, path_prefix="")

    # Build JS product data (window.P array for cart/popup)
    # Build minimal product data for the cart system
    p_data = []
    for p in PRODUCTS:
        imgs = [f"img/wood/{p['folder']}/{p['folder']}_{pg}.jpg" if lang == "ar" else f"../img/wood/{p['folder']}/{p['folder']}_{pg}.jpg"
                for pg in p["pages"]]
        p_data.append({
            "code": p["code"],
            "cat": CATS[p["cat"]][lang],
            "name": p[f"name_{lang}"],
            "imgs": imgs,
            "finish": p[f"finish_{lang}"],
        })

    # UI localized strings for the cart
    if lang == "ar":
        ui_js = '{"photo_n": "صورة", "pick_photo": "كبس على الصورة باللون اللي بدك ياه", "close": "إغلاق", "wa_hi": "مرحباً وتد، بدي استفسر عن القطعة", "none": "ما في نتائج لهالبحث.", "add": "أضف للطلب", "added": "انضافت", "my_order": "طلبي", "empty_cart": "ما في قطع بطلبك لسا. كبس «أضف للطلب» على أي قطعة.", "qty": "الكمية", "remove": "حذف", "o_note": "ملاحظة (اختياري)", "o_name": "الاسم", "o_city": "المدينة والبلد", "o_send": "إرسال الطلب عبر واتساب", "o_clear": "تفريغ الطلب", "o_head": "طلب جديد من موقع وتد", "ask": "اسأل عن القطعة", "o_need_info": "يرجى كتابة الاسم والبلد قبل الإرسال", "o_dup": "هذا الطلب تم إرساله قبل قليل. عدّل شي قبل الإرسال مرة ثانية.", "o_clear_confirm": "تفريغ السلة بالكامل؟", "o_sending": "جاري الإرسال...", "o_send_fail": "تعذّر إرسال الطلب. حاول مرة أخرى.", "wa": "905314532317", "pol_agree": "بإرسال الطلب أوافق على", "pol_t": "سياسة الإلغاء والاسترجاع", "pol_href": "policy.html"}'
    elif lang == "tr":
        ui_js = '{"photo_n": "Fotoğraf", "pick_photo": "İstediğiniz renkteki fotoğrafa tıklayın", "close": "Kapat", "wa_hi": "Merhaba Watad, bu ürün hakkında bilgi almak istiyorum", "none": "Arama sonucu bulunamadı.", "add": "Siparişe Ekle", "added": "Eklendi", "my_order": "Siparişim", "empty_cart": "Sepetinizde henüz ürün yok. Herhangi bir ürünün «Siparişe Ekle» butonuna tıklayın.", "qty": "Miktar", "remove": "Kaldır", "o_note": "Not (isteğe bağlı)", "o_name": "Ad Soyad", "o_city": "Şehir ve Ülke", "o_send": "WhatsApp ile Sipariş Gönder", "o_clear": "Sepeti Temizle", "o_head": "Watad Sitesinden Yeni Sipariş", "ask": "Ürün Hakkında Soru Sor", "o_need_info": "Göndermeden önce ad ve ülke bilgisini doldurun", "o_dup": "Bu sipariş az önce gönderildi. Tekrar göndermeden önce bir şeyler değiştirin.", "o_clear_confirm": "Sepeti tamamen temizlemek istiyor musunuz?", "o_sending": "Gönderiliyor...", "o_send_fail": "Sipariş gönderilemedi. Tekrar deneyin.", "wa": "905314532317", "pol_agree": "Sipariş göndererek kabul ediyorum", "pol_t": "İptal ve İade Politikası", "pol_href": "../policy.html"}'
    else:
        ui_js = '{"photo_n": "Photo", "pick_photo": "Click on the color variant photo you want", "close": "Close", "wa_hi": "Hi Watad, I\'d like to inquire about this item", "none": "No results for this search.", "add": "Add to Order", "added": "Added", "my_order": "My Order", "empty_cart": "Your cart is empty. Click «Add to Order» on any product.", "qty": "Qty", "remove": "Remove", "o_note": "Note (optional)", "o_name": "Name", "o_city": "City and Country", "o_send": "Send Order via WhatsApp", "o_clear": "Clear Cart", "o_head": "New Order from Watad Site", "ask": "Ask about this product", "o_need_info": "Please enter your name and country before sending", "o_dup": "This order was sent moments ago. Modify before resending.", "o_clear_confirm": "Clear the entire cart?", "o_sending": "Sending...", "o_send_fail": "Failed to send order. Try again.", "wa": "905314532317", "pol_agree": "By sending, I agree to the", "pol_t": "Cancellation & Return Policy", "pol_href": "../policy.html"}'

    import json
    p_json = json.dumps(p_data, ensure_ascii=False)

    body = f'''
<main>
<section class="phead"><div class="wrap">
<h1>{ui["h1"]}</h1>
<p class="lead">{ui["lead"]}</p>
<div class="filters"><div class="chips" role="group">{chips_html}</div><input class="q" type="search" placeholder="{ui["search_ph"]}" aria-label="{ui["search_aria"]}" dir="ltr"></div>
</div></section>

<section class="band light"><div class="wrap"><div class="grid" id="all">

{cards_html}

</div><p class="empty" hidden>{ui["empty"]}</p></div></section>
</main>
{footer}
<dialog id="pd" class="pd"></dialog>
<button id="cartbtn" class="cartbtn" type="button" hidden><span class="ct"></span> <b id="cartn">0</b></button>
<dialog id="cart" class="cart"></dialog>
<script>window.UI={ui_js};
window.P={p_json};
// Hash-based filter (series: #DOGA, #GRAND, #DELUXE, #LUXURY, #ICON, #YOUNG, #LUXURY_PREMIUM)
(function(){{
  function applyHash(){{
    var h=location.hash.replace('#','').toUpperCase();
    if(!h) return;
    var btn=document.querySelector('.chip[data-f="'+h+'"]');
    if(btn){{
      document.querySelectorAll('.chip').forEach(function(c){{c.classList.remove('on');}});
      btn.classList.add('on');
      document.querySelectorAll('.card').forEach(function(c){{
        c.style.display=(c.dataset.series===h)?'':'none';
      }});
    }}
  }}
  window.addEventListener('hashchange',applyHash);
  document.addEventListener('DOMContentLoaded',applyHash);
}})();
// Chip filter (by series)
document.addEventListener('click',function(e){{
  var chip=e.target.closest('.chip');
  if(!chip) return;
  var f=chip.dataset.f||'';
  document.querySelectorAll('.chip').forEach(function(c){{c.classList.remove('on');}});
  chip.classList.add('on');
  var any=false;
  document.querySelectorAll('.card').forEach(function(c){{
    var show=(!f)||(c.dataset.series===f);
    c.style.display=show?'':'none';
    if(show) any=true;
  }});
  var emp=document.querySelector('.empty');
  if(emp) emp.hidden=any;
  if(f){{history.replaceState(null,'','#'+f);}}
  else{{history.replaceState(null,'',location.pathname);}}
}});
// Search by code
document.addEventListener('input',function(e){{
  if(!e.target.classList.contains('q')) return;
  var q=e.target.value.trim().toUpperCase();
  var any=false;
  document.querySelectorAll('.card').forEach(function(c){{
    var show=!q||(c.dataset.code.indexOf(q)!==-1);
    c.style.display=show?'':'none';
    if(show) any=true;
  }});
  var emp=document.querySelector('.empty');
  if(emp) emp.hidden=any;
}});
// data-reveal observer
(function(){{
  var io=new IntersectionObserver(function(entries){{
    entries.forEach(function(e){{
      if(e.isIntersecting){{e.target.classList.add('in');io.unobserve(e.target);}}
    }});
  }},{{rootMargin:'50px'}});
  document.querySelectorAll('[data-reveal]').forEach(function(el){{io.observe(el);}});
}})();
</script>
<script src="{"assets" if lang == "ar" else "../assets"}/app.js?v=20261214a1" defer></script>
</body>
</html>'''

    return head + "\n" + header + body


def write_file(path, content):
    """Write a file, creating parent dirs if needed."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✓ {os.path.relpath(path, ROOT)}")


def main():
    # Generate wood.html for each language
    for lang in ["ar", "tr", "en"]:
        html = generate_wood_page(lang)
        if lang == "ar":
            path = ROOT / "wood.html"
        else:
            path = ROOT / lang / "wood.html"
        write_file(str(path), html)

    print(f"\n✅ wood.html generated for 3 languages ({len(PRODUCTS)} products)")


if __name__ == "__main__":
    main()
