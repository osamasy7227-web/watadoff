#!/usr/bin/env python3
"""Smart pricing workbook for WATAD:
  Sheet 1: Dashboard (markup %, FX rate, counters)
  Sheet 2: Catalog + all formulas
  Sheet 3: Quick Invoice (pick code + option → auto price)
  Sheet 4: Instructions

Behavioural rules:
  - Fixed products (طقم ثابت): single total price only.
  - Flexible WDT (dining): total = big + (chair × (pieces-1)).
      Buyer can take: full set / table only / N chairs.
  - Flexible WST (sofa set): fixed total = (big × sofa_count) + (chair × chair_count).
      Still "fixed" conceptually — one price.
  - Flexible WCN (console): total = big + small (console + mirror).
      Buyer can take: both / console only / mirror only.
  - Flexible WTB1-3 (1+3 set): total = big + small (center + the 3 sides as a group).
      Buyer can take: full set / center only / 3 sides as group.

Column layout (sheet 2):
  A: #
  B: الكود
  C: القسم
  D: نوع البيع (ثابت/مرن)
  E: الصورة
  F: الاسم
  G: عدد القطع
  H: عدد الكراسي (للـWDT/WST)
  I: محتوى الطقم
  J: المقاسات
  K: نوع السطح
  --- jumlat prices (yellow, fillable) ---
  L: جملة - السعر الكلي ($)
  M: جملة - قطعة كبيرة ($)
  N: جملة - قطعة صغيرة ($)
  O: جملة - كرسي واحد ($)
  --- markup override ---
  P: نسبة ربح خاصة (اختياري)
  --- computed sale prices (green) ---
  Q: سعر بيع - كلي ($)
  R: سعر بيع - قطعة كبيرة ($)
  S: سعر بيع - قطعة صغيرة ($)
  T: سعر بيع - كرسي واحد ($)
  U: سعر بيع - كلي (€)
  V: الربح الصافي ($)
  --- notes ---
  W: ملاحظات
"""
import json
import re
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as XLImage
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule

ROOT = Path('/home/claude/watadoff')
THUMBS = Path('/tmp/thumbs')
INPUT_FILE = Path('/tmp/user5.xlsx')  # the last user file with completed prices
OUT = Path('/mnt/user-data/outputs/watad_pricing.xlsx')

# Colours
GOLD = 'B8945A'
GOLD_DARK = '9A7B49'
IVORY = 'FAF7F0'
WHITE = 'FFFFFF'
YELLOW_FILL = 'FFF9DB'
GREEN_FILL = 'E8F5E9'
LIGHT_BLUE = 'E3F2FD'
RED_FILL = 'FFCDD2'
GREY = 'EEEEEE'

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

# Which sections are "flexible"
FLEX_SECTIONS = {
    'طاولات طعام': 'WDT',        # table + chairs
    'كونسولات': 'WCN',           # console + mirror
    'طقم 1+3 (وسط + 3 جانبية)': 'WTB1-3',  # center + 3 sides group
}


def section_type(section):
    return 'مرن' if section in FLEX_SECTIONS else 'ثابت'


def load_input():
    """Load rows from /tmp/user5.xlsx with filled prices.
    Columns there: #, الكود, القسم, نوع البيع, الصورة, الاسم,
    عدد القطع, عدد الكراسي, محتوى الطقم, المقاسات, نوع السطح,
    جملة - كلي, جملة - قطعة كبيرة, جملة - قطعة صغيرة, جملة - كرسي, ...
    """
    wb = openpyxl.load_workbook(INPUT_FILE, data_only=True)
    ws = wb['كتالوج الأسعار']
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row[1]: continue
        rows.append({
            'idx': row[0],
            'code': row[1],
            'section': row[2],
            'name': row[5],
            'pieces': row[6],
            'kit': row[8],
            'dims': row[9],
            'surfaces': row[10],
            'total': row[11],
            'big': row[12],
            'small': row[13],
            'chair': row[14],
            'notes': row[23] if len(row) > 23 else '',
        })
    return rows


def is_cancelled(r):
    """Product is cancelled if it has no wholesale price anywhere."""
    has_total = r['total'] is not None and isinstance(r['total'], (int, float)) and r['total'] > 0
    has_sub = any(
        x for x in (r['big'], r['small'], r['chair'])
        if x and isinstance(x, (int, float)) and x > 0
    )
    return not has_total and not has_sub


def chair_count(r):
    """Default number of chairs for a set. For WDT: pieces-1. For WST: pieces-1."""
    try:
        return max(0, int(r['pieces']) - 1)
    except (TypeError, ValueError):
        return 0


# =================== Dashboard ===================
def build_dashboard(wb, data):
    ws = wb.active
    ws.title = 'لوحة التحكم'
    ws.sheet_view.rightToLeft = True
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 18
    ws.column_dimensions['C'].width = 50

    # Header
    ws['A1'] = 'لوحة التحكم — WATAD'
    ws['A1'].font = Font(name='Arial', size=18, bold=True, color=WHITE)
    ws['A1'].fill = PatternFill('solid', fgColor=GOLD)
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 36
    ws.merge_cells('A1:C1')

    # Settings
    ws['A3'] = 'نسبة الربح العامة'
    ws['B3'] = 2.5
    ws['C3'] = 'غيّرها → كل الأسعار المحسوبة تتعدل تلقائياً'

    ws['A4'] = 'سعر الصرف  $ → €'
    ws['B4'] = 0.93
    ws['C4'] = 'لحساب سعر البيع باليورو'

    for r in (3, 4):
        ws[f'A{r}'].font = Font(name='Arial', size=12, bold=True)
        ws[f'B{r}'].font = Font(name='Arial', size=14, bold=True, color='0D47A1')
        ws[f'B{r}'].fill = PatternFill('solid', fgColor=YELLOW_FILL)
        ws[f'B{r}'].alignment = Alignment(horizontal='center', vertical='center')
        ws[f'B{r}'].number_format = '0.00'
        ws[f'C{r}'].font = Font(name='Arial', size=11, italic=True, color='666666')
        ws.row_dimensions[r].height = 28

    # Counters
    ws['A6'] = '📊 إحصائيات'
    ws['A6'].font = Font(name='Arial', size=14, bold=True)
    ws.row_dimensions[6].height = 24

    cancelled_count = sum(1 for r in data if is_cancelled(r))
    priced_count = sum(1 for r in data if not is_cancelled(r))

    stats = [
        ('إجمالي المنتجات', len(data), None),
        ('✅ مُسعَّرة', priced_count, GREEN_FILL),
        ('❌ ملغية من المعمل', cancelled_count, RED_FILL),
    ]
    for i, (lbl, val, fill) in enumerate(stats):
        r = 7 + i
        ws[f'A{r}'] = lbl
        ws[f'B{r}'] = val
        ws[f'A{r}'].font = Font(name='Arial', size=11, bold=True)
        ws[f'B{r}'].font = Font(name='Arial', size=12, bold=True)
        ws[f'B{r}'].alignment = Alignment(horizontal='center')
        if fill:
            ws[f'B{r}'].fill = PatternFill('solid', fgColor=fill)
        ws.row_dimensions[r].height = 22

    # Per-section counts
    ws['A11'] = '📁 الأقسام'
    ws['A11'].font = Font(name='Arial', size=14, bold=True)

    from collections import Counter
    sec_counter = Counter(r['section'] for r in data if not is_cancelled(r))
    r = 12
    for sec, cnt in sec_counter.items():
        ws[f'A{r}'] = sec
        ws[f'B{r}'] = cnt
        ws[f'C{r}'] = f'النوع: {section_type(sec)}'
        ws[f'A{r}'].font = Font(name='Arial', size=11)
        ws[f'A{r}'].fill = PatternFill('solid', fgColor=SECTION_COLORS.get(sec, IVORY))
        ws[f'B{r}'].font = Font(name='Arial', size=11, bold=True)
        ws[f'B{r}'].alignment = Alignment(horizontal='center')
        ws[f'C{r}'].font = Font(name='Arial', size=10,
                                 italic=True,
                                 color='1A237E' if section_type(sec) == 'مرن' else '555555')
        r += 1


# =================== Default packaging ===================
def default_packaging(code: str) -> str:
    """Default packaging method per product code."""
    c = code.upper()
    if re.match(r'^WDT-', c):
        return 'ينفك'
    if re.match(r'^WST-', c):
        return 'متراكم'
    if re.match(r'^WCN-', c):
        return 'جوه بعض'
    if re.match(r'^WTB1-[1-4]-\d+$', c):
        return 'متداخل'
    if re.match(r'^WTB[23]-\d+$', c):
        return 'متداخل'
    return 'عادي'


# =================== Catalog sheet ===================
def build_catalog(wb, data):
    ws = wb.create_sheet('كتالوج الأسعار')
    ws.sheet_view.rightToLeft = True

    headers = [
        '#', 'الكود', 'القسم', 'نوع البيع', 'طريقة التغليف', 'الصورة', 'الاسم',
        'عدد القطع', 'عدد الكراسي', 'محتوى الطقم', 'المقاسات', 'نوع السطح',
        'جملة - كلي ($)', 'جملة - قطعة كبيرة ($)', 'جملة - قطعة صغيرة ($)', 'جملة - كرسي ($)',
        'نسبة ربح خاصة',
        'بيع - كلي ($)', 'بيع - قطعة كبيرة ($)', 'بيع - قطعة صغيرة ($)', 'بيع - كرسي ($)',
        'بيع - كلي (€)', 'الربح الصافي ($)',
        'ملاحظات',
    ]
    widths = [5, 13, 24, 10, 15, 20, 32,
              8, 9, 28, 38, 22,
              14, 16, 16, 14,
              11,
              14, 16, 16, 14,
              13, 14,
              22]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    thin = Side(style='thin', color='B8945A')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Header row
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=i, value=h)
        c.font = Font(name='Arial', size=10, bold=True, color=WHITE)
        c.fill = PatternFill('solid', fgColor=GOLD)
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        c.border = border
    ws.row_dimensions[1].height = 52
    ws.freeze_panes = 'G2'

    # Filter rows: skip cancelled
    live_data = [r for r in data if not is_cancelled(r)]

    yellow_fill_obj = PatternFill('solid', fgColor=YELLOW_FILL)
    green_fill_obj = PatternFill('solid', fgColor=GREEN_FILL)

    for row_idx, r in enumerate(live_data, start=2):
        code = r['code']
        section = r['section']
        is_flex = section in FLEX_SECTIONS
        bt = section_type(section)
        default_chairs = chair_count(r) if code.startswith(('WDT-', 'WST-')) else ''
        default_pack = default_packaging(code)
        section_fill = PatternFill('solid', fgColor=SECTION_COLORS.get(section, IVORY))

        # Reference columns (A..L)
        ws.cell(row=row_idx, column=1, value=row_idx - 1)
        ws.cell(row=row_idx, column=2, value=code)
        ws.cell(row=row_idx, column=3, value=section)
        ws.cell(row=row_idx, column=4, value=bt)
        ws.cell(row=row_idx, column=5, value=default_pack)  # NEW: packaging (E)
        ws.cell(row=row_idx, column=6, value='')  # image (F)
        ws.cell(row=row_idx, column=7, value=r['name'])
        ws.cell(row=row_idx, column=8, value=r['pieces'])
        ws.cell(row=row_idx, column=9, value=default_chairs)
        ws.cell(row=row_idx, column=10, value=r['kit'])
        ws.cell(row=row_idx, column=11, value=r['dims'])
        ws.cell(row=row_idx, column=12, value=r['surfaces'])

        # Wholesale prices (M..P) — fillable yellow
        ws.cell(row=row_idx, column=13, value=r['total'] if r['total'] else None)
        ws.cell(row=row_idx, column=14, value=r['big'] if r['big'] else None)
        ws.cell(row=row_idx, column=15, value=r['small'] if r['small'] else None)
        ws.cell(row=row_idx, column=16, value=r['chair'] if r['chair'] else None)

        # Custom markup (Q)
        ws.cell(row=row_idx, column=17, value=None)

        # Formulas for sale prices (R..U)
        # markup used = IF(Q empty, dashboard!B3, Q)
        markup_ref = f"IF(Q{row_idx}=\"\",'لوحة التحكم'!$B$3,Q{row_idx})"

        # New column mapping after adding packaging (F):
        # M=total(13), N=big(14), O=small(15), P=chair(16), Q=markup(17)
        # R=sale_total(18), S=sale_big(19), T=sale_small(20), U=sale_chair(21)
        # V=sale_eur(22), W=profit(23), X=notes(24)
        # I=chairs_count(9)
        if code.startswith('WST-'):
            sale_total_formula = (
                f'=IF(M{row_idx}>0, M{row_idx}*{markup_ref}, '
                f'IF(AND(N{row_idx}>0,P{row_idx}>0,I{row_idx}>0), '
                f'(N{row_idx}+P{row_idx}*I{row_idx})*{markup_ref}, ""))'
            )
        elif code.startswith('WDT-'):
            sale_total_formula = (
                f'=IF(M{row_idx}>0, M{row_idx}*{markup_ref}, '
                f'IF(AND(N{row_idx}>0,P{row_idx}>0,I{row_idx}>0), '
                f'(N{row_idx}+P{row_idx}*I{row_idx})*{markup_ref}, ""))'
            )
        else:
            sale_total_formula = f'=IF(M{row_idx}>0, M{row_idx}*{markup_ref}, "")'

        ws.cell(row=row_idx, column=18, value=sale_total_formula)
        ws.cell(row=row_idx, column=19,
                value=f'=IF(N{row_idx}>0, N{row_idx}*{markup_ref}, "")')
        ws.cell(row=row_idx, column=20,
                value=f'=IF(O{row_idx}>0, O{row_idx}*{markup_ref}, "")')
        ws.cell(row=row_idx, column=21,
                value=f'=IF(P{row_idx}>0, P{row_idx}*{markup_ref}, "")')

        # Sale price in euros
        ws.cell(row=row_idx, column=22,
                value=f"=IF(R{row_idx}=\"\", \"\", R{row_idx}*'لوحة التحكم'!$B$4)")

        # Net profit
        if code.startswith(('WST-', 'WDT-')):
            ws.cell(row=row_idx, column=23, value=(
                f'=IF(R{row_idx}="", "", R{row_idx}-IF(M{row_idx}>0,M{row_idx},'
                f'IF(AND(N{row_idx}>0,P{row_idx}>0,I{row_idx}>0),N{row_idx}+P{row_idx}*I{row_idx},0)))'
            ))
        else:
            ws.cell(row=row_idx, column=23,
                    value=f'=IF(R{row_idx}="", "", R{row_idx}-M{row_idx})')

        # Notes
        ws.cell(row=row_idx, column=24, value=r['notes'] or '')

        # Styling per column
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col)
            cell.font = Font(name='Arial', size=10)
            cell.alignment = Alignment(
                wrap_text=True, vertical='center',
                horizontal='center' if col in (1, 2, 4, 6, 8, 9, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23) else 'right'
            )
            cell.border = border

            if col in (13, 14, 15, 16):  # jumlat yellow
                cell.fill = yellow_fill_obj
                cell.number_format = '"$"#,##0.00'
            elif col == 17:  # custom markup
                cell.fill = yellow_fill_obj
                cell.number_format = '0.00'
            elif col == 9:  # chair count
                cell.fill = yellow_fill_obj
                cell.number_format = '0'
            elif col == 5:  # packaging (yellow)
                cell.fill = yellow_fill_obj
                cell.font = Font(name='Arial', size=10, bold=True, color='0D47A1')
            elif col in (18, 19, 20, 21, 22, 23):  # computed green
                cell.fill = green_fill_obj
                cell.number_format = '"$"#,##0.00' if col != 22 else '"€"#,##0.00'
                cell.font = Font(name='Arial', size=10, bold=True, color='1B5E20')
            elif col == 4:  # buy type
                cell.font = Font(name='Arial', size=10, bold=True,
                                 color='0D47A1' if bt == 'مرن' else '555555')
                cell.fill = section_fill
            elif col == 6:  # image — no fill, no border conflict
                pass
            else:
                cell.fill = section_fill

        ws.row_dimensions[row_idx].height = 100

        # Embed thumbnail (column F now)
        thumb = THUMBS / f'{code}.jpg'
        if thumb.exists():
            try:
                img = XLImage(str(thumb))
                img.width = 125
                img.height = 125
                img.anchor = f'F{row_idx}'
                ws.add_image(img)
            except Exception:
                pass

    # Auto-filter
    last_col = get_column_letter(len(headers))
    last_row = len(live_data) + 1
    ws.auto_filter.ref = f'A1:{last_col}{last_row}'

    # Conditional formatting: zero/empty wholesale → red
    red = PatternFill('solid', fgColor=RED_FILL)
    ws.conditional_formatting.add(
        f'M2:M{last_row}',
        CellIsRule(operator='equal', formula=['0'], fill=red)
    )

    # Data validation (dropdown) for packaging column E
    pack_options = ['عادي', 'متداخل', 'شبكي', 'ينفك', 'متراكم', 'جوه بعض']
    dv = DataValidation(
        type='list',
        formula1=f'"{",".join(pack_options)}"',
        allow_blank=True,
    )
    dv.prompt = 'اختر طريقة التغليف'
    dv.promptTitle = 'طريقة التغليف'
    dv.add(f'E2:E{last_row}')
    ws.add_data_validation(dv)

    return len(live_data)


# =================== Invoice sheet ===================
def build_invoice(wb, product_count):
    ws = wb.create_sheet('فاتورة سريعة')
    ws.sheet_view.rightToLeft = True

    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 14
    ws.column_dimensions['C'].width = 24
    ws.column_dimensions['D'].width = 10
    ws.column_dimensions['E'].width = 16
    ws.column_dimensions['F'].width = 14
    ws.column_dimensions['G'].width = 36

    headers = ['#', 'الكود', 'الاختيار', 'الكمية', 'سعر الوحدة ($)', 'المجموع ($)', 'ملاحظات']
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=i, value=h)
        c.font = Font(name='Arial', size=12, bold=True, color=WHITE)
        c.fill = PatternFill('solid', fgColor=GOLD)
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[1].height = 42
    ws.freeze_panes = 'A2'

    # 20 empty rows for invoice entries
    thin = Side(style='thin', color='B8945A')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    yellow_fill_obj = PatternFill('solid', fgColor=YELLOW_FILL)
    green_fill_obj = PatternFill('solid', fgColor=GREEN_FILL)

    for row_idx in range(2, 22):
        n = row_idx - 1
        ws.cell(row=row_idx, column=1, value=n)
        # B: code input
        ws.cell(row=row_idx, column=2, value='')
        # C: option (dropdown)
        ws.cell(row=row_idx, column=3, value='')
        # D: quantity
        ws.cell(row=row_idx, column=4, value='')
        # E: unit price — lookup from catalog
        # formula: based on option, lookup Q/R/S/T column
        catalog = "'كتالوج الأسعار'"
        formula = (
            f'=IF(B{row_idx}="","",IFERROR('
            f'IF(C{row_idx}="كلي / طقم كامل",VLOOKUP(B{row_idx},{catalog}!B:T,16,FALSE),'
            f'IF(C{row_idx}="قطعة كبيرة",VLOOKUP(B{row_idx},{catalog}!B:T,17,FALSE),'
            f'IF(C{row_idx}="قطعة صغيرة",VLOOKUP(B{row_idx},{catalog}!B:T,18,FALSE),'
            f'IF(C{row_idx}="كرسي واحد",VLOOKUP(B{row_idx},{catalog}!B:T,19,FALSE),'
            f'VLOOKUP(B{row_idx},{catalog}!B:T,16,FALSE))))),""))'
        )
        ws.cell(row=row_idx, column=5, value=formula)
        # F: total = E × D
        ws.cell(row=row_idx, column=6,
                value=f'=IF(OR(E{row_idx}="",D{row_idx}=""),"", E{row_idx}*D{row_idx})')
        # G: notes
        ws.cell(row=row_idx, column=7, value='')

        for col in range(1, 8):
            cell = ws.cell(row=row_idx, column=col)
            cell.font = Font(name='Arial', size=11)
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = border
            if col in (2, 3, 4, 7):
                cell.fill = yellow_fill_obj
            if col in (5, 6):
                cell.fill = green_fill_obj
                cell.number_format = '"$"#,##0.00'
        ws.row_dimensions[row_idx].height = 28

    # Total row
    ws.cell(row=23, column=5, value='المجموع:')
    ws.cell(row=23, column=5).font = Font(name='Arial', size=13, bold=True)
    ws.cell(row=23, column=5).alignment = Alignment(horizontal='left')

    ws.cell(row=23, column=6, value='=SUMIF(F2:F21,">0")')
    ws.cell(row=23, column=6).font = Font(name='Arial', size=14, bold=True, color='1B5E20')
    ws.cell(row=23, column=6).fill = PatternFill('solid', fgColor=GREEN_FILL)
    ws.cell(row=23, column=6).number_format = '"$"#,##0.00'
    ws.cell(row=23, column=6).alignment = Alignment(horizontal='center')
    ws.cell(row=23, column=6).border = border

    ws.row_dimensions[23].height = 32

    # Euro total
    ws.cell(row=24, column=5, value='بـ€:')
    ws.cell(row=24, column=5).font = Font(name='Arial', size=12, bold=True)
    ws.cell(row=24, column=5).alignment = Alignment(horizontal='left')

    ws.cell(row=24, column=6, value="=F23*'لوحة التحكم'!B4")
    ws.cell(row=24, column=6).font = Font(name='Arial', size=13, bold=True, color='0D47A1')
    ws.cell(row=24, column=6).fill = PatternFill('solid', fgColor=LIGHT_BLUE)
    ws.cell(row=24, column=6).number_format = '"€"#,##0.00'
    ws.cell(row=24, column=6).alignment = Alignment(horizontal='center')
    ws.cell(row=24, column=6).border = border
    ws.row_dimensions[24].height = 28

    # Data validation for column C (option)
    dv = DataValidation(
        type="list",
        formula1='"كلي / طقم كامل,قطعة كبيرة,قطعة صغيرة,كرسي واحد"',
        allow_blank=True,
        showDropDown=False
    )
    dv.add('C2:C21')
    ws.add_data_validation(dv)


# =================== Instructions sheet ===================
def build_instructions(wb):
    ws = wb.create_sheet('تعليمات')
    ws.sheet_view.rightToLeft = True
    ws.column_dimensions['A'].width = 28
    ws.column_dimensions['B'].width = 85

    legend = [
        ('كيفية الاستخدام', ''),
        ('', ''),
        ('1. لوحة التحكم', 'غيّر نسبة الربح أو سعر الصرف بس من هناك — كل شي يتعدل تلقائياً.'),
        ('2. كتالوج الأسعار', 'الأعمدة الصفراء تعبيها، الخضراء محسوبة تلقائياً. المنتجات الملغية مش ظاهرة أصلاً.'),
        ('3. فاتورة سريعة', 'اكتب الكود، اختار الاختيار، حط الكمية — السعر والمجموع يحسبوا لحالهم.'),
        ('', ''),
        ('🟡 الأعمدة الصفراء', 'تعبيها بيدك: جملة ($)، عدد الكراسي (لـ WDT/WST فقط)، نسبة ربح خاصة، ملاحظات.'),
        ('🟢 الأعمدة الخضراء', 'محسوبة تلقائياً من الدشبورد. لا تعدلها.'),
        ('', ''),
        ('نوع البيع — ثابت', 'سعر كلي واحد. الزبون يأخذ الطقم كامل بس.'),
        ('نوع البيع — مرن', 'الزبون يقدر يأخذ قطعة من الطقم (الطاولة لحالها، أو كرسي، أو كونسول/مرآة).'),
        ('', ''),
        ('WDT — طاولات طعام', 'عدد الكراسي بالطقم = عدد القطع - 1. السعر الكلي = الطاولة + الكرسي × عدد الكراسي.'),
        ('WST — أطقم كنب', 'ثابت. السعر = الكنبة + الكرسي × عدد الكراسي. (الطاولة بالصورة للعرض فقط).'),
        ('WCN — كونسولات', 'مرن. الزبون يختار: الكلي / الكونسول لحاله / المرآة لحالها.'),
        ('WTB1-3 — طقم 1+3', 'مرن. 3 خيارات: الطقم كامل / طاولة الوسط لحالها / الـ3 جانبيات مع بعض.'),
        ('', ''),
        ('مثال — WDT-001', 'الطاولة $140 + الكرسي $44 × 6 كراسي = $404 جملة. × 2.5 = $1,010 بيع.'),
        ('مثال — WCN-003', 'كونسول $64 + مرآة $35 = $99 جملة. × 2.5 = $248 بيع الاثنين، أو $160 الكونسول لحاله.'),
        ('', ''),
        ('نسبة ربح خاصة', 'لو تريد نسبة مختلفة لمنتج معين، اكتبها بالعمود P (مثلاً 3 للديكور الرخيص).'),
        ('', ''),
        ('العملة', 'كل الأسعار بالدولار الأمريكي ($). اليورو محسوب تلقائياً من سعر الصرف بالدشبورد.'),
    ]

    # Title
    ws['A1'] = 'تعليمات الاستخدام'
    ws['A1'].font = Font(name='Arial', size=18, bold=True, color=WHITE)
    ws['A1'].fill = PatternFill('solid', fgColor=GOLD)
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws.merge_cells('A1:B1')
    ws.row_dimensions[1].height = 36

    for i, (a, b) in enumerate(legend, start=2):
        ws.cell(row=i, column=1, value=a).font = Font(name='Arial', size=12, bold=True)
        ws.cell(row=i, column=2, value=b).font = Font(name='Arial', size=11)
        ws.cell(row=i, column=1).alignment = Alignment(vertical='center')
        ws.cell(row=i, column=2).alignment = Alignment(vertical='center', wrap_text=True)
        ws.row_dimensions[i].height = 26


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = load_input()
    wb = openpyxl.Workbook()

    build_dashboard(wb, data)
    product_count = build_catalog(wb, data)
    build_invoice(wb, product_count)
    build_instructions(wb)

    wb.save(OUT)
    print(f"✓ Saved: {OUT}")
    print(f"  Products (live, after excluding cancelled): {product_count}")


if __name__ == '__main__':
    main()
