#!/usr/bin/env python3
"""Inject Meta Pixel (1466770268388851) into the <head> of every HTML page."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIXEL_ID = "1678755086978155"

MARK_BEGIN = "<!-- meta-pixel:start -->"
MARK_END = "<!-- meta-pixel:end -->"

PIXEL_BLOCK = f'''{MARK_BEGIN}<script>!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','{PIXEL_ID}');fbq('track','PageView');
// Auto-track WhatsApp clicks as Contact + Lead events
document.addEventListener('DOMContentLoaded',function(){{
  document.querySelectorAll('a[href*="wa.me/"],a[href*="whatsapp.com/"]').forEach(function(a){{
    a.addEventListener('click',function(){{try{{fbq('track','Contact');fbq('track','Lead');}}catch(e){{}}}});
  }});
  // Auto-track product page views (any /p/<code>.html)
  var m=location.pathname.match(/\\/p\\/([a-z0-9-]+)\\.html$/i);
  if(m){{try{{fbq('track','ViewContent',{{content_ids:[m[1].toUpperCase()],content_type:'product'}});}}catch(e){{}}}}
  // Auto-track add-to-cart / order-submit buttons
  document.addEventListener('click',function(e){{
    var t=e.target.closest('[data-addopts],[data-add],.add-btn');
    if(t){{try{{fbq('track','AddToCart');}}catch(err){{}}}}
    var o=e.target.closest('[data-o-send],button.o-send,.cta-submit-order');
    if(o){{try{{fbq('track','InitiateCheckout');}}catch(err){{}}}}
  }});
}});</script>
<noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id={PIXEL_ID}&ev=PageView&noscript=1"/></noscript>{MARK_END}'''


def inject(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(re.escape(MARK_BEGIN) + r".*?" + re.escape(MARK_END), "", text, flags=re.DOTALL)
    inject_pattern = re.compile(
        r'(<head[^>]*>\s*<meta\s+charset=["\']?[^"\'>\s]+["\']?\s*/?>\s*'
        r'(?:<meta\s+name=["\']viewport["\'][^>]*>\s*)?)',
        re.IGNORECASE
    )
    new_text, n = inject_pattern.subn(r'\1' + PIXEL_BLOCK, text, count=1)
    if n == 0:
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
