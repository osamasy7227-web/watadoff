#!/usr/bin/env python3
"""Remove 'المقاسات حسب الموديل — تواصل عبر واتساب' (and its TR/EN variants)
from every window.P JSON on every HTML page.

The line appears inside p.desc.feats arrays.
"""
import re
import json
from pathlib import Path

ROOT = Path('/home/claude/watadoff')

PATTERNS = [
    'المقاسات حسب الموديل — تواصل عبر واتساب',
    'المقاسات حسب الموديل — تواصل عبر واتس',
    'Ölçüler modele göre — WhatsApp ile iletişim',
    'Ölçüler modele göre — WhatsApp’tan iletişim',
    'Dimensions per model — contact via WhatsApp',
]


def strip_from_feats(feats):
    if not isinstance(feats, list):
        return feats, False
    changed = False
    out = []
    for f in feats:
        if any(p in str(f) for p in PATTERNS):
            changed = True
            continue
        out.append(f)
    return out, changed


def process_file(path):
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
    any_change = False
    for p in data:
        desc = p.get('desc')
        if not desc:
            continue
        feats = desc.get('feats')
        if not feats:
            continue
        new_feats, ch = strip_from_feats(feats)
        if ch:
            desc['feats'] = new_feats
            any_change = True

    if not any_change:
        return False
    new_json = json.dumps(data, ensure_ascii=False)
    new_html = html[:m.start(2)] + new_json + html[m.end(2):]
    path.write_text(new_html, encoding='utf-8')
    return True


def main():
    count = 0
    for html_file in ROOT.rglob('*.html'):
        if '__pycache__' in str(html_file):
            continue
        if process_file(html_file):
            count += 1
    print(f"Cleaned {count} files")


if __name__ == '__main__':
    main()
