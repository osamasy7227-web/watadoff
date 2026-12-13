#!/usr/bin/env python3
"""Build a pricing workbook for all 84 wood products, grouped by factory then series.

Columns: WATAD code | factory code | name + category | image | factory price | sale price
All prices in USD. Prices left blank for the user to fill in.
"""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from wood_data import PRODUCTS, SERIES, SERIES_ORDER

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils import get_column_letter
from PIL import Image as PILImage

ROOT = Path(__file__).parent.parent
OUT = ROOT / 'tools' / 'wood_pricing.xlsx'
IMG_TMP = Path('/tmp/wood_xlsx_imgs')
IMG_TMP.mkdir(parents=True, exist_ok=True)

FACTORY_FOR = {
    'DOGA': 'Serra Home',
    'LUXURY_PREMIUM': 'Serra Home',
    'GRAND': 'ARGE Mobilya',
    'DELUXE': 'ARGE Mobilya',
    'LUXURY': 'ARGE Mobilya',
    'ICON': 'ARGE Mobilya',
    'YOUNG': 'ARGE Mobilya',
}

CAT_AR = {
    'WB': 'غرفة نوم',
    'WD': 'غرفة طعام',
    'WLB': 'غرفة نوم فاخرة',
    'WLD': 'غرفة طعام فاخرة',
}

# Style helpers
THIN = Side(style='thin', color='CCCCCC')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

def fill(color): return PatternFill('solid', fgColor=color)

# --- Build workbook ---
wb = Workbook()
ws = wb.active
ws.title = 'أسعار الأخشاب'
ws.sheet_view.rightToLeft = True

# Column widths (RTL — col A is leftmost visually but rightmost logically)
widths = {
    'A': 12,   # كود وتد
    'B': 14,   # كود المعمل
    'C': 32,   # اسم و قسم
    'D': 20,   # صورة
    'E': 15,   # سعر المعمل
    'F': 15,   # سعر المبيع
}
for col, w in widths.items():
    ws.column_dimensions[col].width = w

# Resize + embed helper
def prep_image(src_path):
    """Return a path to a small JPG (~160px) for embedding."""
    name = Path(src_path).stem + '.jpg'
    dst = IMG_TMP / name
    if dst.exists(): return str(dst)
    im = PILImage.open(src_path).convert('RGB')
    # Fit within 160x160
    im.thumbnail((160, 160), PILImage.LANCZOS)
    im.save(dst, 'JPEG', quality=80, optimize=True)
    return str(dst)

# Group products by factory then series
factories_order = ['Serra Home', 'ARGE Mobilya']
by_factory = {f: [] for f in factories_order}
for series_key in SERIES_ORDER:
    factory = FACTORY_FOR[series_key]
    series_prods = [p for p in PRODUCTS if p.get('series') == series_key]
    by_factory[factory].append((series_key, series_prods))

row = 1

# Workbook title row
ws.cell(row=row, column=1, value='كتالوج أسعار موبيليا الأخشاب — WATAD وتد').font = Font(size=16, bold=True, color='1A1510')
ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)
ws.cell(row=row, column=1).alignment = Alignment(horizontal='center', vertical='center')
ws.cell(row=row, column=1).fill = fill('FAF7F0')
ws.row_dimensions[row].height = 32
row += 1

# Legend row
ws.cell(row=row, column=1, value='كل الأسعار بالدولار الأميركي (USD) · عبّي خانات «سعر المعمل» و«سعر المبيع»').font = Font(size=10, italic=True, color='7A6F5E')
ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)
ws.cell(row=row, column=1).alignment = Alignment(horizontal='center')
ws.row_dimensions[row].height = 20
row += 1

row += 1  # spacer

for factory in factories_order:
    # Factory banner
    ws.cell(row=row, column=1, value=f'🏭  {factory}').font = Font(size=14, bold=True, color='FFFFFF')
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)
    ws.cell(row=row, column=1).alignment = Alignment(horizontal='center', vertical='center')
    ws.cell(row=row, column=1).fill = fill('1A1510')
    ws.row_dimensions[row].height = 28
    row += 1

    for series_key, prods in by_factory[factory]:
        if not prods: continue
        # Series subheader
        series_ar = SERIES[series_key]['ar']
        ws.cell(row=row, column=1, value=f'— {series_ar} ({len(prods)} قطعة)').font = Font(size=12, bold=True, color='B8945A')
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)
        ws.cell(row=row, column=1).alignment = Alignment(horizontal='center', vertical='center')
        ws.cell(row=row, column=1).fill = fill('F5EEDC')
        ws.row_dimensions[row].height = 22
        row += 1

        # Column headers
        headers = ['كود وتد', 'كود المعمل', 'اسم و قسم المنتج', 'صورة المنتج', 'سعر المعمل ($)', 'سعر المبيع ($)']
        for c, h in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=c, value=h)
            cell.font = Font(size=11, bold=True, color='1A1510')
            cell.fill = fill('EFE6D2')
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = BORDER
        ws.row_dimensions[row].height = 28
        row += 1

        # Product rows
        for p in prods:
            watad_code = p['code']
            # Factory code = the model name (after underscore in folder name)
            folder = p['folder']
            factory_code = folder.split('_', 1)[1] if '_' in folder else folder
            cat_label = CAT_AR.get(p['cat'], p['cat'])
            name_full = f"{cat_label} {factory_code}"  # e.g. "غرفة نوم ORKIDE"

            ws.cell(row=row, column=1, value=watad_code).font = Font(name='Consolas', size=10, bold=True)
            ws.cell(row=row, column=1).alignment = Alignment(horizontal='center', vertical='center')
            ws.cell(row=row, column=1).border = BORDER

            ws.cell(row=row, column=2, value=factory_code).font = Font(size=10, bold=True, color='B8945A')
            ws.cell(row=row, column=2).alignment = Alignment(horizontal='center', vertical='center')
            ws.cell(row=row, column=2).border = BORDER

            ws.cell(row=row, column=3, value=name_full).font = Font(size=10)
            ws.cell(row=row, column=3).alignment = Alignment(horizontal='right', vertical='center')
            ws.cell(row=row, column=3).border = BORDER

            # Image cell — empty but bordered; image placed on top
            ws.cell(row=row, column=4).border = BORDER
            ws.cell(row=row, column=4).alignment = Alignment(horizontal='center', vertical='center')

            # Factory price cell (empty)
            fp_cell = ws.cell(row=row, column=5, value=None)
            fp_cell.alignment = Alignment(horizontal='center', vertical='center')
            fp_cell.border = BORDER
            fp_cell.number_format = '"$"#,##0.00;[Red]-"$"#,##0.00'
            fp_cell.fill = fill('FFF8E0')  # subtle yellow hint — input cell

            # Sale price cell (empty)
            sp_cell = ws.cell(row=row, column=6, value=None)
            sp_cell.alignment = Alignment(horizontal='center', vertical='center')
            sp_cell.border = BORDER
            sp_cell.number_format = '"$"#,##0.00;[Red]-"$"#,##0.00'
            sp_cell.fill = fill('FFF8E0')  # subtle yellow hint — input cell

            # Place image
            first_page = p['pages'][0]
            src = ROOT / 'img' / 'wood' / folder / f'{folder}_{first_page}.jpg'
            if src.exists():
                thumb = prep_image(str(src))
                xl_img = XLImage(thumb)
                # Scale to ~110px tall
                xl_img.width = 110
                xl_img.height = 110
                # Anchor to column D (col index 4) of current row
                xl_img.anchor = f'D{row}'
                ws.add_image(xl_img)
            ws.row_dimensions[row].height = 90
            row += 1

        # Spacer after each series
        row += 1

    # Thick spacer between factories
    row += 2

# Save
wb.save(OUT)
print(f'Saved {OUT}')
print(f'Size: {OUT.stat().st_size / 1024:.1f} KB')
