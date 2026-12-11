# -*- coding: utf-8 -*-
"""Apply WATAD watermark to wood catalog images.
Processes all .jpg files in img/wood/ subdirectories.
"""
import pathlib, sys
from PIL import Image

ROOT = pathlib.Path(__file__).parent.parent
WOOD = ROOT / "img" / "wood"
LOGO_PATH = ROOT / "img" / "brand" / "watad-logo.webp"

SCALE = 0.50
OPACITY = 0.45


def watermark(img, logo):
    base = img.convert("RGBA")
    w, h = base.size
    target_w = int(w * SCALE)
    target_h = int(target_w * logo.size[1] / logo.size[0])
    mark = logo.resize((target_w, target_h), Image.LANCZOS)
    alpha = mark.split()[3]
    alpha = alpha.point(lambda p: int(p * OPACITY))
    mark.putalpha(alpha)
    pos_x = (w - target_w) // 2
    pos_y = (h - target_h) // 2
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.paste(mark, (pos_x, pos_y), mark)
    result = Image.alpha_composite(base, layer)
    return result.convert("RGB")


def main():
    logo = Image.open(LOGO_PATH).convert("RGBA")
    jpg_files = list(WOOD.rglob("*.jpg"))
    print(f"Found {len(jpg_files)} images")
    for p in jpg_files:
        img = Image.open(p)
        out = watermark(img, logo)
        out.save(p, "JPEG", quality=92, optimize=True)
        print(f"✓ {p.relative_to(ROOT)}")
    print(f"\nDone: {len(jpg_files)} images watermarked")


if __name__ == "__main__":
    main()
