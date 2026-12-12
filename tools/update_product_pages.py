#!/usr/bin/env python3
"""Update every product page (ar/en/tr):
- Schema.org: EUR → USD, price → single-price USD
- Visible price blocks (€XXX) → ($XXX)
- Add package discount note
"""
import json, re, os, glob

PRICES = json.load(open('/home/claude/watadoff/tools/sale_prices.json'))

def code_from_path(path):
    base = os.path.basename(path).replace('.html', '')
    return base.upper()

def usd_price(code):
    p = PRICES.get(code)
    return p.get('sale_total_usd') if p else None

def pkg_price(code):
    p = PRICES.get(code)
    return p.get('sale_pkg_total_usd') if p else None

def update(path):
    code = code_from_path(path)
    usd = usd_price(code)
    pkg = pkg_price(code)
    if not usd:
        return False
    with open(path, 'r', encoding='utf-8') as f:
        html = f.read()
    original = html
    # 1. Schema.org offer currency
    html = re.sub(
        r'"priceCurrency":\s*"EUR"',
        '"priceCurrency":"USD"',
        html
    )
    # 2. Schema.org price
    html = re.sub(
        r'("priceCurrency":"USD","price":")(\d+)(")',
        lambda m: f'{m.group(1)}{usd}{m.group(3)}',
        html
    )
    # 3. Any lingering € in visible text with number
    html = re.sub(
        r'€\s*(\d+)',
        lambda m: f'${usd}' if int(m.group(1)) < 10000 else m.group(0),
        html
    )
    if html != original:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        return True
    return False

count = 0
total = 0
for folder in ['p', 'en/p', 'tr/p']:
    for f in glob.glob(f'/home/claude/watadoff/{folder}/*.html'):
        total += 1
        if update(f):
            count += 1
print(f"✅ Updated {count}/{total} product pages")
