#!/usr/bin/env python3
"""
Replace priceEur/priceSubEur with priceUsd/priceSubUsd/priceUsdPkg/priceSubUsdPkg
in all HTML files that embed window.P.
"""
import json, re, os, glob

PRICES = json.load(open('/home/claude/watadoff/tools/sale_prices.json'))

def price_block(code):
    """Return the replacement JSON block for a given product code."""
    p = PRICES.get(code)
    if not p:
        return None
    total   = p.get('sale_total_usd')
    big     = p.get('sale_big_usd')
    small   = p.get('sale_small_usd')
    chair   = p.get('sale_chair_usd')
    pkg_total = p.get('sale_pkg_total_usd')
    pkg_big   = p.get('sale_pkg_big_usd')
    pkg_small = p.get('sale_pkg_small_usd')
    pkg_chair = p.get('sale_pkg_chair_usd')
    # Flex = if sub pieces exist
    flex = any([big, small, chair])
    def j(v): return 'null' if v is None else str(v)
    return (
        f'"priceUsd": {j(total)}, '
        f'"priceSubUsd": {{"big": {j(big)}, "small": {j(small)}, "chair": {j(chair)}, "flex": {str(flex).lower()}}}, '
        f'"priceUsdPkg": {j(pkg_total)}, '
        f'"priceSubUsdPkg": {{"big": {j(pkg_big)}, "small": {j(pkg_small)}, "chair": {j(pkg_chair)}}}'
    )

# Pattern to find priceEur+priceSubEur blocks and capture the code too
# Each product entry contains: "code": "XXX" ... "priceEur": N, "priceSubEur": {...}
# We'll process per-product by scanning with a regex that picks up the code

PATTERN = re.compile(
    r'("code":\s*"([A-Z0-9-]+)"[\s\S]{10,8000}?)'
    r'"priceEur":\s*(?:\d+|null),\s*'
    r'"priceSubEur":\s*\{[^}]*\}'
)

def update_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        html = f.read()
    def repl(m):
        prefix = m.group(1)
        code = m.group(2)
        block = price_block(code)
        if not block:
            # Keep old (but convert to usd structure anyway with null)
            return prefix + '"priceUsd": null, "priceSubUsd": {"big": null, "small": null, "chair": null, "flex": false}, "priceUsdPkg": null, "priceSubUsdPkg": {"big": null, "small": null, "chair": null}'
        return prefix + block
    new_html = PATTERN.sub(repl, html)
    if new_html != html:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_html)
        return True
    return False

# Files to update
targets = []
for g in ['*.html', 'en/*.html', 'tr/*.html', 'p/*.html', 'en/p/*.html', 'tr/p/*.html']:
    targets.extend(glob.glob(f'/home/claude/watadoff/{g}'))

updated = 0
for t in targets:
    if update_file(t):
        updated += 1

print(f"✅ Updated {updated}/{len(targets)} files")

# Count remaining Eur references
leftover = 0
for t in targets:
    with open(t) as f:
        leftover += f.read().count('priceEur')
print(f"  Leftover 'priceEur' tokens: {leftover}")
