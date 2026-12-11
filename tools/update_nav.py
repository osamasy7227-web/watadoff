# -*- coding: utf-8 -*-
"""Update navigation across all pages:
1. Rename المجموعات → موبيليا ميتال (and localized equivalents)
2. Add موبيليا أخشاب dropdown after it with 4 sub-categories
3. Update footer links similarly
"""
import os, re, sys
from pathlib import Path

ROOT = Path(__file__).parent.parent

# Language-specific labels
L = {
    "ar": {
        "metal_old": "المجموعات",
        "metal_new": "موبيليا ميتال",
        "wood": "موبيليا أخشاب",
        "wood_subs": [
            ("غرف نوم", "wood.html#WB"),
            ("غرف طعام", "wood.html#WD"),
            ("غرف نوم فاخرة", "wood.html#WLB"),
            ("غرف طعام فاخرة", "wood.html#WLD"),
        ],
    },
    "tr": {
        "metal_old": "Koleksiyonlar",
        "metal_new": "Metal Mobilya",
        "wood": "Ahşap Mobilya",
        "wood_subs": [
            ("Yatak Odaları", "wood.html#WB"),
            ("Yemek Odaları", "wood.html#WD"),
            ("Lüks Yatak Odaları", "wood.html#WLB"),
            ("Lüks Yemek Odaları", "wood.html#WLD"),
        ],
    },
    "en": {
        "metal_old": "Collections",
        "metal_new": "Metal Furniture",
        "wood": "Wood Furniture",
        "wood_subs": [
            ("Bedrooms", "wood.html#WB"),
            ("Dining Rooms", "wood.html#WD"),
            ("Luxury Bedrooms", "wood.html#WLB"),
            ("Luxury Dining Rooms", "wood.html#WLD"),
        ],
    },
}


def detect_lang(filepath: Path) -> str:
    """Detect language from file path and html lang attr."""
    parts = filepath.parts
    if "en" in parts:
        return "en"
    if "tr" in parts:
        return "tr"
    return "ar"


def get_path_prefix(filepath: Path, lang: str) -> str:
    """Return relative prefix to reach site root from filepath."""
    rel = filepath.relative_to(ROOT)
    depth = len(rel.parts) - 1  # subtract filename
    if depth == 0:
        return ""
    return "../" * depth


def build_wood_dropdown(lang: str, path_prefix: str) -> str:
    """Build the wood section dropdown HTML."""
    lab = L[lang]
    items = []
    for name, url in lab["wood_subs"]:
        items.append(f'<a class="dcat" href="{path_prefix}{url}"><span>{name}</span><span class="arr">←</span></a>')
    grid = "".join(items)
    return (
        f'<div class="nav-ddwrap">'
        f'<a class="dropdown-trigger" href="{path_prefix}wood.html" aria-haspopup="true">{lab["wood"]}<span class="caret">▾</span></a>'
        f'<div class="nav-dd"><div class="nav-dd-inner">'
        f'<div class="nav-dd-grid">{grid}</div>'
        f'</div></div></div>'
    )


# Regex patterns for the collections dropdown trigger
# Matches: <div class="nav-ddwrap" id="ddwrap">... up to the closing </div> of the dropdown
# Simpler: just find and replace المجموعات text inside the dropdown-trigger

def update_file(filepath: Path) -> bool:
    """Update a single HTML file. Return True if changed."""
    try:
        original = filepath.read_text(encoding='utf-8')
    except (UnicodeDecodeError, OSError):
        return False

    content = original
    lang = detect_lang(filepath)
    lab = L[lang]
    path_prefix = get_path_prefix(filepath, lang)

    changed_here = False

    # Build the wood dropdown for the "full nav" (home page style)
    wood_dd = build_wood_dropdown(lang, path_prefix)

    # Pattern A: Full dropdown-trigger nav (home page style)
    # Rename المجموعات → موبيليا ميتال in dropdown-trigger (allow extra classes like "on")
    pattern1 = re.compile(
        r'(<a[^>]*class="dropdown-trigger[^"]*"[^>]*>)' + re.escape(lab["metal_old"]) + r'(<span class="caret">)',
        re.DOTALL
    )
    new_content = pattern1.sub(r'\1' + lab["metal_new"] + r'\2', content)
    if new_content != content:
        content = new_content
        changed_here = True

    # Add wood dropdown after the collections nav-ddwrap (only if not already present)
    if f'>{lab["wood"]}<span class="caret">' not in content and f'class="dropdown-trigger' in content and lab["metal_new"] in content:
        # Find the nav-ddwrap that contains موبيليا ميتال, then find its closing </div>
        start_marker = re.search(r'<div class="nav-ddwrap"[^>]*>\s*<a[^>]*class="dropdown-trigger[^"]*"[^>]*>' + re.escape(lab["metal_new"]), content)
        if start_marker:
            start_pos = start_marker.start()
            depth = 0
            end_pos = -1
            tag_re = re.compile(r'<(/?)div\b[^>]*>')
            for m in tag_re.finditer(content, start_pos):
                if m.group(1):  # closing </div>
                    depth -= 1
                    if depth == 0:
                        end_pos = m.end()
                        break
                else:  # opening <div
                    depth += 1
            if end_pos > 0:
                content = content[:end_pos] + wood_dd + content[end_pos:]
                changed_here = True

    # Pattern B: Simple nav (product/category pages)
    # Match <a href="...collections.html">المجموعات</a>
    # Replace with the two links: metal + wood
    simple_pattern = re.compile(
        r'(<a href="([^"]*collections\.html)"[^>]*>)' + re.escape(lab["metal_old"]) + r'(</a>)',
        re.DOTALL
    )
    def replace_simple(m):
        opening_a = m.group(1)
        href = m.group(2)
        closing_a = m.group(3)
        # Derive wood.html path from the collections.html href
        wood_href = href.replace('collections.html', 'wood.html')
        return (
            f'{opening_a}{lab["metal_new"]}{closing_a}'
            f'<a href="{wood_href}">{lab["wood"]}</a>'
        )
    new_content = simple_pattern.sub(replace_simple, content)
    if new_content != content:
        content = new_content
        changed_here = True

    # Pattern C: Footer link "المجموعات" → "موبيليا ميتال" (in footer sections too)
    # These are typically <a href="collections.html">المجموعات</a> in footers
    # Already handled by Pattern B above

    if content != original:
        filepath.write_text(content, encoding='utf-8')
        return True
    return False


def main():
    # Process ALL .html files in the project
    html_files = []
    for root, dirs, files in os.walk(ROOT):
        # Skip node_modules, .git, tools
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'tools', 'admin')]
        for f in files:
            if f.endswith('.html'):
                html_files.append(Path(root) / f)

    changed = 0
    skipped = 0
    for fp in html_files:
        try:
            if update_file(fp):
                changed += 1
            else:
                skipped += 1
        except Exception as e:
            print(f"✗ {fp.relative_to(ROOT)}: {e}")

    print(f"✅ Updated: {changed} files, skipped: {skipped} files")


if __name__ == "__main__":
    main()
