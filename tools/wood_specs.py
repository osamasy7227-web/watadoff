# -*- coding: utf-8 -*-
"""Wood product dimensions extracted from Serra Home 2026 catalog.
Verified against PDF spec tables for each product (W × D × H in cm).
"""

PART_LABELS = {
    "ar": {
        "wardrobe_6": "الدولاب (6 أبواب)",
        "wardrobe_4": "الدولاب",
        "wardrobe_sliding": "الدولاب السرغيلي (منزلق)",
        "dresser": "الشفونير (التسريحة)",
        "nightstand": "الكومودينة",
        "headboard": "رأس السرير",
        "bed_base": "قاعدة السرير (مع تخزين)",
        "table": "طاولة الطعام",
        "chair": "الكراسي",
        "sideboard": "البوفيه (الكونسول)",
        "console": "الكونسول",
        "display_cabinet": "الفتارينة",
        "tv_unit": "طاولة التلفزيون",
        "study_desk": "مكتب الدراسة",
        "bookcase": "المكتبة",
        "single_bed": "السرير الفردي",
        "pouf": "البوف",
        "mirror": "المرآة",
    },
    "tr": {
        "wardrobe_6": "6 Kapılı Dolap",
        "wardrobe_4": "Dolap",
        "wardrobe_sliding": "Sürgülü Dolap",
        "dresser": "Şifonyer",
        "nightstand": "Komodin",
        "headboard": "Başlık",
        "bed_base": "Baza",
        "table": "Yemek Masası",
        "chair": "Sandalye",
        "sideboard": "Konsol",
        "console": "Konsol",
        "display_cabinet": "Vitrin",
        "tv_unit": "TV Ünitesi",
        "study_desk": "Çalışma Masası",
        "bookcase": "Kitaplık",
        "single_bed": "Tek Kişilik Yatak",
        "pouf": "Puf",
        "mirror": "Ayna",
    },
    "en": {
        "wardrobe_6": "6-Door Wardrobe",
        "wardrobe_4": "Wardrobe",
        "wardrobe_sliding": "Sliding Wardrobe",
        "dresser": "Dresser",
        "nightstand": "Nightstand",
        "headboard": "Headboard",
        "bed_base": "Bed Base (with storage)",
        "table": "Dining Table",
        "chair": "Chairs",
        "sideboard": "Sideboard",
        "console": "Console",
        "display_cabinet": "Display Cabinet",
        "tv_unit": "TV Unit",
        "study_desk": "Study Desk",
        "bookcase": "Bookcase",
        "single_bed": "Single Bed",
        "pouf": "Pouf",
        "mirror": "Mirror",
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

    # ========== ARGE Mobilya 2026 catalog (WB-016+ / WD-010+ / WLB-005+) ==========
    "WB-016": [{"part": "headboard", "w": "170", "d": "10", "h": "120"}, {"part": "bed_base", "w": "173", "d": "210", "h": "40"}, {"part": "dresser", "w": "142.5", "d": "44", "h": "93"}, {"part": "wardrobe_4", "w": "240", "d": "53", "h": "215"}, {"part": "nightstand", "w": "58", "d": "40", "h": "38"}],
    "WD-010": [{"part": "table", "w": "170", "d": "77", "h": "80"}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "console", "w": "180", "d": "42", "h": "81"}, {"part": "tv_unit", "w": "180", "d": "40", "h": "57"}],
    "WB-017": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-011": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-018": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-012": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-019": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-020": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-021": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-013": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-022": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-014": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-023": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-024": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-025": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-026": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-015": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-027": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-028": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-016": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-029": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-030": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-031": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-032": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-033": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-017": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-034": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-018": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WLB-005": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WLB-006": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WLB-007": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WLB-008": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WLB-009": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WLB-010": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-035": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-019": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-036": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-037": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-038": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-039": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-040": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-020": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-041": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-021": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-042": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WD-022": [{"part": "table", "w": None, "d": None, "h": None}, {"part": "chair", "w": None, "d": None, "h": None}, {"part": "display_cabinet", "w": None, "d": None, "h": None}, {"part": "console", "w": None, "d": None, "h": None}, {"part": "tv_unit", "w": None, "d": None, "h": None}],
    "WB-043": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-044": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-045": [{"part": "headboard", "w": None, "d": None, "h": None}, {"part": "bed_base", "w": None, "d": None, "h": None}, {"part": "dresser", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-046": [{"part": "single_bed", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "study_desk", "w": None, "d": None, "h": None}, {"part": "bookcase", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-047": [{"part": "single_bed", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "study_desk", "w": None, "d": None, "h": None}, {"part": "bookcase", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
    "WB-048": [{"part": "single_bed", "w": None, "d": None, "h": None}, {"part": "wardrobe_4", "w": None, "d": None, "h": None}, {"part": "study_desk", "w": None, "d": None, "h": None}, {"part": "bookcase", "w": None, "d": None, "h": None}, {"part": "nightstand", "w": None, "d": None, "h": None}],
}


def format_dim(spec, lang):
    """Format a spec row as a human-readable dimensions string."""
    w, d, h = spec["w"], spec["d"], spec["h"]
    unit = "سم" if lang == "ar" else "cm"
    # Allow all-None to signal "on request"
    if w is None and d is None and h is None:
        return {"ar":"— على الطلب —","tr":"— talep üzerine —","en":"— on request —"}[lang]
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
