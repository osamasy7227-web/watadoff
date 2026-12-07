#!/usr/bin/env python3
"""Inject Google Tag (GTM-P4BJZT27) into the <head> of every HTML page."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GTM_ID = "GTM-P4BJZT27"

MARK_BEGIN = "<!-- gtm:start -->"
MARK_END = "<!-- gtm:end -->"

GTM_BLOCK = f'''{MARK_BEGIN}<script async src="https://www.googletagmanager.com/gtm.js?id={GTM_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GTM_ID}');</script>{MARK_END}'''


def inject(path):
    text = path.read_text(encoding="utf-8")
    # Remove old block if present
    text = re.sub(re.escape(MARK_BEGIN) + r".*?" + re.escape(MARK_END), "", text, flags=re.DOTALL)
    # Inject AFTER charset+viewport so browser sees charset in first 1024 bytes
    # Match <head>...<meta charset>[<meta viewport>] and insert right after
    inject_pattern = re.compile(
        r'(<head[^>]*>\s*<meta\s+charset=["\']?[^"\'>\s]+["\']?\s*/?>\s*'
        r'(?:<meta\s+name=["\']viewport["\'][^>]*>\s*)?)',
        re.IGNORECASE
    )
    new_text, n = inject_pattern.subn(r'\1' + GTM_BLOCK, text, count=1)
    if n == 0:
        # Fallback: inject right after <head>
        new_text = re.sub(r'(<head[^>]*>)', r'\1' + GTM_BLOCK, text, count=1)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
        return True
    return False


def main():
    count = 0
    for p in ROOT.rglob("*.html"):
        rel = p.relative_to(ROOT).as_posix()
        # Skip admin pages (private, no analytics needed)
        if rel.startswith("admin/"):
            continue
        if inject(p):
            count += 1
    print(f"Injected GTM into {count} HTML pages")


if __name__ == "__main__":
    main()
