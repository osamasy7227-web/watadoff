#!/usr/bin/env python3
"""Apply iron specs from iron_specs.json to all product pages (AR, TR, EN).

For each product with dims:
  1. Remove the "المقاسات حسب الموديل — تواصل عبر واتساب" (and TR/EN equivalents)
     line from the feats list.
  2. Insert a <table class="spec-tbl"> just before the <ul class="feats"> block.
  3. Translate rows into TR and EN for the respective pages.
"""
import json
import re
import os
from pathlib import Path


ROOT = Path('/home/claude/watadoff')
SPECS_FILE = ROOT / 'tools' / 'iron_specs.json'


# Translation maps
LBL_TR = {
    'الشكل': 'Şekil',
    'القطر': 'Çap',
    'الأبعاد': 'Ölçüler',
    'الارتفاع': 'Yükseklik',
    'الطول': 'Uzunluk',
    'العمق': 'Derinlik',
    'الطاولة الكبيرة': 'Büyük sehpa',
    'الطاولة الصغيرة': 'Küçük sehpa',
    'الطاولة الأولى': 'Birinci sehpa',
    'الطاولة الثانية': 'İkinci sehpa',
    'الطاولة الثالثة': 'Üçüncü sehpa',
    'الطاولة الرابعة': 'Dördüncü sehpa',
    'الكونسول': 'Konsol',
    'المرآة': 'Ayna',
    'الكنبة الثنائية': 'İkili kanepe',
    'الكراسي': 'Sandalyeler',
    'المكتبة': 'Kitaplık',
    'الساعة': 'Saat',
    'الأقطار المتوفرة': 'Mevcut çaplar',
    'الأحجام المتوفرة': 'Mevcut boyutlar',
}
LBL_EN = {
    'الشكل': 'Shape',
    'القطر': 'Diameter',
    'الأبعاد': 'Dimensions',
    'الارتفاع': 'Height',
    'الطول': 'Length',
    'العمق': 'Depth',
    'الطاولة الكبيرة': 'Large table',
    'الطاولة الصغيرة': 'Small table',
    'الطاولة الأولى': 'First table',
    'الطاولة الثانية': 'Second table',
    'الطاولة الثالثة': 'Third table',
    'الطاولة الرابعة': 'Fourth table',
    'الكونسول': 'Console',
    'المرآة': 'Mirror',
    'الكنبة الثنائية': 'Two-seater sofa',
    'الكراسي': 'Chairs',
    'المكتبة': 'Bookcase',
    'الساعة': 'Clock',
    'الأقطار المتوفرة': 'Available diameters',
    'الأحجام المتوفرة': 'Available sizes',
}

ORDINAL_PAREN_TR = {
    'الأولى': 'birinci',
    'الثانية': 'ikinci',
    'الثالثة': 'üçüncü',
    'الرابعة': 'dördüncü',
}
ORDINAL_PAREN_EN = {
    'الأولى': 'first',
    'الثانية': 'second',
    'الثالثة': 'third',
    'الرابعة': 'fourth',
}

SHAPE_TR = {'دائرية': 'Yuvarlak', 'مربعة': 'Kare', 'مستطيلة': 'Dikdörtgen'}
SHAPE_EN = {'دائرية': 'Round', 'مربعة': 'Square', 'مستطيلة': 'Rectangular'}


def translate_label(lbl, lang):
    # Handle parenthesised ordinals: "الطاولة الصغيرة (الأولى)"
    m = re.match(r'^(.+?) \((.+?)\)$', lbl)
    if m:
        base = m.group(1)
        ord_ar = m.group(2)
        if lang == 'tr':
            base_tr = LBL_TR.get(base, base)
            ord_tr = ORDINAL_PAREN_TR.get(ord_ar, ord_ar)
            return f"{base_tr} ({ord_tr})"
        elif lang == 'en':
            base_en = LBL_EN.get(base, base)
            ord_en = ORDINAL_PAREN_EN.get(ord_ar, ord_ar)
            return f"{base_en} ({ord_en})"
    if lang == 'tr':
        return LBL_TR.get(lbl, lbl)
    if lang == 'en':
        return LBL_EN.get(lbl, lbl)
    return lbl


def translate_value(val, lang):
    """Translate value strings.
    Examples:
      '80 سم' → '80 cm' (en/tr)
      'قطر 80 × ارتفاع 45 سم' → 'Çap 80 × Yük. 45 cm' (tr)
      'دائرية' → 'Round' (en)
    """
    if val in SHAPE_TR and lang == 'tr':
        return SHAPE_TR[val]
    if val in SHAPE_EN and lang == 'en':
        return SHAPE_EN[val]
    if lang == 'ar':
        return val
    v = val
    if lang == 'tr':
        v = v.replace('قطر', 'Çap')
        v = v.replace('ارتفاع', 'Yük.')
        v = v.replace(' سم', ' cm')
    elif lang == 'en':
        v = v.replace('قطر', 'Dia.')
        v = v.replace('ارتفاع', 'H.')
        v = v.replace(' سم', ' cm')
    return v


def header_label(code, rows, lang):
    """Second column header in the spec table."""
    # Special sets (consoles+mirror, tables sets): generic 'الأبعاد'
    has_qty = any(lbl in ('الطاولة الكبيرة', 'الطاولة الصغيرة', 'الكونسول', 'المرآة',
                           'الكنبة الثنائية', 'الكراسي', 'الطاولة') or
                  lbl.startswith('الطاولة ')
                  for lbl, _ in rows)
    if has_qty:
        if lang == 'ar': return 'القطعة', 'الأبعاد'
        if lang == 'tr': return 'Parça', 'Ölçüler'
        if lang == 'en': return 'Piece', 'Dimensions'
    # Simple single-piece
    if lang == 'ar': return 'البند', 'القيمة'
    if lang == 'tr': return 'Özellik', 'Değer'
    if lang == 'en': return 'Property', 'Value'


def build_spec_html(code, rows, lang):
    """Generate <table class="spec-tbl">...</table>"""
    if not rows:
        return ''
    h1, h2 = header_label(code, rows, lang)
    html = f'<table class="spec-tbl"><thead><tr><th>{h1}</th><th>{h2}</th></tr></thead><tbody>'
    for lbl, val in rows:
        lbl_t = translate_label(lbl, lang)
        val_t = translate_value(val, lang)
        # Shape values stay without ltr wrapping; others wrap in LTR span for clean rendering in RTL pages
        is_shape_val = val in SHAPE_TR.keys()
        if is_shape_val:
            html += f'<tr><td>{lbl_t}</td><td>{val_t}</td></tr>'
        else:
            html += f'<tr><td>{lbl_t}</td><td><span dir="ltr">{val_t}</span></td></tr>'
    html += '</tbody></table>\n'
    return html


# Line to remove from feats
REMOVE_PATTERNS = {
    'ar': re.compile(r'<li>[^<]*المقاسات حسب الموديل[^<]*</li>'),
    'tr': re.compile(r'<li>[^<]*Ölçüler modele göre[^<]*</li>'),
    'en': re.compile(r'<li>[^<]*Dimensions per model[^<]*</li>'),
}

# CSS for spec-tbl (taken from wood pages, matches the gold theme)
SPEC_CSS = """.pdet .spec-tbl{width:100%;border-collapse:collapse;margin:12px 0;background:#faf7f0;border-radius:10px;overflow:hidden}
.pdet .spec-tbl th,.pdet .spec-tbl td{text-align:start;padding:12px 16px;border-bottom:1px solid #eee;vertical-align:middle}
.pdet .spec-tbl thead th{background:#b8945a;color:#fff;font-weight:600;font-size:13px;letter-spacing:.2px}
.pdet .spec-tbl thead th:first-child{width:50%}
.pdet .spec-tbl thead th:last-child{text-align:end}
.pdet .spec-tbl tbody td:first-child{font-weight:600;color:#1a1510;width:50%}
.pdet .spec-tbl tbody td:last-child{font-size:14px;color:#3d3a34;text-align:end;white-space:nowrap}
.pdet .spec-tbl tbody tr:last-child td{border-bottom:none}
.pdet .spec-tbl tbody tr:hover{background:rgba(184,148,90,.06)}
"""

# CSS line in the old style (single-line) to replace
OLD_CSS_PATTERN = re.compile(
    r'\.pdet \.spec-tbl\{width:100%;border-collapse:collapse;margin:12px 0\}\n'
    r'\.pdet \.spec-tbl th,\.pdet \.spec-tbl td\{text-align:start;padding:10px 12px;border-bottom:1px solid #eee\}\n'
    r'\.pdet \.spec-tbl th\{background:#faf7f0;width:40%;font-weight:600;color:#555\}\n'
)


def update_page(path: Path, code: str, rows, lang: str):
    """Update one HTML page with the spec table and remove the old dims line."""
    try:
        html = path.read_text(encoding='utf-8')
    except FileNotFoundError:
        return False
    original = html

    # 1. Replace old spec-tbl CSS block with the new gold-themed one
    html = OLD_CSS_PATTERN.sub(SPEC_CSS, html)

    # 2. Remove the "dimensions per model" line from feats (if present)
    remove_pat = REMOVE_PATTERNS[lang]
    html = remove_pat.sub('', html)

    # 3. First remove any existing spec-tbl tables (previously-rendered).
    html = re.sub(r'<table class="spec-tbl">.*?</table>\s*', '', html, flags=re.DOTALL)
    # Now remove unambiguous legacy headers "المواصفات"/"Teknik Özellikler"/"Specifications".
    html = re.sub(
        r'<h2>(?:المواصفات|Teknik Özellikler|Specifications)</h2>\s*',
        '', html
    )
    # TR had "Özellikler" used for both "المميزات" and "المواصفات". If two such
    # headers are left (one before <ul class="feats"> and one after it, now orphan),
    # drop the orphan — i.e. the <h2>Özellikler</h2> that is NOT followed by <ul class="feats">.
    html = re.sub(
        r'<h2>Özellikler</h2>\s*(?!<ul class="feats">)',
        '', html
    )

    # 4. If product has dims from the Excel, insert the NEW spec table AFTER </ul> (feats)
    #    with its own section header "المقاسات" so it's visually distinct.
    if rows:
        spec = build_spec_html(code, rows, lang)
        if lang == 'ar':
            header = '<h2>المقاسات</h2>'
        elif lang == 'tr':
            header = '<h2>Ölçüler</h2>'
        else:
            header = '<h2>Dimensions</h2>'
        block = header + spec
        # Insert after the closing </ul> of feats (first occurrence of </ul> following <ul class="feats">)
        # Use regex to be safe: match <ul class="feats">...</ul> and append block after.
        html = re.sub(
            r'(<ul class="feats">.*?</ul>)',
            r'\1\n' + block,
            html, count=1, flags=re.DOTALL
        )

    if html != original:
        path.write_text(html, encoding='utf-8')
        return True
    return False


def main():
    specs = json.loads(SPECS_FILE.read_text(encoding='utf-8'))
    stats = {'ar': 0, 'tr': 0, 'en': 0}
    processed_codes = set()
    # For every existing iron product page AR
    for ar_page in sorted((ROOT / 'p').glob('w*.html')):
        code_lower = ar_page.stem
        # Skip wood (wb, wd, wlb, wld)
        if re.match(r'^(wb|wd|wlb|wld)-', code_lower):
            continue
        code = code_lower.upper()
        rows = specs.get(code)  # may be None → page gets dims line removed only

        paths = [
            (ROOT / 'p' / f'{code_lower}.html', 'ar'),
            (ROOT / 'tr' / 'p' / f'{code_lower}.html', 'tr'),
            (ROOT / 'en' / 'p' / f'{code_lower}.html', 'en'),
        ]
        for path, lang in paths:
            if update_page(path, code, rows, lang):
                stats[lang] += 1
        processed_codes.add(code)

    print(f"Processed {len(processed_codes)} products")
    print(f"Updated pages:  AR={stats['ar']}  TR={stats['tr']}  EN={stats['en']}")
    print(f"Products with dims: {sum(1 for c in processed_codes if c in specs)}")
    print(f"Products without (dims line removed, no table): {sum(1 for c in processed_codes if c not in specs)}")


if __name__ == '__main__':
    main()
