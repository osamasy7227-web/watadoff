#!/usr/bin/env python3
"""Inject Meta Pixel (1466770268388851) into the <head> of every HTML page."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIXEL_ID = "1466770268388851"

MARK_BEGIN = "<!-- meta-pixel:start -->"
MARK_END = "<!-- meta-pixel:end -->"

PIXEL_BLOCK = f'''{MARK_BEGIN}<script>!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','{PIXEL_ID}');fbq('track','PageView');</script>
<noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id={PIXEL_ID}&ev=PageView&noscript=1"/></noscript>{MARK_END}'''


def inject(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(re.escape(MARK_BEGIN) + r".*?" + re.escape(MARK_END), "", text, flags=re.DOTALL)
    new_text = re.sub(r'(<head[^>]*>)', r'\1' + PIXEL_BLOCK, text, count=1)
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
        if inject(p):
            count += 1
    print(f"Injected Meta Pixel into {count} HTML pages")


if __name__ == "__main__":
    main()
