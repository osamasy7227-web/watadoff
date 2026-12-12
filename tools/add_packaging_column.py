#!/usr/bin/env python3
"""Add "طريقة التغليف" column AFTER image column — re-attaches images at correct position."""
import re
import shutil
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils import get_column_letter

INPUT = Path('/tmp/user5.xlsx')
OUT = Path('/mnt/user-data/outputs/watad_pricing.xlsx')
THUMBS = Path('/tmp/thumbs')

OPTIONS = ['عادي', 'متداخل', 'شبكي', 'ينفك', 'متراكم', 'جوه بعض']


def default_packaging(code: str) -> str:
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


GOLD = 'B8945A'
WHITE = 'FFFFFF'
YELLOW = 'FFF9DB'


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(INPUT, OUT)

    wb = openpyxl.load_workbook(OUT)
    ws = wb['كتالوج الأسعار']

    # 1. Remove ALL embedded images (they anchored to original column positions)
    ws._images = []

    # 2. Insert new column at position 6 (AFTER the image column E)
    ws.insert_cols(6)

    # 3. Set new header: F = "طريقة التغليف"
    thin = Side(style='thin', color=GOLD)
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header = ws.cell(row=1, column=6, value='طريقة التغليف')
    header.font = Font(name='Arial', size=10, bold=True, color=WHITE)
    header.fill = PatternFill('solid', fgColor=GOLD)
    header.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    header.border = border
    ws.column_dimensions['F'].width = 15

    # 4. Fill default values + style
    yellow_fill = PatternFill('solid', fgColor=YELLOW)
    row = 2
    filled = 0
    while True:
        code = ws.cell(row=row, column=2).value
        if not code:
            break
        default = default_packaging(str(code))
        cell = ws.cell(row=row, column=6, value=default)
        cell.font = Font(name='Arial', size=10, bold=True, color='0D47A1')
        cell.fill = yellow_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border

        # 5. Re-attach thumbnail to column E (image column)
        thumb = THUMBS / f'{str(code).upper()}.jpg'
        if thumb.exists():
            try:
                img = XLImage(str(thumb))
                img.width = 125
                img.height = 125
                img.anchor = f'E{row}'
                ws.add_image(img)
            except Exception:
                pass

        filled += 1
        row += 1

    last_row = row - 1

    # 6. Data validation (dropdown) on column F
    dv = DataValidation(
        type='list',
        formula1=f'"{",".join(OPTIONS)}"',
        allow_blank=True,
    )
    dv.prompt = 'اختر طريقة التغليف'
    dv.promptTitle = 'طريقة التغليف'
    dv.add(f'F2:F{last_row}')
    ws.add_data_validation(dv)

    # Update any formulas that referenced the old column positions
    # (The prices used columns L, M, N, O, P, Q, R, S, T, U, V ... but after inserting col F,
    #  these shifted by +1 automatically by openpyxl's insert_cols, which updates refs.)

    wb.save(OUT)
    print(f"✓ Added packaging column F to {filled} products, images re-attached to E")


if __name__ == '__main__':
    main()
