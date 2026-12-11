#!/usr/bin/env python3
"""Inject iron specs into window.P in every HTML page that has it.

The popup dialog on collections/category/catalog pages reads specs from
window.P (not from the product page HTML). So we must also update every
occurrence of window.P to add specs for each iron product.

For each page with window.P:
  1. Parse the JSON array.
  2. For each product in the array, if its code exists in iron_specs.json
     AND its specs is empty, fill it in using the proper per-page language.
  3. Serialize back into HTML.
"""
import json
import re
from pathlib import Path


ROOT = Path('/home/claude/watadoff')
SPECS_FILE = ROOT / 'tools' / 'iron_specs.json'


# Translations copied from apply_iron_specs.py
LBL_TR = {
    'الشكل': 'Şekil', 'القطر': 'Çap', 'الأبعاد': 'Ölçüler',
    'الارتفاع': 'Yükseklik', 'الطول': 'Uzunluk', 'العمق': 'Derinlik',
    'الطاولة الكبيرة': 'Büyük sehpa', 'الطاولة الصغيرة': 'Küçük sehpa',
    'الطاولة الأولى': 'Birinci sehpa', 'الطاولة الثانية': 'İkinci sehpa',
    'الطاولة الثالثة': 'Üçüncü sehpa', 'الطاولة الرابعة': 'Dördüncü sehpa',
    'الكونسول': 'Konsol', 'المرآة': 'Ayna',
    'الكنبة الثنائية': 'İkili kanepe', 'الكراسي': 'Sandalyeler',
    'المكتبة': 'Kitaplık', 'الساعة': 'Saat',
    'الأقطار المتوفرة': 'Mevcut çaplar', 'الأحجام المتوفرة': 'Mevcut boyutlar',
}
LBL_EN = {
    'الشكل': 'Shape', 'القطر': 'Diameter', 'الأبعاد': 'Dimensions',
    'الارتفاع': 'Height', 'الطول': 'Length', 'العمق': 'Depth',
    'الطاولة الكبيرة': 'Large table', 'الطاولة الصغيرة': 'Small table',
    'الطاولة الأولى': 'First table', 'الطاولة الثانية': 'Second table',
    'الطاولة الثالثة': 'Third table', 'الطاولة الرابعة': 'Fourth table',
    'الكونسول': 'Console', 'المرآة': 'Mirror',
    'الكنبة الثنائية': 'Two-seater sofa', 'الكراسي': 'Chairs',
    'المكتبة': 'Bookcase', 'الساعة': 'Clock',
    'الأقطار المتوفرة': 'Available diameters', 'الأحجام المتوفرة': 'Available sizes',
}
ORD_TR = {'الأولى': 'birinci', 'الثانية': 'ikinci', 'الثالثة': 'üçüncü', 'الرابعة': 'dördüncü'}
ORD_EN = {'الأولى': 'first', 'الثانية': 'second', 'الثالثة': 'third', 'الرابعة': 'fourth'}
SHAPE_TR = {'دائرية': 'Yuvarlak', 'مربعة': 'Kare', 'مستطيلة': 'Dikdörtgen'}
SHAPE_EN = {'دائرية': 'Round', 'مربعة': 'Square', 'مستطيلة': 'Rectangular'}


def translate_label(lbl, lang):
    m = re.match(r'^(.+?) \((.+?)\)$', lbl)
    if m:
        base, ord_ar = m.group(1), m.group(2)
        if lang == 'tr':
            return f"{LBL_TR.get(base, base)} ({ORD_TR.get(ord_ar, ord_ar)})"
        if lang == 'en':
            return f"{LBL_EN.get(base, base)} ({ORD_EN.get(ord_ar, ord_ar)})"
        return lbl
    if lang == 'tr':
        return LBL_TR.get(lbl, lbl)
    if lang == 'en':
        return LBL_EN.get(lbl, lbl)
    return lbl


def translate_value(val, lang):
    if val in SHAPE_TR and lang == 'tr':
        return SHAPE_TR[val]
    if val in SHAPE_EN and lang == 'en':
        return SHAPE_EN[val]
    if lang == 'ar':
        return val
    v = val
    if lang == 'tr':
        v = v.replace('قطر', 'Çap').replace('ارتفاع', 'Yük.').replace(' سم', ' cm')
    elif lang == 'en':
        v = v.replace('قطر', 'Dia.').replace('ارتفاع', 'H.').replace(' سم', ' cm')
    return v


def to_window_p_specs(rows, lang):
    """Convert iron_specs rows [[label, value], ...] → window.P spec objects [{s,l,v}]."""
    out = []
    for lbl, val in rows:
        out.append({
            's': '',
            'l': translate_label(lbl, lang),
            'v': translate_value(val, lang),
        })
    return out


def process_file(path, specs_by_code, lang):
    """Update window.P in one HTML file; return True if changed."""
    try:
        html = path.read_text(encoding='utf-8')
    except FileNotFoundError:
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
        code = p.get('code')
        if not code:
            continue
        code_u = code.upper()
        if code_u in specs_by_code:
            rows = specs_by_code[code_u]
            new_specs = to_window_p_specs(rows, lang)
            # Only replace if empty OR different (idempotent)
            if p.get('specs') != new_specs:
                p['specs'] = new_specs
                changed = True

    if not changed:
        return False
    new_json = json.dumps(data, ensure_ascii=False)
    new_html = html[:m.start(2)] + new_json + html[m.end(2):]
    path.write_text(new_html, encoding='utf-8')
    return True


def main():
    specs = json.loads(SPECS_FILE.read_text(encoding='utf-8'))
    # Normalize code keys
    specs = {k.upper(): v for k, v in specs.items()}

    stats = {'ar': 0, 'tr': 0, 'en': 0}
    for html_file in ROOT.rglob('*.html'):
        rel = html_file.relative_to(ROOT)
        parts = rel.parts
        if 'node_modules' in parts or '__pycache__' in parts:
            continue
        # Determine language
        if parts[0] == 'tr':
            lang = 'tr'
        elif parts[0] == 'en':
            lang = 'en'
        else:
            lang = 'ar'
        if process_file(html_file, specs, lang):
            stats[lang] += 1

    print(f"Updated pages:  AR={stats['ar']}  TR={stats['tr']}  EN={stats['en']}")


if __name__ == '__main__':
    main()
