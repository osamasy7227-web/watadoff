#!/usr/bin/env python3
"""Remove 37 cancelled products from every trace in the site:

  - p/<code>.html, tr/p/<code>.html, en/p/<code>.html  (delete)
  - img/p/<code>-*.webp  (delete)
  - window.P arrays on every HTML page (remove entries)
  - sitemap.xml and sitemap-images.xml (remove entries)
  - collections.html + c/*.html + c/coffee-side-tables/*.html — article cards
"""
import re
import json
from pathlib import Path

ROOT = Path('/home/claude/watadoff')

CANCELLED = [
    'WTB1-010', 'WTB1-015', 'WTB1-016',
    'WTB3-007', 'WTB3-013', 'WTB3-014', 'WTB3-024', 'WTB3-028',
    'WTB1-3-010', 'WTB1-3-016', 'WTB1-3-017', 'WTB1-3-018',
    'WDT-003', 'WDT-005', 'WDT-010',
    'WST-003', 'WST-011', 'WST-012',
    'WCH-001', 'WCH-004', 'WCH-005',
    'WCN-007',
    'WMR-006', 'WMR-018',
    'WCL-002', 'WCL-003', 'WCL-007', 'WCL-010',
    'WDC-001', 'WDC-002', 'WDC-003', 'WDC-004',
    'WDC-005', 'WDC-007', 'WDC-010', 'WDC-011',
    'WTV-009',
]
CANCELLED_UP = set(c.upper() for c in CANCELLED)
CANCELLED_LOW = set(c.lower() for c in CANCELLED)


def rm(path):
    try:
        path.unlink()
        return True
    except FileNotFoundError:
        return False


# 1. Delete product pages
removed_pages = 0
for code in CANCELLED_LOW:
    for folder in ('p', 'tr/p', 'en/p'):
        p = ROOT / folder / f'{code}.html'
        if rm(p):
            removed_pages += 1
print(f"✓ Deleted {removed_pages} product pages")

# 2. Delete product images
removed_imgs = 0
for code in CANCELLED_LOW:
    for img in (ROOT / 'img' / 'p').glob(f'{code}-*.webp'):
        if rm(img):
            removed_imgs += 1
print(f"✓ Deleted {removed_imgs} product images")


# 3. Clean window.P on every HTML page
def clean_window_p(path):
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
    filtered = [p for p in data if (p.get('code') or '').upper() not in CANCELLED_UP]
    if len(filtered) == len(data):
        return False
    new_json = json.dumps(filtered, ensure_ascii=False)
    new_html = html[:m.start(2)] + new_json + html[m.end(2):]
    path.write_text(new_html, encoding='utf-8')
    return True

cleaned_p = 0
for p in ROOT.rglob('*.html'):
    if '__pycache__' in str(p): continue
    if clean_window_p(p):
        cleaned_p += 1
print(f"✓ Cleaned window.P in {cleaned_p} pages")


# 4. Remove article cards from collections pages
def remove_cards(path):
    try:
        html = path.read_text(encoding='utf-8')
    except Exception:
        return False
    original = html
    for code in CANCELLED_UP:
        # Match <article class="card" ... data-code="CODE">...</article>
        pat = re.compile(
            r'<article\s+class="card"[^>]*data-code="' + re.escape(code) + r'"[^>]*>.*?</article>',
            flags=re.DOTALL
        )
        html = pat.sub('', html)
    if html != original:
        path.write_text(html, encoding='utf-8')
        return True
    return False

cards_cleaned = 0
for p in (ROOT.rglob('collections.html'),
          (ROOT / 'c').rglob('*.html'),
          (ROOT / 'tr' / 'c').rglob('*.html') if (ROOT / 'tr' / 'c').exists() else [],
          (ROOT / 'en' / 'c').rglob('*.html') if (ROOT / 'en' / 'c').exists() else []):
    for f in p:
        if remove_cards(f):
            cards_cleaned += 1
print(f"✓ Removed cards in {cards_cleaned} catalog pages")


# 5. Clean sitemap.xml and sitemap-images.xml
def clean_sitemap(path):
    try:
        xml = path.read_text(encoding='utf-8')
    except Exception:
        return False
    original = xml
    for code in CANCELLED_LOW:
        # Remove <url>...<loc>.../p/<code>.html</loc>...</url>
        pat = re.compile(
            r'<url>\s*<loc>[^<]*' + re.escape(code) + r'\.html</loc>.*?</url>\s*',
            flags=re.DOTALL
        )
        xml = pat.sub('', xml)
        # image sitemaps: match blocks containing the image URL
        pat2 = re.compile(
            r'<url>\s*<loc>[^<]*</loc>\s*(?:<image:image>.*?</image:image>\s*)*</url>\s*',
            flags=re.DOTALL
        )
        # Simpler: remove full image blocks that reference cancelled codes
        pat3 = re.compile(
            r'<image:image>\s*<image:loc>[^<]*' + re.escape(code) + r'-\d+\.webp</image:loc>.*?</image:image>\s*',
            flags=re.DOTALL
        )
        xml = pat3.sub('', xml)
    if xml != original:
        path.write_text(xml, encoding='utf-8')
        return True
    return False

sitemaps_cleaned = 0
for f in ('sitemap.xml', 'sitemap-images.xml'):
    p = ROOT / f
    if p.exists() and clean_sitemap(p):
        sitemaps_cleaned += 1
print(f"✓ Cleaned {sitemaps_cleaned} sitemaps")

print("\n🎉 Done.")
