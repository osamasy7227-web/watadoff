#!/usr/bin/env python3
"""
Insert a "Blog / المدونة / Blog" link into the main nav of every page,
positioned right before the "About" link. Handles all 3 languages and all depths.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Patterns: (lang, "about" link pattern, blog link to insert)
PATTERNS = [
    ("ar", "من نحن"),
    ("en", "About"),
    ("tr", "Hakkımızda"),
]

LABELS = {"ar": "المدونة", "en": "Blog", "tr": "Blog"}


def fix(path):
    text = path.read_text(encoding="utf-8")
    # If a blog link is already in the nav, skip
    if re.search(r'<a[^>]+href="[^"]*blog/(?:index\.html)?"[^>]*>', text):
        return False

    # Match <a href="(.../)about.html" ...>LABEL</a>
    # and prepend <a href="(.../)blog/index.html">BLOG_LABEL</a>
    def replace(m):
        full = m.group(0)
        prefix = m.group(1) or ""
        label_ar = m.group(2)
        # Determine language from label
        lang = "ar"
        for lg, lbl in PATTERNS:
            if lbl == label_ar:
                lang = lg
                break
        blog_href = f'{prefix}blog/index.html'
        blog_link = f'<a href="{blog_href}">{LABELS[lang]}</a>'
        return blog_link + full

    # Match "about.html" with optional leading path prefix (e.g., "../" or "../en/")
    pattern = re.compile(r'<a\s+href="([^"]*?)about\.html"[^>]*>(من نحن|About|Hakkımızda)</a>')
    new_text, n = pattern.subn(replace, text, count=1)
    if n > 0 and new_text != text:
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
    print(f"Added blog link to nav in {count} HTML pages")


if __name__ == "__main__":
    main()
