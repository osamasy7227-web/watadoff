# -*- coding: utf-8 -*-
"""Wood product dimensions extracted from Serra Home 2026 catalog.
Format: list of {part, w, d, h} dictionaries (cm). w=width, d=depth, h=height.
Some values use "X+Y" format for extendable/multi-piece items.
"""

# Localized part labels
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

# Standard WB bedroom specs (all share these dimensions)
STD_BEDROOM_SPECS = [
    {"part": "wardrobe_6", "w": "240", "d": "56.5", "h": "217"},
    {"part": "dresser", "w": "120", "d": "42", "h": "82+80"},
    {"part": "nightstand", "w": "58", "d": "42", "h": "53"},
    {"part": "headboard", "w": "170", "d": None, "h": "130"},
]

# Standard WD dining room specs
STD_DINING_SPECS = [
    {"part": "sideboard", "w": "184", "d": "41.5", "h": "90"},
    {"part": "tv_unit", "w": "180", "d": "41.5", "h": "60"},
    {"part": "table", "w": "150+35", "d": "80+80", "h": "77"},
]

# WD-008 LORA has different sideboard
WD_LATE_SPECS = [
    {"part": "sideboard", "w": "180", "d": "41.5", "h": "90"},
    {"part": "tv_unit", "w": "180", "d": "41.5", "h": "60"},
    {"part": "table", "w": "150+35", "d": "80+80", "h": "77"},
]

# Luxury WLB bedroom specs (HIRA / ICON / IRONY with 6-kapılı + sürgülü)
LUX_BEDROOM_FULL = [
    {"part": "wardrobe_6", "w": "240", "d": "65", "h": "217"},
    {"part": "wardrobe_sliding", "w": "241", "d": "57", "h": "217"},
    {"part": "dresser", "w": "125", "d": "44", "h": "85+90"},
    {"part": "nightstand", "w": "58", "d": "43", "h": "51"},
    {"part": "headboard", "w": "170", "d": None, "h": "158"},
]

# Luxury WLB LINA (no sliding version)
LUX_BEDROOM_LINA = [
    {"part": "wardrobe_6", "w": "241", "d": "57", "h": "217"},
    {"part": "dresser", "w": "125", "d": "42", "h": "82+70"},
    {"part": "nightstand", "w": "58", "d": "43", "h": "46"},
    {"part": "headboard", "w": "170", "d": None, "h": "158"},
]

# Luxury WLD dining specs
LUX_DINING_SPECS = [
    {"part": "sideboard", "w": "180", "d": "42.5", "h": "90"},
    {"part": "tv_unit", "w": "180", "d": "42.5", "h": "82+80"},
    {"part": "table", "w": "150+35", "d": "52", "h": "77"},
]

# Per-product spec map
SPECS_BY_CODE = {
    # Standard bedrooms (WB)
    "WB-001": STD_BEDROOM_SPECS,
    "WB-002": STD_BEDROOM_SPECS,
    "WB-003": STD_BEDROOM_SPECS,
    "WB-004": STD_BEDROOM_SPECS,
    "WB-005": STD_BEDROOM_SPECS,
    "WB-006": STD_BEDROOM_SPECS,
    "WB-007": STD_BEDROOM_SPECS,
    "WB-008": STD_BEDROOM_SPECS,
    "WB-009": STD_BEDROOM_SPECS,
    "WB-010": STD_BEDROOM_SPECS,
    "WB-011": STD_BEDROOM_SPECS,
    "WB-012": STD_BEDROOM_SPECS,
    "WB-013": STD_BEDROOM_SPECS,
    "WB-014": STD_BEDROOM_SPECS,
    "WB-015": STD_BEDROOM_SPECS,
    # Standard dining (WD)
    "WD-001": STD_DINING_SPECS,
    "WD-002": [{"part": "sideboard", "w": "180", "d": "41.5", "h": "90"},
               {"part": "tv_unit", "w": "180", "d": "41.5", "h": "60"},
               {"part": "table", "w": "150+35", "d": "80+80", "h": "77"}],
    "WD-003": STD_DINING_SPECS,
    "WD-004": [{"part": "sideboard", "w": "180", "d": "41.5", "h": "90"},
               {"part": "tv_unit", "w": "180", "d": "41.5", "h": "60"},
               {"part": "table", "w": "150+35", "d": "80+80", "h": "77"}],
    "WD-005": [{"part": "sideboard", "w": "180", "d": "41.5", "h": "90"},
               {"part": "tv_unit", "w": "180", "d": "41.5", "h": "60"},
               {"part": "table", "w": "150+35", "d": "80+80", "h": "77"}],
    "WD-006": [{"part": "sideboard", "w": "180", "d": "41.5", "h": "90"},
               {"part": "tv_unit", "w": "180", "d": "41.5", "h": "60"},
               {"part": "table", "w": "150+35", "d": "80+80", "h": "77"}],
    "WD-007": [{"part": "sideboard", "w": "180", "d": "41.5", "h": "90"},
               {"part": "tv_unit", "w": "180", "d": "41.5", "h": "60"},
               {"part": "table", "w": "150+35", "d": "80+80", "h": "77"}],
    "WD-008": WD_LATE_SPECS,
    "WD-009": [{"part": "sideboard", "w": "184", "d": "41.5", "h": "90"},
               {"part": "tv_unit", "w": "180", "d": "41.5", "h": "60"},
               {"part": "table", "w": "150+35", "d": "80+80", "h": "77"}],
    # Luxury bedrooms (WLB)
    "WLB-001": LUX_BEDROOM_FULL,  # HIRA
    "WLB-002": LUX_BEDROOM_FULL,  # ICON
    "WLB-003": LUX_BEDROOM_LINA,  # LINA (no sliding)
    "WLB-004": [  # IRONY — slightly different (127 dresser, 226 sliding depth)
        {"part": "wardrobe_6", "w": "240", "d": "65", "h": "217"},
        {"part": "wardrobe_sliding", "w": "240", "d": "65", "h": "226"},
        {"part": "dresser", "w": "127", "d": "44", "h": "85+90"},
        {"part": "nightstand", "w": "58", "d": "43", "h": "51"},
        {"part": "headboard", "w": "170", "d": None, "h": "158"},
    ],
    # Luxury dining (WLD)
    "WLD-001": LUX_DINING_SPECS,
    "WLD-002": LUX_DINING_SPECS,
    "WLD-003": LUX_DINING_SPECS,
    "WLD-004": LUX_DINING_SPECS,
}


def format_dim(spec, lang):
    """Format a spec row as a human-readable dimensions string."""
    w, d, h = spec["w"], spec["d"], spec["h"]
    unit = "سم" if lang == "ar" else "cm"
    if d and h:
        # W × D × H
        return f"{w} × {d} × {h} {unit}"
    elif h and not d:
        # Just W × H (headboard)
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
