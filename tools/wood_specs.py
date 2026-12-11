# -*- coding: utf-8 -*-
"""Wood product dimensions extracted from Serra Home 2026 catalog.
Verified against PDF spec tables for each product (W × D × H in cm).
"""

PART_LABELS = {
    "ar": {
        "wardrobe_6": "الدولاب (6 أبواب)",
        "wardrobe_sliding": "الدولاب السرغيلي (منزلق)",
        "dresser": "الشفونير (التسريحة)",
        "nightstand": "الكومودينو",
        "headboard": "رأس السرير",
        "table": "طاولة الطعام",
        "chair": "الكرسي",
        "sideboard": "البوفيه (الكونسول)",
        "tv_unit": "طاولة التلفزيون",
    },
    "tr": {
        "wardrobe_6": "6 Kapılı Dolap",
        "wardrobe_sliding": "Sürgülü Dolap",
        "dresser": "Şifonyer",
        "nightstand": "Komodin",
        "headboard": "Başlık",
        "table": "Yemek Masası",
        "chair": "Sandalye",
        "sideboard": "Konsol",
        "tv_unit": "TV Ünitesi",
    },
    "en": {
        "wardrobe_6": "6-Door Wardrobe",
        "wardrobe_sliding": "Sliding Wardrobe",
        "dresser": "Dresser",
        "nightstand": "Nightstand",
        "headboard": "Headboard",
        "table": "Dining Table",
        "chair": "Chair",
        "sideboard": "Sideboard",
        "tv_unit": "TV Unit",
    },
}


def _wb(dresser_w):
    """Standard bedroom pattern with configurable dresser width."""
    return [
        {"part": "wardrobe_6", "w": "240", "d": "56.5", "h": "217"},
        {"part": "dresser", "w": dresser_w, "d": "42", "h": "82+80"},
        {"part": "nightstand", "w": "58", "d": "42", "h": "53"},
        {"part": "headboard", "w": "170", "d": None, "h": "130"},
    ]


def _wd(sideboard_w):
    """Standard dining pattern."""
    return [
        {"part": "sideboard", "w": sideboard_w, "d": "41.5", "h": "90"},
        {"part": "tv_unit", "w": "180", "d": "41.5", "h": "60"},
        {"part": "table", "w": "150+35", "d": "80+80", "h": "77"},
    ]


SPECS_BY_CODE = {
    # Standard bedrooms (WB) — dresser width varies 120 vs 122
    "WB-001": _wb("120"),
    "WB-002": _wb("122"),
    "WB-003": _wb("120"),
    "WB-004": _wb("120"),
    "WB-005": _wb("120"),
    "WB-006": _wb("120"),
    "WB-007": _wb("122"),
    "WB-008": _wb("122"),
    "WB-009": _wb("122"),
    "WB-010": _wb("122"),
    "WB-011": _wb("122"),
    "WB-012": _wb("122"),
    "WB-013": _wb("122"),
    "WB-014": _wb("122"),
    "WB-015": _wb("122"),

    # Standard dining (WD) — sideboard 184 for early models (ORKIDE, PAPATYA), 180 for rest
    "WD-001": _wd("184"),  # ORKIDE
    "WD-002": _wd("180"),  # LILYUM
    "WD-003": _wd("184"),  # PAPATYA
    "WD-004": _wd("180"),  # DEFNE/MANOLYA
    "WD-005": _wd("180"),  # MENEKSE
    "WD-006": _wd("180"),  # BEGONYA
    "WD-007": _wd("180"),  # AKASYA
    "WD-008": _wd("184"),  # LORA
    "WD-009": _wd("184"),  # ROSSO-TESLA

    # Luxury bedrooms (WLB) — individually verified from PDF
    "WLB-001": [  # HIRA
        {"part": "wardrobe_6", "w": "240", "d": "65", "h": "217"},
        {"part": "wardrobe_sliding", "w": "241", "d": "57", "h": "217"},
        {"part": "dresser", "w": "130", "d": "42", "h": "82+70"},
        {"part": "nightstand", "w": "58", "d": "43", "h": "50"},
        {"part": "headboard", "w": "170", "d": None, "h": "158"},
    ],
    "WLB-002": [  # ICON (Gold + Krom combined)
        {"part": "wardrobe_6", "w": "240", "d": "65", "h": "217"},
        {"part": "wardrobe_sliding", "w": "240", "d": "57", "h": "217"},
        {"part": "dresser", "w": "125", "d": "44", "h": "85+90"},
        {"part": "nightstand", "w": "58", "d": "43", "h": "51"},
        {"part": "headboard", "w": "170", "d": None, "h": "158"},
    ],
    "WLB-003": [  # LINA (Gold + Krom combined, no sliding)
        {"part": "wardrobe_6", "w": "241", "d": "57", "h": "217"},
        {"part": "dresser", "w": "130", "d": "42", "h": "82+70"},
        {"part": "nightstand", "w": "58", "d": "43", "h": "46"},
        {"part": "headboard", "w": "170", "d": None, "h": "158"},
    ],
    "WLB-004": [  # IRONY
        {"part": "wardrobe_6", "w": "240", "d": "65", "h": "217"},
        {"part": "wardrobe_sliding", "w": "240", "d": "65", "h": "226"},
        {"part": "dresser", "w": "127", "d": "44", "h": "85+90"},
        {"part": "nightstand", "w": "58", "d": "43", "h": "51"},
        {"part": "headboard", "w": "170", "d": None, "h": "158"},
    ],

    # Luxury dining (WLD) — individually verified
    "WLD-001": [  # HIRA — sideboard depth 41.5, tv 85+80, table depth 58
        {"part": "sideboard", "w": "180", "d": "41.5", "h": "90"},
        {"part": "tv_unit", "w": "180", "d": "41.5", "h": "85+80"},
        {"part": "table", "w": "150+35", "d": "58", "h": "77"},
    ],
    "WLD-002": [  # ICON — sideboard depth 42.5, tv 82+80, table depth 52
        {"part": "sideboard", "w": "180", "d": "42.5", "h": "90"},
        {"part": "tv_unit", "w": "180", "d": "42.5", "h": "82+80"},
        {"part": "table", "w": "150+35", "d": "52", "h": "77"},
    ],
    "WLD-003": [  # LINA
        {"part": "sideboard", "w": "180", "d": "42.5", "h": "90"},
        {"part": "tv_unit", "w": "180", "d": "42.5", "h": "82+80"},
        {"part": "table", "w": "150+35", "d": "52", "h": "77"},
    ],
    "WLD-004": [  # IRONY
        {"part": "sideboard", "w": "180", "d": "42.5", "h": "90"},
        {"part": "tv_unit", "w": "180", "d": "42.5", "h": "82+80"},
        {"part": "table", "w": "150+35", "d": "52", "h": "77"},
    ],
}


def format_dim(spec, lang):
    """Format a spec row as a human-readable dimensions string."""
    w, d, h = spec["w"], spec["d"], spec["h"]
    unit = "سم" if lang == "ar" else "cm"
    if d and h:
        return f"{w} × {d} × {h} {unit}"
    elif h and not d:
        return f"{w} × {h} {unit}"
    elif d and not h:
        return f"{w} × {d} {unit}"
    else:
        return f"{w} {unit}"


def get_specs(code, lang):
    """Return list of (part_label, dimensions_string) tuples."""
    specs = SPECS_BY_CODE.get(code, [])
    out = []
    for s in specs:
        part_label = PART_LABELS[lang].get(s["part"], s["part"])
        dim_str = format_dim(s, lang)
        out.append((part_label, dim_str))
    return out
