#!/usr/bin/env python3
"""Compute CBM (volume in m³) for each product based on:
  - Packaging method (column E)
  - Dimensions (iron_specs.json)
  - Pieces/chair count

Packaging rules:
  - عادي: L × W × H + 2cm padding each side
  - متداخل: largest piece volume + 10% for nested smalls
  - شبكي: sum of all piece volumes
  - ينفك (WDT Diamond): flat packed top + 15cm for legs
  - متراكم (WST): piece volume × stacked pieces (stacked height)
  - جوه بعض (WCN): console volume + 5% for mirror inside

Adds column at position 7 (after image column F): "الحجم m³"
"""
import json
import re
import shutil
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

INPUT = Path('/mnt/user-data/outputs/watad_pricing.xlsx')  # current file
OUT = Path('/mnt/user-data/outputs/watad_pricing.xlsx')
SPECS_PATH = Path('/home/claude/watadoff/tools/iron_specs.json')


def parse_dim(spec_text):
    """Extract first number from a dimension string like '80 سم'."""
    m = re.search(r'(\d+(?:\.\d+)?)', str(spec_text))
    return float(m.group(1)) if m else None


def parse_rect(spec_text):
    """Extract 'W×H' like '96×70 سم' → (96, 70)."""
    m = re.search(r'(\d+(?:\.\d+)?)\s*[×xX*]\s*(\d+(?:\.\d+)?)', str(spec_text))
    if m:
        return float(m.group(1)), float(m.group(2))
    return None, None


def get_piece_dims_cm(specs):
    """Return list of (w, d, h) in cm for each piece in this product."""
    if not specs:
        return []
    pieces = []
    # Split into logical pieces (each might have shape/dim/height sections)
    # Simple scan: build one piece from الشكل, القطر|الأبعاد, الارتفاع
    shape = None
    width = depth = height = None
    diameter = None
    length = None
    for label, value in specs:
        label_txt = str(label).strip()
        val_txt = str(value).strip()
        if label_txt == 'الشكل':
            if shape is not None and (diameter or (width and depth) or length):
                # Save previous piece
                pieces.append(_make_piece(shape, diameter, width, depth, length, height))
                diameter = width = depth = length = height = None
            shape = val_txt
        elif 'القطر' in label_txt or label_txt == 'قطر':
            diameter = parse_dim(val_txt)
        elif 'الأبعاد' in label_txt or 'أبعاد' in label_txt:
            w, d = parse_rect(val_txt)
            if w and d:
                width, depth = w, d
            else:
                dim = parse_dim(val_txt)
                if dim:
                    width = depth = dim
        elif 'الطول' in label_txt or label_txt == 'طول':
            length = parse_dim(val_txt)
        elif 'العمق' in label_txt or label_txt == 'عمق':
            depth = parse_dim(val_txt)
        elif 'الارتفاع' in label_txt or label_txt == 'ارتفاع':
            height = parse_dim(val_txt)
        elif label_txt.startswith(('الطاولة ', 'الكونسول', 'المرآة', 'الكنبة',
                                    'الكراسي', 'الكرسي')):
            # Multi-piece: parse combined value like "قطر 80 × ارتفاع 50 سم"
            # or "120×37 × ارتفاع 80 سم"
            # We split and re-parse
            if 'قطر' in val_txt:
                dnum = parse_dim(val_txt.split('قطر', 1)[-1])
                diameter = dnum
            # width×depth
            m = re.search(r'(\d+(?:\.\d+)?)[×xX*](\d+(?:\.\d+)?)', val_txt)
            if m:
                width = float(m.group(1))
                depth = float(m.group(2))
            # Height
            m = re.search(r'ارتفاع\s*(\d+(?:\.\d+)?)', val_txt)
            if m:
                height = float(m.group(1))
            if diameter or (width and depth):
                pieces.append(_make_piece(None, diameter, width, depth, length, height))
                diameter = width = depth = length = height = None
    # Final piece
    if shape or diameter or (width and depth) or length:
        pieces.append(_make_piece(shape, diameter, width, depth, length, height))
    return [p for p in pieces if p]


def _make_piece(shape, diameter, width, depth, length, height):
    """Return (w, d, h) in cm."""
    h = height or 40  # default height if not given
    if diameter:
        return (diameter, diameter, h)
    if length and depth:
        return (length, depth, h)
    if width and depth:
        return (width, depth, h)
    if width:
        return (width, width, h)
    return None


def cbm_for_product(code, pack_method, pieces_dims, pieces_count, chairs_count):
    """Compute final CBM based on packaging method.
    Returns CBM (m³), rounded to 3 decimals.
    """
    PAD_CM = 2  # 2cm padding each direction
    if not pieces_dims:
        return _fallback_cbm(code, pack_method, pieces_count, chairs_count)

    # Single piece volume: (w+2*PAD) × (d+2*PAD) × (h+2*PAD) / 1,000,000
    def vol_cm3(piece, extra_pad=0):
        if not piece: return 0
        w, d, h = piece
        pw = w + 2 * (PAD_CM + extra_pad)
        pd = d + 2 * (PAD_CM + extra_pad)
        ph = h + 2 * (PAD_CM + extra_pad)
        return pw * pd * ph

    primary = pieces_dims[0]
    if not primary:
        return _fallback_cbm(code, pack_method, pieces_count, chairs_count)

    pack = (pack_method or 'عادي').strip()

    if pack == 'عادي':
        total_cm3 = sum(vol_cm3(p) for p in pieces_dims)
    elif pack == 'متداخل':
        # Largest piece + 10% for the smaller ones inside
        largest = max(pieces_dims, key=lambda p: p[0]*p[1]*p[2] if p else 0)
        total_cm3 = vol_cm3(largest) * 1.10
    elif pack == 'شبكي':
        total_cm3 = sum(vol_cm3(p) for p in pieces_dims)
    elif pack == 'ينفك':
        # WDT: flat pack — top surface + 15cm for legs
        w, d, h = primary
        total_cm3 = (w + 2*PAD_CM) * (d + 2*PAD_CM) * (15 + 2*PAD_CM)
        # + chairs (each piece its own)
        if chairs_count and len(pieces_dims) > 1:
            chair = pieces_dims[1] if len(pieces_dims) > 1 else primary
            # Each chair ~ 50×50×90 default
            chair = chair if chair else (50, 50, 90)
            total_cm3 += vol_cm3(chair) * chairs_count
        elif chairs_count:
            # Default chair
            total_cm3 += (50+4) * (50+4) * (90+4) * chairs_count
    elif pack == 'متراكم':
        # Sofa set: pieces stack height-wise
        w, d, h = primary
        stacks = max(1, int(chairs_count) + 1 if chairs_count else 1)
        total_cm3 = (w + 2*PAD_CM) * (d + 2*PAD_CM) * (h * stacks + 2*PAD_CM)
    elif pack == 'جوه بعض':
        # WCN: mirror inside console
        total_cm3 = vol_cm3(primary) * 1.05
    else:
        total_cm3 = sum(vol_cm3(p) for p in pieces_dims)

    cbm = total_cm3 / 1_000_000
    return round(cbm, 3)


def _fallback_cbm(code, pack_method, pieces_count, chairs_count):
    """Rough estimate when no dims available."""
    c = code.upper()
    if c.startswith('WDT-'): return 2.5
    if c.startswith('WST-'): return 3.0
    if c.startswith('WCN-'): return 0.5
    if c.startswith('WCH-'): return 0.3
    if c.startswith('WMR-'): return 0.15
    if c.startswith('WCL-'): return 0.10
    if c.startswith('WDC-'): return 0.05
    if c.startswith('WTV-'): return 0.5
    if c.startswith('WSW-'): return 0.6
    if c.startswith('WTR-'): return 0.2
    if c.startswith('WSH-'): return 0.4
    if c.startswith('WLM-'): return 0.3
    return 0.3


def main():
    specs = json.loads(SPECS_PATH.read_text(encoding='utf-8'))
    specs = {k.upper(): v for k, v in specs.items()}

    wb = openpyxl.load_workbook(INPUT)
    ws = wb['كتالوج الأسعار']

    # Insert new column at position 7 (after image column F)
    ws.insert_cols(7)

    GOLD = 'B8945A'
    WHITE = 'FFFFFF'
    LIGHT = 'E3F2FD'
    thin = Side(style='thin', color=GOLD)
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Header
    hdr = ws.cell(row=1, column=7, value='الحجم m³')
    hdr.font = Font(name='Arial', size=10, bold=True, color=WHITE)
    hdr.fill = PatternFill('solid', fgColor=GOLD)
    hdr.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    hdr.border = border
    ws.column_dimensions['G'].width = 12

    light_fill = PatternFill('solid', fgColor=LIGHT)
    row = 2
    computed = 0
    while True:
        code = ws.cell(row=row, column=2).value
        if not code: break
        code_u = str(code).upper()
        pack = ws.cell(row=row, column=5).value
        # chairs_count column shifted +1 by insert (was col 9, now col 10)
        chairs = ws.cell(row=row, column=10).value or 0
        pieces_count = ws.cell(row=row, column=9).value or 1
        try: chairs = int(chairs)
        except: chairs = 0
        try: pieces_count = int(pieces_count)
        except: pieces_count = 1

        pdims = get_piece_dims_cm(specs.get(code_u, []))
        cbm = cbm_for_product(code_u, pack, pdims, pieces_count, chairs)

        cell = ws.cell(row=row, column=7, value=cbm)
        cell.font = Font(name='Arial', size=10, bold=True, color='0D47A1')
        cell.fill = light_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border
        cell.number_format = '0.000'
        computed += 1
        row += 1

    wb.save(OUT)
    print(f"✓ Added CBM column G to {computed} products")


if __name__ == '__main__':
    main()
