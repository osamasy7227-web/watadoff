#!/usr/bin/env python3
"""Parse iron furniture dimensions from Excel and output structured JSON.
Each product gets a list of rows: {label, value, dir}
If product dims empty → key is absent (page won't show spec table).
"""
import openpyxl
import re
import json
import sys


XLSX = '/mnt/user-data/uploads/f4b0e596-watadoff-catalog.xlsx'


def norm(s):
    """Normalize Arabic typos and spacing."""
    if not s:
        return ''
    s = str(s)
    # Fix typos: Excel has "لقطر" or "لأبعاد" at line start (missing alef).
    # Use regex with word boundary at start-of-line so we don't corrupt "الأبعاد".
    s = re.sub(r'(?m)^لقطر', 'القطر', s)
    s = re.sub(r'(?m)^لأبعاد', 'الأبعاد', s)
    # Variant: "الابعاد" (no hamza on alef) → "الأبعاد"
    s = s.replace('الابعاد', 'الأبعاد')
    s = re.sub(r'(?m)^لابعاد', 'الأبعاد', s)
    # Normalize × signs
    s = s.replace('x', '×').replace('X', '×').replace('*', '×')
    # Normalize ":" variants (don't eat newlines!)
    s = re.sub(r':[ \t]*', ': ', s)
    # Clean up multi-spaces (tabs/spaces only, not newlines)
    s = re.sub(r'[ \t]+', ' ', s)
    # Break "القطر: 80 سم الارتفاع: 45 سم" into two lines
    # (insert newline before a key that appears mid-line)
    s = re.sub(r'(?<!^)(?<!\n)(الأبعاد|القطر|الارتفاع|الطول|العمق)(?=[ \t]*:)', r'\n\1', s)
    return s.strip()


def ar_num(s):
    """Return string stripped of 'سم' suffix for tight display."""
    return s.replace(' سم', '').replace('سم', '').strip()


def parse_block(block, ordinals=None):
    """Parse a single block of dim text.
    Returns list of rows [(label, value_ltr_string)] for spec table.
    `block` is a bare dim block (no section header above it).
    """
    lines = [norm(l) for l in block.split('\n') if l.strip()]
    if not lines:
        return []

    # Collect each key's values
    diameter_vals = []          # قطر (either single, OR dash-separated 30-38-47, OR multiline)
    size_vals = []              # أبعاد X×Y (possibly multiline)
    height_vals = []            # ارتفاع (possibly multiline)
    length_val = None           # الطول (used for libraries)
    depth_val = None            # العمق

    current_key = None  # when we see "القطر:" alone, next lines are diameter values; etc.

    for line in lines:
        # Direct key: value on same line
        m = re.match(r'^الأبعاد\s*:\s*(.+?)\s*(?:سم)?\s*$', line)
        if m:
            val = m.group(1).strip()
            # could be "80×80 سم" (already stripped) or dimension list - single value
            size_vals.append(val.replace(' سم','').strip())
            current_key = 'size'
            continue
        m = re.match(r'^(?:ال)?قطر\s*:\s*(.+?)\s*(?:سم)?\s*$', line)
        if m:
            val = m.group(1).strip()
            if val:
                diameter_vals.append(val.replace(' سم','').strip())
                current_key = None
            else:
                current_key = 'diameter'  # multiline values follow
            continue
        m = re.match(r'^الارتفاع\s*:\s*(.+?)\s*(?:سم)?\s*$', line)
        if m:
            val = m.group(1).strip()
            if val:
                height_vals.append(val.replace(' سم','').strip())
                current_key = None
            else:
                current_key = 'height'
            continue
        m = re.match(r'^الطول\s*:\s*(.+?)\s*(?:سم)?\s*$', line)
        if m:
            length_val = m.group(1).strip().replace(' سم','').strip()
            current_key = None
            continue
        m = re.match(r'^العمق\s*:\s*(.+?)\s*(?:سم)?\s*$', line)
        if m:
            depth_val = m.group(1).strip().replace(' سم','').strip()
            current_key = None
            continue
        # Lone key (empty line after ":")
        if re.match(r'^الأبعاد\s*:?\s*$', line):
            current_key = 'size'; continue
        if re.match(r'^(?:ال)?قطر\s*:?\s*$', line):
            current_key = 'diameter'; continue
        if re.match(r'^الارتفاع\s*:?\s*$', line):
            current_key = 'height'; continue

        # Bare value line (continuation of current_key)
        # Clean possible leading enumeration ".1 " ".2 " etc
        line_clean = re.sub(r'^\.\d+\s*', '', line).strip()
        line_clean = line_clean.replace(' سم','').replace('سم','').strip()
        if not line_clean:
            continue
        if current_key == 'diameter':
            diameter_vals.append(line_clean)
        elif current_key == 'size':
            size_vals.append(line_clean)
        elif current_key == 'height':
            height_vals.append(line_clean)
        # else: orphan line, skip

    # Handle "30-38-47" (3 diameters in one string) -> expand
    if len(diameter_vals) == 1 and '-' in diameter_vals[0] and '×' not in diameter_vals[0]:
        parts = [p.strip() for p in diameter_vals[0].split('-') if p.strip()]
        if len(parts) > 1 and all(re.match(r'^\d+(\.\d+)?$', p) for p in parts):
            diameter_vals = parts

    # Build rows now
    rows = []

    # Special: single shape + single height
    if len(diameter_vals) == 1 and '×' in diameter_vals[0] and not size_vals and len(height_vals) == 1:
        # Excel typo: "القطر: 60×80" — really dimensions. Treat as rect.
        v = diameter_vals[0]
        m = re.match(r'^(\d+(?:\.\d+)?)\s*×\s*(\d+(?:\.\d+)?)$', v)
        shape = 'مربعة' if (m and m.group(1) == m.group(2)) else 'مستطيلة'
        rows.append(('الشكل', shape))
        rows.append(('الأبعاد', f"{v} سم"))
        rows.append(('الارتفاع', f"{height_vals[0]} سم"))
        return rows
    if len(diameter_vals) == 1 and not size_vals and len(height_vals) == 1:
        # One circular table
        rows.append(('الشكل', 'دائرية'))
        rows.append(('القطر', f"{diameter_vals[0]} سم"))
        rows.append(('الارتفاع', f"{height_vals[0]} سم"))
        return rows
    if len(size_vals) == 1 and not diameter_vals and len(height_vals) == 1:
        v = size_vals[0]
        # shape by looking at values
        m = re.match(r'^(\d+(?:\.\d+)?)\s*×\s*(\d+(?:\.\d+)?)$', v)
        if m and m.group(1) == m.group(2):
            rows.append(('الشكل', 'مربعة'))
        else:
            rows.append(('الشكل', 'مستطيلة'))
        rows.append(('الأبعاد', f"{v} سم"))
        rows.append(('الارتفاع', f"{height_vals[0]} سم"))
        return rows

    # Circular, multiple heights (sets of side tables, variable heights)
    if len(diameter_vals) == 1 and not size_vals and len(height_vals) >= 2:
        ords = ordinals or ['الأولى','الثانية','الثالثة','الرابعة']
        for i, h in enumerate(height_vals):
            rows.append((f"الطاولة {ords[i] if i < len(ords) else str(i+1)}",
                         f"قطر {diameter_vals[0]} × ارتفاع {h} سم"))
        return rows
    # 3 diameters + 3 heights (same count)
    if len(diameter_vals) >= 2 and len(height_vals) == len(diameter_vals) and not size_vals:
        ords = ordinals or ['الأولى','الثانية','الثالثة','الرابعة']
        for i, (d, h) in enumerate(zip(diameter_vals, height_vals)):
            rows.append((f"الطاولة {ords[i] if i < len(ords) else str(i+1)}",
                         f"قطر {d} × ارتفاع {h} سم"))
        return rows
    # 3 sizes + 3 heights (rect sets)
    if len(size_vals) >= 2 and len(height_vals) == len(size_vals) and not diameter_vals:
        ords = ordinals or ['الأولى','الثانية','الثالثة','الرابعة']
        for i, (s, h) in enumerate(zip(size_vals, height_vals)):
            rows.append((f"الطاولة {ords[i] if i < len(ords) else str(i+1)}",
                         f"{s} × ارتفاع {h} سم"))
        return rows
    # Multiple heights for one circular (long side table "فردية طويلة")
    if len(diameter_vals) == 1 and not size_vals and len(height_vals) >= 2:
        # (handled above)
        pass
    # Only diameter (no height) — mirror or clock
    if len(diameter_vals) >= 1 and not size_vals and not height_vals:
        if len(diameter_vals) == 1:
            v = diameter_vals[0]
            if '×' in v:
                # Excel typo again — "القطر: 95×55" is really dims
                m = re.match(r'^(\d+(?:\.\d+)?)\s*×\s*(\d+(?:\.\d+)?)$', v)
                shape = 'مربعة' if (m and m.group(1) == m.group(2)) else 'مستطيلة'
                rows.append(('الشكل', shape))
                rows.append(('الأبعاد', f"{v} سم"))
            else:
                rows.append(('الشكل', 'دائرية'))
                rows.append(('القطر', f"{v} سم"))
        else:
            rows.append(('الشكل', 'دائرية'))
            rows.append(('الأقطار المتوفرة', " / ".join(diameter_vals) + " سم"))
        return rows
    # Only dim (no height) — mirror
    if len(size_vals) >= 1 and not diameter_vals and not height_vals:
        if len(size_vals) == 1:
            m = re.match(r'^(\d+(?:\.\d+)?)\s*×\s*(\d+(?:\.\d+)?)$', size_vals[0])
            if m and m.group(1) == m.group(2):
                rows.append(('الشكل', 'مربعة'))
            else:
                rows.append(('الشكل', 'مستطيلة'))
            rows.append(('الأبعاد', f"{size_vals[0]} سم"))
        else:
            rows.append(('الأحجام المتوفرة', " / ".join(f"{v} سم" for v in size_vals)))
        return rows
    # Library style: length+height+depth
    if length_val and (height_vals or depth_val):
        rows.append(('الطول', f"{length_val} سم"))
        if height_vals:
            rows.append(('الارتفاع', f"{height_vals[0]} سم"))
        if depth_val:
            rows.append(('العمق', f"{depth_val} سم"))
        return rows
    # Lamp or similar: diameter + height
    if len(diameter_vals) == 1 and not size_vals and len(height_vals) == 1:
        # handled
        pass
    # Clock only height (vertical pendulum clocks)
    if not diameter_vals and not size_vals and len(height_vals) == 1:
        rows.append(('الارتفاع', f"{height_vals[0]} سم"))
        return rows

    # Fallback: dump what we have
    if diameter_vals:
        for v in diameter_vals:
            rows.append(('قطر', f"{v} سم"))
    if size_vals:
        for v in size_vals:
            rows.append(('أبعاد', f"{v} سم"))
    if height_vals:
        for v in height_vals:
            rows.append(('ارتفاع', f"{v} سم"))
    return rows


def parse_product(text, code):
    """Parse full dim text (possibly with section headers) into rows for spec table.
    Returns list of (label, value_in_ltr) pairs, or None if empty.
    """
    text = norm(text)
    if not text:
        return None

    # Section-based parsing (الكونسول:/المرآة:/الطاولة الكبيرة:/etc.)
    sections = []
    section_headers = [
        'الكونسول', 'المرآة', 'الطاولة الكبيرة', 'الطاولة الصغيرة',
        'أبعاد الكنبة الثنائية', 'أبعاد الكراسي', 'أبعاد الطاولة',
        'أبعاد المكتبة', 'أبعاد الساعة'
    ]
    # Find any section headers
    pattern = r'^(' + '|'.join(re.escape(h) for h in section_headers) + r')\s*:\s*$'
    lines = text.split('\n')
    current_hdr = None
    current_body = []
    for ln in lines:
        ln_norm = norm(ln)
        mh = re.match(pattern, ln_norm)
        if mh:
            if current_body:
                sections.append((current_hdr, '\n'.join(current_body)))
            current_hdr = mh.group(1)
            current_body = []
        else:
            if ln_norm:
                current_body.append(ln_norm)
    if current_body:
        sections.append((current_hdr, '\n'.join(current_body)))

    rows = []
    if len(sections) == 1 and sections[0][0] is None:
        # No section headers → simple product
        rows = parse_block(sections[0][1])
    elif len(sections) == 1:
        # Single section like "أبعاد الساعة:" → treat as simple
        single_rows = parse_block(sections[0][1])
        # If just dim + nothing else, drop the section header
        rows = single_rows
    else:
        # Multiple sections
        for hdr, body in sections:
            if hdr is None:
                # Orphan lines before any header - skip or add as top rows
                orphan_rows = parse_block(body)
                rows.extend(orphan_rows)
                continue
            # Map section header to simpler label
            if hdr == 'الكونسول':
                piece_label = 'الكونسول'
                ords = ['الأولى','الثانية','الثالثة']
            elif hdr == 'المرآة':
                piece_label = 'المرآة'
                ords = ['الأولى','الثانية']
            elif hdr == 'الطاولة الكبيرة':
                piece_label = 'الطاولة الكبيرة'
                ords = ['الكبيرة']
            elif hdr == 'الطاولة الصغيرة':
                piece_label = 'الطاولة الصغيرة'
                ords = ['الأولى','الثانية','الثالثة']
            elif hdr == 'أبعاد الكنبة الثنائية':
                piece_label = 'الكنبة الثنائية'
                ords = None
            elif hdr == 'أبعاد الكراسي':
                piece_label = 'الكراسي'
                ords = None
            elif hdr == 'أبعاد الطاولة':
                piece_label = 'الطاولة'
                ords = None
            elif hdr == 'أبعاد الساعة':
                piece_label = 'الساعة'
                ords = None
            elif hdr == 'أبعاد المكتبة':
                piece_label = 'المكتبة'
                ords = None
            else:
                piece_label = hdr
                ords = None
            # Parse the body as a unit, then collapse into a single piece row.
            body_rows = parse_block(body, ordinals=ords)
            # Collapse body rows into one combined value
            collapsed = _collapse_rows(piece_label, body_rows)
            rows.extend(collapsed)

    return rows if rows else None


def _collapse_rows(piece_label, rows):
    """Given block rows for one piece (like a console or a mirror), combine them into
    one or a few spec rows.
    """
    if not rows:
        return []
    # If first row is "الشكل" then skip shape and merge diameter/dim + height
    shape = None
    diameter = None
    dim = None
    height = None
    length = None
    depth = None
    extras = []
    for lbl, val in rows:
        if lbl == 'الشكل':
            shape = val
        elif lbl == 'القطر':
            diameter = val
        elif lbl == 'الأبعاد':
            dim = val
        elif lbl == 'الارتفاع':
            height = val
        elif lbl == 'الطول':
            length = val
        elif lbl == 'العمق':
            depth = val
        else:
            extras.append((lbl, val))

    # Build consolidated row
    if diameter and height:
        return [(piece_label, f"قطر {ar_num(diameter)} × ارتفاع {ar_num(height)} سم")]
    if dim and height:
        return [(piece_label, f"{ar_num(dim)} × ارتفاع {ar_num(height)} سم")]
    if diameter and not height:
        return [(piece_label, f"قطر {ar_num(diameter)} سم")]
    if dim and not height:
        return [(piece_label, f"{ar_num(dim)} سم")]
    if length and height and depth:
        return [(piece_label, f"{ar_num(length)} × {ar_num(depth)} × {ar_num(height)} سم")]
    if length and height:
        return [(piece_label, f"{ar_num(length)} × ارتفاع {ar_num(height)} سم")]
    if height and not diameter and not dim:
        return [(piece_label, f"ارتفاع {ar_num(height)} سم")]
    # Multiple heights for 3-piece side tables returned as multiple rows (الطاولة الأولى/الثانية/...)
    if any(lbl.startswith('الطاولة ') for lbl, _ in rows):
        # The block already returned multiple numbered rows; prefix each with piece_label if it makes sense
        if piece_label in ('الطاولة الصغيرة',):
            # Rename to show nesting: "الصغيرة — الأولى"
            return [(f"{piece_label} ({lbl.replace('الطاولة ','')})", val)
                    for lbl, val in rows]
        return rows
    # Fallback: return as-is prefixed
    return [(f"{piece_label} — {lbl}", val) for lbl, val in rows]


def main():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb['كتالوج WATAD']
    out = {}
    for row in ws.iter_rows(values_only=True):
        a, _, c = row
        if a and str(a).startswith('W') and '-' in str(a):
            code = str(a).strip().upper()
            parsed = parse_product(str(c) if c else '', code)
            if parsed:
                out[code] = parsed
    with open('tools/iron_specs.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"Parsed {len(out)} products with dims.")
    # Preview
    for code in list(out.keys())[:10]:
        print(f"\n{code}:")
        for lbl, val in out[code]:
            print(f"  {lbl}  |  {val}")


if __name__ == '__main__':
    main()
