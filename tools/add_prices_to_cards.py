#!/usr/bin/env python3
"""Add price badge to every product card (<article class="card">) in collections
and category pages, and ensure the popup dialog (app.js) uses the price from window.P.
"""
import json
import re
from pathlib import Path

ROOT = Path('/home/claude/watadoff')
PRICES = json.loads((ROOT / 'tools' / 'sale_prices.json').read_text(encoding='utf-8'))


def price_label(code, lang='ar'):
    pd = PRICES.get(code)
    if not pd or not pd.get('sale_total_eur'):
        return ''
    eur = pd['sale_total_eur']
    if pd['type'] == 'مرن':
        # Flex: show "from" smallest
        subs = [x for x in (pd.get('sale_big_eur'), pd.get('sale_small_eur'), pd.get('sale_chair_eur')) if x]
        start = min(subs) if subs else eur
        from_lbl = {'ar': 'من', 'tr': 'bşl.', 'en': 'from'}.get(lang, 'من')
        return f'<span class="cprice" dir="ltr">{from_lbl} €{start}</span>'
    return f'<span class="cprice" dir="ltr">€{eur}</span>'


def lang_of(path):
    parts = path.relative_to(ROOT).parts
    if parts[0] == 'tr': return 'tr'
    if parts[0] == 'en': return 'en'
    return 'ar'


def process_page(path):
    """Add price to each <article class="card"> based on data-code."""
    try:
        html = path.read_text(encoding='utf-8')
    except Exception:
        return False
    lang = lang_of(path)
    # Find every article card
    pat = re.compile(
        r'(<article class="card"[^>]*data-code="(?P<code>[^"]+)"[^>]*>.*?)'
        r'(<p class="ccat">[^<]*</p>)'
        r'(</div></article>)',
        flags=re.DOTALL
    )

    def repl(m):
        code = m.group('code').upper()
        label = price_label(code, lang)
        if not label:
            return m.group(0)
        # Insert price before </div></article>
        return m.group(1) + m.group(3) + label + m.group(4)

    new_html, n = pat.subn(repl, html)
    if n == 0:
        return False
    # Remove any pre-existing cprice (idempotent)
    new_html = re.sub(r'<span class="cprice"[^>]*>[^<]+</span>(?=\s*<span class="cprice")',
                      '', new_html)
    path.write_text(new_html, encoding='utf-8')
    return True


count = 0
roots = [
    ROOT / 'collections.html',
    ROOT / 'tr' / 'collections.html',
    ROOT / 'en' / 'collections.html',
]
for d in (ROOT / 'c', ROOT / 'tr' / 'c', ROOT / 'en' / 'c'):
    if d.exists():
        roots.extend(d.rglob('*.html'))

for p in roots:
    if p.exists() and process_page(p):
        count += 1
print(f"✓ Added price badges to {count} catalog pages")
