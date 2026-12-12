#!/usr/bin/env python3
"""Add sale prices (EUR) to every product page, card, popup, and JSON-LD.

Rules:
  - Fixed product: show single EUR price
  - Flexible (WDT, WCN, WTB1-3): show "يبدأ من €X" + breakdown
  - Add CSS for price badge
  - Update JSON-LD "price": "0" → actual price
  - Update window.P items to include {priceEur, priceSubEur: {big, small, chair}}
"""
import json
import re
from pathlib import Path

ROOT = Path('/home/claude/watadoff')
PRICES = json.loads((ROOT / 'tools' / 'sale_prices.json').read_text(encoding='utf-8'))

# Translation for "starting from" / "set" / etc
LBL = {
    'ar': {
        'from':     'يبدأ من',
        'set_full': 'الطقم الكامل',
        'big':      {'WDT': 'الطاولة لحالها', 'WCN': 'الكونسول لحاله', 'WTB1-3': 'طاولة الوسط لحالها'},
        'small':    {'WCN': 'المرآة لحالها', 'WTB1-3': 'الـ3 جانبيات'},
        'chair':    'الكرسي الواحد',
        'excl':     'التغليف الاحترافي شامل · الشحن حسب الدولة',
    },
    'tr': {
        'from':     'Başlangıç',
        'set_full': 'Komple Set',
        'big':      {'WDT': 'Sadece masa', 'WCN': 'Sadece konsol', 'WTB1-3': 'Sadece orta sehpa'},
        'small':    {'WCN': 'Sadece ayna', 'WTB1-3': '3 yan sehpa'},
        'chair':    'Tek sandalye',
        'excl':     'Profesyonel ambalaj dahil · Nakliye ülkeye göre',
    },
    'en': {
        'from':     'From',
        'set_full': 'Full set',
        'big':      {'WDT': 'Table only', 'WCN': 'Console only', 'WTB1-3': 'Center table only'},
        'small':    {'WCN': 'Mirror only', 'WTB1-3': '3 side tables'},
        'chair':    'One chair',
        'excl':     'Professional packaging included · Shipping per country',
    },
}

# CSS block to inject (idempotent)
PRICE_CSS = """
.pdet .price-box{background:linear-gradient(135deg,#b8945a,#d4a855);color:#fff;padding:18px 22px;border-radius:14px;margin:18px 0 24px;box-shadow:0 4px 16px rgba(184,148,90,.25)}
.pdet .price-box .main{font-size:32px;font-weight:700;letter-spacing:.3px;line-height:1.1}
.pdet .price-box .from{font-size:14px;opacity:.88;font-weight:500;margin-bottom:2px}
.pdet .price-box .excl{font-size:12.5px;opacity:.9;margin-top:10px;font-weight:400}
.pdet .price-box .pieces{margin-top:12px;padding-top:12px;border-top:1px solid rgba(255,255,255,.3);font-size:14px;line-height:1.85}
.pdet .price-box .pieces strong{font-weight:700}
.card .cprice{display:block;margin-top:6px;color:#b8945a;font-weight:700;font-size:15px;letter-spacing:.2px}
"""


def price_block_html(price_data, lang):
    """Build <div class="price-box"> for one product."""
    L = LBL[lang]
    code = price_data['code']
    is_flex = price_data['type'] == 'مرن'
    total = price_data.get('sale_total_eur')
    big = price_data.get('sale_big_eur')
    small = price_data.get('sale_small_eur')
    chair = price_data.get('sale_chair_eur')
    chairs_count = price_data.get('chairs')

    if not total:
        return ''

    # Flexible → show starting-from + breakdown
    if is_flex:
        # Find the smallest standalone sub-price
        candidates = [x for x in (big, small, chair) if x]
        start_price = min(candidates) if candidates else total
        html = f'<div class="price-box">'
        html += f'<div class="from">{L["from"]}</div>'
        html += f'<div class="main" dir="ltr">€{start_price}</div>'
        html += f'<div class="pieces">'

        # Figure out section key
        section_key = None
        if code.startswith('WDT-'): section_key = 'WDT'
        elif code.startswith('WCN-'): section_key = 'WCN'
        elif code.startswith('WTB1-3-'): section_key = 'WTB1-3'

        html += f'<strong>{L["set_full"]}:</strong> <span dir="ltr">€{total}</span>'
        if big and section_key in L['big']:
            html += f'<br><strong>{L["big"][section_key]}:</strong> <span dir="ltr">€{big}</span>'
        if small and section_key in L['small']:
            html += f'<br><strong>{L["small"][section_key]}:</strong> <span dir="ltr">€{small}</span>'
        if chair:
            html += f'<br><strong>{L["chair"]}:</strong> <span dir="ltr">€{chair}</span>'
        html += '</div>'
        html += f'<div class="excl">{L["excl"]}</div>'
        html += '</div>'
    else:
        html = f'<div class="price-box">'
        html += f'<div class="main" dir="ltr">€{total}</div>'
        html += f'<div class="excl">{L["excl"]}</div>'
        html += '</div>'

    return html


def update_product_page(path, lang):
    """Add price-box to a product page (p/<code>.html)."""
    try:
        html = path.read_text(encoding='utf-8')
    except Exception:
        return False

    # Extract code from filename
    code = path.stem.upper()
    pd = PRICES.get(code)
    if not pd:
        return False

    # Remove old price-box if present
    html = re.sub(
        r'<div class="price-box">.*?</div>\s*</div>\s*',
        '', html, flags=re.DOTALL, count=1
    )
    # Also simpler fallback
    html = re.sub(
        r'<div class="price-box">.*?</div>\s*',
        '', html, flags=re.DOTALL
    )

    # Inject CSS once
    if '.price-box' not in html:
        html = html.replace(
            '</style>\n</head>',
            PRICE_CSS + '</style>\n</head>',
            1
        )

    # Insert price-box after .pcode div
    pb = price_block_html(pd, lang)
    if not pb:
        return False
    pat = re.compile(r'(<div class="pcode"[^>]*>[^<]+</div>)', re.DOTALL)
    html_new, n = pat.subn(r'\1\n' + pb, html, count=1)
    if n == 0:
        return False

    # Update JSON-LD price (change price: "0" → actual price, currency USD → EUR)
    price_val = pd.get('sale_total_eur') or 0
    # Change "priceCurrency":"USD" → EUR and "price":"0" → actual
    html_new = re.sub(
        r'"priceCurrency"\s*:\s*"USD"',
        '"priceCurrency":"EUR"',
        html_new
    )
    html_new = re.sub(
        r'"price"\s*:\s*"0"',
        f'"price":"{price_val}"',
        html_new
    )

    path.write_text(html_new, encoding='utf-8')
    return True


def update_window_p(path, lang):
    """Update window.P entries to include priceEur + priceSubEur."""
    try:
        html = path.read_text(encoding='utf-8')
    except Exception:
        return False
    m = re.search(r'(window\.P\s*=\s*)(\[.*?\])(\s*;)', html, flags=re.DOTALL)
    if not m:
        return False
    try:
        data = json.loads(m.group(2))
    except Exception:
        return False
    changed = False
    for p in data:
        code = (p.get('code') or '').upper()
        pd = PRICES.get(code)
        if not pd:
            continue
        new_price = pd.get('sale_total_eur')
        new_sub = {
            'big': pd.get('sale_big_eur'),
            'small': pd.get('sale_small_eur'),
            'chair': pd.get('sale_chair_eur'),
            'flex': pd.get('type') == 'مرن',
        }
        if p.get('priceEur') != new_price or p.get('priceSubEur') != new_sub:
            p['priceEur'] = new_price
            p['priceSubEur'] = new_sub
            changed = True
    if not changed:
        return False
    new_json = json.dumps(data, ensure_ascii=False)
    new_html = html[:m.start(2)] + new_json + html[m.end(2):]
    path.write_text(new_html, encoding='utf-8')
    return True


def lang_of(path):
    parts = path.relative_to(ROOT).parts
    if parts[0] == 'tr': return 'tr'
    if parts[0] == 'en': return 'en'
    return 'ar'


# 1. Update individual product pages
pages_done = 0
for folder in ('p', 'tr/p', 'en/p'):
    for p in (ROOT / folder).glob('w*.html'):
        if re.match(r'^(wb|wd|wlb|wld)-', p.stem):
            continue  # wood pages, skip
        if update_product_page(p, lang_of(p)):
            pages_done += 1
print(f"✓ Added price-box to {pages_done} product pages")

# 2. Update window.P
wp_done = 0
for p in ROOT.rglob('*.html'):
    if '__pycache__' in str(p): continue
    if update_window_p(p, lang_of(p)):
        wp_done += 1
print(f"✓ Updated window.P in {wp_done} pages")

print("\n✓ Done")
