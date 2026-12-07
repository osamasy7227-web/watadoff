#!/usr/bin/env python3
"""
Ensure <meta charset="utf-8"> appears in the first few bytes after <head>,
before any injected scripts. Browsers only scan the first ~1024 bytes to
detect encoding, so pixel/analytics blocks pushed charset too far down.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHARSET = '<meta charset="utf-8">'
VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1">'


def fix(path):
    text = path.read_text(encoding="utf-8")
    # Remove any existing charset/viewport meta anywhere in the head
    text = re.sub(r'<meta\s+charset=["\']?[^"\'>\s]+["\']?\s*/?>\s*', '', text, count=1)
    text = re.sub(r'<meta\s+name=["\']viewport["\'][^>]*>\s*', '', text, count=1)
    # Reinsert them immediately after <head> (before any scripts/tags)
    new_text = re.sub(r'(<head[^>]*>)', r'\1' + CHARSET + VIEWPORT, text, count=1)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
        return True
    return False


def main():
    count = 0
    for p in ROOT.rglob("*.html"):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith("admin/"):
            continue
        if fix(p):
            count += 1
    print(f"Fixed charset order in {count} HTML pages")


if __name__ == "__main__":
    main()
