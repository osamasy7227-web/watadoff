#!/usr/bin/env python3
"""Extract wholesale prices from the user's final xlsx and compute sale prices (€).

Rule:
  sale_price_EUR = wholesale_USD × 2.6 × 0.93

For flexible products (WDT, WCN, WTB1-3), also compute sub-component sale prices.
"""
import json
import openpyxl
from pathlib import Path

INPUT = '/tmp/user5.xlsx'   # last user file
OUT = Path('/home/claude/watadoff/tools/sale_prices.json')

MARKUP = 2.6
USD_TO_EUR = 0.93

# Cancelled products — excluded entirely
CANCELLED = {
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
}


def to_eur(usd):
    """Round to nearest €5 for a clean price tag."""
    if usd is None or usd == 0:
        return None
    raw = usd * MARKUP * USD_TO_EUR
    # Round to nearest 5
    return int(round(raw / 5.0) * 5)


def main():
    wb = openpyxl.load_workbook(INPUT, data_only=True)
    ws = wb['كتالوج الأسعار']

    prices = {}
    cancelled_found = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        code = row[1]
        if not code:
            continue
        code_u = code.upper()
        if code_u in CANCELLED:
            cancelled_found.append(code_u)
            continue

        section = row[2]
        pieces = row[6]
        chairs = row[7]
        total = row[11]
        big = row[12]
        small = row[13]
        chair = row[14]

        entry = {
            'code': code_u,
            'section': section,
            'type': 'مرن' if section in ('طاولات طعام', 'كونسولات', 'طقم 1+3 (وسط + 3 جانبية)') else 'ثابت',
            'pieces': pieces,
            'chairs': chairs,
        }

        # Compute total wholesale if needed for WDT/WST
        if total is None and big and chair and chairs:
            total = big + chair * chairs

        entry['sale_total_eur'] = to_eur(total)
        entry['sale_big_eur'] = to_eur(big) if big else None
        entry['sale_small_eur'] = to_eur(small) if small else None
        entry['sale_chair_eur'] = to_eur(chair) if chair else None
        entry['wholesale_total_usd'] = total
        prices[code_u] = entry

    OUT.write_text(json.dumps(prices, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"✓ Extracted {len(prices)} prices")
    print(f"  Cancelled (excluded): {len(cancelled_found)}")
    # Samples
    for code in ('WTB1-001', 'WTB1-3-001', 'WDT-001', 'WST-001', 'WCN-003', 'WMR-001'):
        if code in prices:
            p = prices[code]
            print(f"\n  {code} [{p['type']}]:")
            print(f"    Total: €{p['sale_total_eur']}  (wholesale ${p['wholesale_total_usd']})")
            if p['sale_big_eur']:
                print(f"    Big:   €{p['sale_big_eur']}")
            if p['sale_small_eur']:
                print(f"    Small: €{p['sale_small_eur']}")
            if p['sale_chair_eur']:
                print(f"    Chair: €{p['sale_chair_eur']}")


if __name__ == '__main__':
    main()
