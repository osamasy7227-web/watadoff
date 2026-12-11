# -*- coding: utf-8 -*-
"""Polish v2: update footers + meta titles/descriptions across all pages.
- Replace footer "المجموعات" with "موبيليا ميتال" + add "موبيليا أخشاب" section
- Replace meta: "أثاث معدني فاخر" → "أثاث منزلي فاخر"
- "شحن عبر أوروبا" / similar → worldwide
- Localize for tr/en too
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent

# Wood section links by language
WOOD_LINKS = {
    "ar": [
        ("غرف نوم", "wood.html#WB"),
        ("غرف طعام", "wood.html#WD"),
        ("غرف نوم فاخرة", "wood.html#WLB"),
        ("غرف طعام فاخرة", "wood.html#WLD"),
    ],
    "tr": [
        ("Yatak Odaları", "wood.html#WB"),
        ("Yemek Odaları", "wood.html#WD"),
        ("Lüks Yatak Odaları", "wood.html#WLB"),
        ("Lüks Yemek Odaları", "wood.html#WLD"),
    ],
    "en": [
        ("Bedrooms", "wood.html#WB"),
        ("Dining Rooms", "wood.html#WD"),
        ("Luxury Bedrooms", "wood.html#WLB"),
        ("Luxury Dining Rooms", "wood.html#WLD"),
    ],
}

L = {
    "ar": {
        "footer_old": "المجموعات",
        "footer_metal": "موبيليا ميتال",
        "footer_wood": "موبيليا أخشاب",
        "meta_subs": [
            ("أثاث معدني فاخر من إسطنبول", "أثاث منزلي فاخر من إسطنبول"),
            ("أثاث معدني", "أثاث منزلي"),
            ("تُشحن لكل أوروبا", "تُشحن لكل دول العالم"),
            ("شحن لكل أوروبا", "شحن لكل دول العالم"),
            ("شحن لأوروبا", "شحن لكل دول العالم"),
        ],
    },
    "tr": {
        "footer_old": "Koleksiyonlarımız",
        "footer_metal": "Metal Mobilya",
        "footer_wood": "Ahşap Mobilya",
        "meta_subs": [
            ("Lüks Metal Mobilya", "Lüks Ev Mobilyaları"),
            ("lüks metal mobilya", "lüks ev mobilyaları"),
            ("Avrupa'ya kargo", "Dünya geneli kargo"),
        ],
    },
    "en": {
        "footer_old": "Our Collections",
        "footer_metal": "Metal Furniture",
        "footer_wood": "Wood Furniture",
        "meta_subs": [
            ("Luxury Metal Furniture from Istanbul", "Luxury Home Furniture from Istanbul"),
            ("luxury metal furniture from Istanbul", "luxury home furniture from Istanbul"),
            ("Europe-wide shipping", "Worldwide shipping"),
            ("shipped across Europe", "shipped worldwide"),
        ],
    },
}


def detect_lang(fp: Path) -> str:
    parts = fp.parts
    if "en" in parts:
        return "en"
    if "tr" in parts:
        return "tr"
    return "ar"


def get_path_prefix(fp: Path) -> str:
    """Return relative prefix to reach the lang root."""
    rel = fp.relative_to(ROOT)
    parts = rel.parts
    depth = len(parts) - 1
    if depth == 0:
        return ""
    return "../" * depth


def build_wood_section(lang, prefix):
    links = WOOD_LINKS[lang]
    html = f'<div><h3>{L[lang]["footer_wood"]}</h3><div class="flinks">'
    html += "".join(f'<a href="{prefix}{href}">{name}</a>' for name, href in links)
    html += '</div></div>'
    return html


def update_file(fp: Path) -> bool:
    try:
        original = fp.read_text(encoding='utf-8')
    except (UnicodeDecodeError, OSError):
        return False

    content = original
    lang = detect_lang(fp)
    lab = L[lang]
    prefix = get_path_prefix(fp)

    # 1. Replace footer h3 heading + optionally add wood section
    # Pattern: <h3>{footer_old}</h3><div class="flinks">...13 links...</div></div>
    # followed by </div> for the outer "div" wrapping that section
    footer_h3_pattern = re.compile(
        r'<h3>' + re.escape(lab["footer_old"]) + r'</h3>(<div class="flinks">.*?</div>)</div>',
        re.DOTALL
    )
    def replace_footer(m):
        flinks = m.group(1)
        wood_section = build_wood_section(lang, prefix)
        return f'<h3>{lab["footer_metal"]}</h3>{flinks}</div>{wood_section}'
    new_content = footer_h3_pattern.sub(replace_footer, content, count=1)
    if new_content != content:
        content = new_content

    # 2. Apply meta substitutions (title, description, og:*, keywords)
    for old, new in lab["meta_subs"]:
        content = content.replace(old, new)

    if content != original:
        fp.write_text(content, encoding='utf-8')
        return True
    return False


def main():
    html_files = []
    for root, dirs, files in __import__('os').walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'tools', 'admin')]
        for f in files:
            if f.endswith('.html'):
                html_files.append(Path(root) / f)

    changed = 0
    for fp in html_files:
        try:
            if update_file(fp):
                changed += 1
        except Exception as e:
            print(f"✗ {fp.relative_to(ROOT)}: {e}")

    print(f"✅ Updated {changed} files")


if __name__ == "__main__":
    main()
