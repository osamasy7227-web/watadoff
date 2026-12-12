#!/usr/bin/env python3
"""Build an Excel price-entry sheet for Osama.

Sheet layout:
  A: #
  B: الكود
  C: القسم
  D: الصورة  (embedded)
  E: الاسم
  F: عدد القطع
  G: المقاسات
  H: السعر الكلي ($)        ← fillable
  I: سعر قطعة أساسية ($)    ← fillable  (eg. large table / chair / console)
  J: سعر قطعة إضافية ($)    ← fillable  (eg. small table / mirror)
  K: نوع السطح
  L: ملاحظات                 ← fillable
"""
import json
import re
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as XLImage
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path('/home/claude/watadoff')
THUMBS = Path('/tmp/thumbs')
OUT = Path('/mnt/user-data/outputs/watad_prices.xlsx')


def get_products():
    t = (ROOT / 'collections.html').read_text(encoding='utf-8')
    m = re.search(r'window\.P\s*=\s*(\[.*?\])\s*;', t, flags=re.DOTALL)
    return json.loads(m.group(1))


def get_specs():
    return json.loads((ROOT / 'tools' / 'iron_specs.json').read_text(encoding='utf-8'))


def dim_text(rows):
    """Compact human-readable dimension string from iron_specs rows."""
    if not rows:
        return ''
    # Simple compaction: join each row's "label: value"
    parts = []
    for lbl, val in rows:
        parts.append(f"{lbl}: {val}")
    return '  |  '.join(parts)


# Section-based category order + default kit content hint
SECTION_ORDER = [
    ('WTB1-',   'طاولات الوسط (فردية)',           'طاولة وسط واحدة'),
    ('WTB2-',   'طقم 2 طاولات جانبية',            'طقم 2 طاولات جانبية'),
    ('WTB3-',   'طقم 3 طاولات جانبية',            'طقم 3 طاولات جانبية'),
    ('WTB4-',   'طاولة جانبية فردية طويلة',       'طاولة جانبية فردية'),
    ('WTB1-1-', 'طقم 1+1 (وسط + جانبية)',          'طاولة وسط + 1 جانبية'),
    ('WTB1-2-', 'طقم 1+2 (وسط + 2 جانبية)',        'طاولة وسط + 2 جانبية'),
    ('WTB1-3-', 'طقم 1+3 (وسط + 3 جانبية)',        'طاولة وسط + 3 جانبية'),
    ('WTB1-4-', 'طقم 1+4 (وسط + 4 جانبية)',        'طاولة وسط + 4 جانبية'),
    ('WDT-',    'طاولات طعام',                     ''),   # varies — set by product
    ('WST-',    'أطقم طاولات (كنب + كراسي)',       ''),
    ('WCH-',    'كراسي',                           'كرسي واحد'),
    ('WCN-',    'كونسولات',                        'كونسول + مرآة'),
    ('WMR-',    'مرايا',                           'مرآة واحدة'),
    ('WSH-',    'شلفات / رفوف',                    'رف واحد'),
    ('WLM-',    'أباجورات / إضاءة',                'أباجور واحد'),
    ('WCL-',    'ساعات',                           'ساعة واحدة'),
    ('WDC-',    'ديكور',                           'قطعة ديكور'),
    ('WTV-',    'طاولات شاشة',                     'طاولة شاشة'),
    ('WSW-',    'مراجيح / أطقم جلسة',              ''),
    ('WTR-',    'مقعد / طاولات ترولي',             'طاولة ترولي'),
]


def pick_kit_hint(code, set_count):
    """Generate 'محتوى الطقم' column — human text describing what the price covers."""
    sorted_prefixes = sorted(SECTION_ORDER, key=lambda x: -len(x[0]))
    # Dining tables / sets — set count tells us pieces
    if code.startswith('WDT-'):
        try:
            n = int(set_count)
        except:
            n = 1
        if n >= 5:
            return f'طقم {n} قطع: طاولة + {n-1} كراسي'
        return 'طاولة طعام فقط'
    if code.startswith('WST-'):
        try:
            n = int(set_count)
        except:
            n = 1
        if n >= 3:
            return f'طقم {n} قطع (كنبة + كراسي + طاولة)'
        return 'طقم جلوس'
    if code.startswith('WSW-'):
        return 'مرجوحة واحدة'
    # Default hint from SECTION_ORDER
    for prefix, _name, hint in sorted_prefixes:
        if code.startswith(prefix):
            return hint or ''
    return ''


def sort_key(code):
    # Find the longest matching prefix, but return the index of that prefix
    # in SECTION_ORDER (NOT in a length-sorted list) — this preserves the
    # exact section order Osama had in the original Excel.
    best_prefix = None
    best_idx = 999
    for i, (prefix, _name, _hint) in enumerate(SECTION_ORDER):
        if code.startswith(prefix):
            if best_prefix is None or len(prefix) > len(best_prefix):
                best_prefix = prefix
                best_idx = i
    tail = code[len(best_prefix):] if best_prefix else code
    try:
        n = int(''.join(c for c in tail if c.isdigit()) or 0)
    except:
        n = 0
    return (best_idx, n, code)


def pick_section(code):
    # Return section name based on the LONGEST matching prefix
    # (not the first; we want WTB1-1-* to use its own section, not WTB1-)
    best_prefix = None
    best_name = 'غير مصنف'
    for prefix, name, _ in SECTION_ORDER:
        if code.startswith(prefix):
            if best_prefix is None or len(prefix) > len(best_prefix):
                best_prefix = prefix
                best_name = name
    return best_name


# Colors
GOLD = 'B8945A'
GOLD_LIGHT = 'F0E5CC'
IVORY = 'FAF7F0'
WHITE = 'FFFFFF'
YELLOW_FILL = 'FFF9DB'
SECTION_COLORS = {
    'طاولات الوسط (فردية)': 'FDF4E3',
    'طقم 2 طاولات جانبية': 'FBEFD6',
    'طقم 3 طاولات جانبية': 'F8E9C9',
    'طاولة جانبية فردية طويلة': 'F5E3BC',
    'طقم 1+1 (وسط + جانبية)': 'FBE9D0',
    'طقم 1+2 (وسط + 2 جانبية)': 'F7E0BC',
    'طقم 1+3 (وسط + 3 جانبية)': 'F3D7A8',
    'طقم 1+4 (وسط + 4 جانبية)': 'EFCE94',
    'طاولات طعام': 'E8F4F8',
    'أطقم طاولات (كنب + كراسي)': 'D9EAF2',
    'كراسي': 'CADFEB',
    'كونسولات': 'F5E3F0',
    'مرايا': 'EDD1E5',
    'شلفات / رفوف': 'E5BFDA',
    'أباجورات / إضاءة': 'FFE9D9',
    'ساعات': 'FBD8C0',
    'ديكور': 'F7C7A7',
    'طاولات شاشة': 'E0E0E0',
    'مراجيح / أطقم جلسة': 'D0E8D0',
    'مقعد / طاولات ترولي': 'BFDFBF',
}


def build():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    products = get_products()
    specs = {k.upper(): v for k, v in get_specs().items()}

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'كتالوج وتد — الأسعار'
    ws.sheet_view.rightToLeft = True   # RTL

    headers = [
        '#',
        'الكود',
        'القسم',
        'الصورة',
        'السعر الكلي / الطقم ($)',
        'سعر القطعة الكبيرة ($)',
        'سعر القطعة الصغيرة ($)',
        'سعر الكرسي الواحد ($)',
        'الاسم',
        'عدد القطع',
        'محتوى الطقم',
        'المقاسات',
        'نوع السطح',
        'ملاحظات',
    ]

    # Column widths
    widths = [5, 14, 28, 20, 18, 18, 18, 18, 40, 10, 34, 42, 22, 28]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # Header row
    thin = Side(style='thin', color='B8945A')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=i, value=h)
        c.font = Font(name='Arial', size=12, bold=True, color=WHITE)
        c.fill = PatternFill('solid', fgColor=GOLD)
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        c.border = border
    ws.row_dimensions[1].height = 42
    ws.freeze_panes = 'A2'

    # Sort products by section then code
    products_sorted = sorted(
        products,
        key=lambda p: sort_key(p.get('code', ''))
    )

    # Rows
    # New column layout (14 cols):
    #  1 #   2 الكود  3 القسم  4 الصورة
    #  5 السعر الكلي ($)    6 سعر القطعة الكبيرة ($)
    #  7 سعر القطعة الصغيرة ($)   8 سعر الكرسي الواحد ($)
    #  9 الاسم  10 عدد القطع  11 محتوى الطقم
    # 12 المقاسات   13 نوع السطح   14 ملاحظات
    FILLABLE = {5, 6, 7, 8, 14}
    MONEY_COLS = {5, 6, 7, 8}
    CENTER_COLS = {1, 2, 5, 6, 7, 8, 10}

    row = 2
    for idx, p in enumerate(products_sorted, 1):
        code = p.get('code', '').upper()
        section = pick_section(code)
        name = p.get('name', '')
        set_count = p.get('set', '') or '1'
        kit_hint = pick_kit_hint(code, set_count)
        surfaces = ', '.join(p.get('surfaces', []) or [])
        dims = dim_text(specs.get(code, []))

        fill = PatternFill('solid', fgColor=SECTION_COLORS.get(section, IVORY))
        yellow = PatternFill('solid', fgColor=YELLOW_FILL)

        # Fixed data
        ws.cell(row=row, column=1,  value=idx)
        ws.cell(row=row, column=2,  value=code)
        ws.cell(row=row, column=3,  value=section)
        ws.cell(row=row, column=4,  value='')  # image
        ws.cell(row=row, column=9,  value=name)
        ws.cell(row=row, column=10, value=set_count)
        ws.cell(row=row, column=11, value=kit_hint)
        ws.cell(row=row, column=12, value=dims)
        ws.cell(row=row, column=13, value=surfaces)
        # Fillable cells
        for col in FILLABLE:
            cc = ws.cell(row=row, column=col, value='')
            cc.fill = yellow
            cc.number_format = '"$"#,##0.00' if col in MONEY_COLS else '@'

        # Section fill + styling
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=row, column=col)
            if col not in FILLABLE and col != 4:
                cell.fill = fill
            cell.font = Font(name='Arial', size=11)
            cell.alignment = Alignment(
                wrap_text=True, vertical='center',
                horizontal='center' if col in CENTER_COLS else 'right'
            )
            cell.border = border

        ws.row_dimensions[row].height = 110

        # Embed thumbnail
        thumb = THUMBS / f'{code}.jpg'
        if thumb.exists():
            try:
                img = XLImage(str(thumb))
                img.width = 130
                img.height = 130
                # Anchor at column D
                img.anchor = f'D{row}'
                ws.add_image(img)
            except Exception as e:
                ws.cell(row=row, column=4, value='[صورة]')
        else:
            ws.cell(row=row, column=4, value='—')

        row += 1

    # Auto-filter on the data range
    last_col = get_column_letter(len(headers))
    ws.auto_filter.ref = f'A1:{last_col}{row - 1}'

    # Legend sheet
    ws2 = wb.create_sheet('تعليمات')
    ws2.sheet_view.rightToLeft = True
    ws2.column_dimensions['A'].width = 25
    ws2.column_dimensions['B'].width = 90

    legend = [
        ('كيفية الاستخدام', ''),
        ('', ''),
        ('المربعات الصفراء', 'هي اللي تعبي سعرها. الباقي للمرجع.'),
        ('', ''),
        ('السعر الكلي / الطقم', 'سعر الطقم كله (إذا طقم) أو سعر القطعة (إذا منتج وحده).'),
        ('سعر القطعة الكبيرة', 'سعر الطاولة الكبيرة، أو الكونسول، أو الكنبة الكبيرة، إلخ.'),
        ('سعر القطعة الصغيرة', 'سعر الطاولة الصغيرة، أو المرآة، أو الطاولة الجانبية، إلخ.'),
        ('سعر الكرسي الواحد', 'سعر الكرسي الواحد (بأطقم الطعام والجلوس).'),
        ('ملاحظات', 'أي شي تبي تكتبه (مثلاً: متوفر، نفذ، خصم).'),
        ('', ''),
        ('مثال: طقم طعام 9 قطع', 'الكلي: $800 | القطعة الكبيرة (الطاولة): $250 | الكرسي الواحد: $70'),
        ('مثال: طقم 1+3', 'الكلي: $300 | القطعة الكبيرة: $120 | القطعة الصغيرة: $60'),
        ('مثال: كونسول + مرآة', 'الكلي: $250 | القطعة الكبيرة (الكونسول): $180 | القطعة الصغيرة (المرآة): $80'),
        ('مثال: طاولة وسط فردية', 'الكلي: $60  (الباقي اتركه فاضي)'),
        ('', ''),
        ('لون الصف', 'كل قسم له لون — تمييز بصري سريع.'),
        ('فلتر', 'كل الأعمدة قابلة للفلترة (كبس السهم بالعنوان).'),
        ('بحث', 'Ctrl+F يفتحلك بحث سريع — جرّب تكتب كود (مثلاً WTB1-010).'),
        ('تجميد الصف الأول', 'لما تنزل تحت، الـheader يظل ظاهر.'),
        ('', ''),
        ('العملة', 'الأسعار بالدولار الأمريكي ($).'),
    ]
    for i, (a, b) in enumerate(legend, 1):
        ws2.cell(row=i, column=1, value=a).font = Font(name='Arial', size=12, bold=True)
        ws2.cell(row=i, column=2, value=b).font = Font(name='Arial', size=11)
        ws2.row_dimensions[i].height = 22

    wb.save(OUT)
    print(f"✓ Saved: {OUT}")
    print(f"  Products: {len(products_sorted)}")


if __name__ == '__main__':
    build()
