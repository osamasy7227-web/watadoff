# -*- coding: utf-8 -*-
"""Apply WATAD watermark to product images.

Reads all .webp images from img/p/, overlays the watad logo at the
center with 45% opacity and 50% width, and overwrites them in place.

Originals remain in git history. To regenerate from scratch:
  git checkout <pre-watermark-commit> -- img/p/
  python3 tools/watermark.py

Usage:
  python3 tools/watermark.py            # watermark all in img/p/
  python3 tools/watermark.py --dry-run  # list files, do nothing
  python3 tools/watermark.py --only wch-001-1.webp  # single file

Config:
  SCALE   = 0.50  (watermark width as fraction of image width)
  OPACITY = 0.45  (watermark alpha multiplier)
"""
import pathlib, sys, argparse
from PIL import Image

ROOT = pathlib.Path(__file__).parent.parent
PRODUCTS = ROOT / "img" / "p"
LOGO_PATH = ROOT / "img" / "brand" / "watad-logo.webp"

SCALE = 0.50
OPACITY = 0.45


def watermark(img: Image.Image, logo: Image.Image) -> Image.Image:
    """Overlay centered semi-transparent logo on the image."""
    base = img.convert("RGBA")
    w, h = base.size
    target_w = int(w * SCALE)
    target_h = int(target_w * logo.size[1] / logo.size[0])
    mark = logo.resize((target_w, target_h), Image.LANCZOS)
    alpha = mark.split()[3]
    alpha = alpha.point(lambda p: int(p * OPACITY))
    mark.putalpha(alpha)
    pos = ((w - target_w) // 2, (h - target_h) // 2)
    out = Image.new("RGBA", base.size)
    out.paste(base, (0, 0))
    out.paste(mark, pos, mark)
    return out.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", help="watermark a single file name")
    args = ap.parse_args()

    if not LOGO_PATH.exists():
        print(f"ERROR: logo not found at {LOGO_PATH}")
        sys.exit(1)
    if not PRODUCTS.exists():
        print(f"ERROR: products folder not found at {PRODUCTS}")
        sys.exit(1)

    logo = Image.open(LOGO_PATH).convert("RGBA")
    files = sorted(PRODUCTS.glob("*.webp"))
    if args.only:
        files = [f for f in files if f.name == args.only]
        if not files:
            print(f"No file named {args.only}")
            sys.exit(1)

    print(f"Found {len(files)} image(s). Scale={SCALE}, Opacity={OPACITY}")
    if args.dry_run:
        for f in files:
            print(f"  would watermark: {f.name}")
        return

    ok, fail = 0, 0
    for i, f in enumerate(files, 1):
        try:
            img = Image.open(f)
            out = watermark(img, logo)
            out.save(f, format="WEBP", quality=88, method=6)
            ok += 1
            if i % 50 == 0 or i == len(files):
                print(f"  {i}/{len(files)} done")
        except Exception as e:
            print(f"  FAIL: {f.name}: {e}")
            fail += 1
    print(f"Done. OK={ok}, FAIL={fail}")


if __name__ == "__main__":
    main()
