#!/usr/bin/env python3
"""Add a WTB sub-panel to collections.html (AR/TR/EN).

Flow:
  - Replace the WTB chip (<a> link) back with a <button data-wtb> that stays
    on the page.
  - Insert a hidden sub-panel with the 9 sub-categories (same layout as
    c/coffee-side-tables.html).
  - Add minimal JS to toggle grid ↔ sub-panel when WTB chip is clicked.
"""
import re
from pathlib import Path

ROOT = Path('/home/claude/watadoff')


# Per-language config
CONFIGS = {
    'ar': {
        'file': 'collections.html',
        'src_coffee': 'c/coffee-side-tables.html',
        'chip_text': 'طاولات وسط وجانبية',
        'chip_old_a': '<a class="chip" href="c/coffee-side-tables.html">طاولات وسط وجانبية</a>',
        'title': 'طاولات وسط وجانبية',
        'lead': 'اختر القسم المناسب أو تصفّح الكل.',
        'back': '← رجوع إلى المجموعات',
        'img_prefix': 'img/',           # In collections.html, images at img/p/...
        'href_prefix': 'c/',             # Sub-cat hrefs: c/coffee-side-tables/...
    },
    'tr': {
        'file': 'tr/collections.html',
        'src_coffee': 'tr/c/coffee-side-tables.html',
        'chip_text': 'Orta ve Yan Sehpalar',
        'chip_old_a': '<a class="chip" href="../c/coffee-side-tables.html">Orta ve Yan Sehpalar</a>',
        'title': 'Orta ve Yan Sehpalar',
        'lead': 'Uygun bölümü seçin veya tümünü görüntüleyin.',
        'back': '← Koleksiyonlara dön',
        'img_prefix': '../img/',
        'href_prefix': '../c/',
    },
    'en': {
        'file': 'en/collections.html',
        'src_coffee': 'en/c/coffee-side-tables.html',
        'chip_text': 'Coffee & Side Tables',
        'chip_old_a': '<a class="chip" href="../c/coffee-side-tables.html">Coffee & Side Tables</a>',
        'title': 'Coffee & Side Tables',
        'lead': 'Pick a sub-category or browse all.',
        'back': '← Back to collections',
        'img_prefix': '../img/',
        'href_prefix': '../c/',
    },
}


SUB_PANEL_CSS = """<style>
.wtb-subpanel{display:none;padding:36px 0 60px;background:#faf7f0}
.wtb-subpanel.on{display:block}
.wtb-subpanel .wrap{max-width:1200px;margin:0 auto;padding:0 20px}
.wtb-subpanel .wtb-back{background:none;border:0;color:var(--gold,#b8945a);font:inherit;font-size:14px;cursor:pointer;padding:6px 10px;border-radius:8px;margin-bottom:14px}
.wtb-subpanel .wtb-back:hover{background:rgba(184,148,90,.1)}
.wtb-subpanel h2{font-size:26px;margin:4px 0 6px;color:#1a1510}
.wtb-subpanel p.lead{color:#666;margin:0 0 24px;font-size:15px}
.wtb-subpanel .subcats{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}
.wtb-subpanel .subcat{display:flex;flex-direction:column;background:#fff;border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;box-shadow:0 2px 8px rgba(0,0,0,.05);transition:.2s;border:1px solid #eee}
.wtb-subpanel .subcat:hover{transform:translateY(-3px);box-shadow:0 8px 20px rgba(184,148,90,.2);border-color:var(--gold,#b8945a)}
.wtb-subpanel .sci{display:block;background:#f5f1e8;aspect-ratio:1/1;position:relative;overflow:hidden}
.wtb-subpanel .sci img{width:100%;height:100%;object-fit:cover;display:block}
.wtb-subpanel .sci-collage{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:1px}
.wtb-subpanel .scn{display:flex;flex-direction:column;padding:12px 14px;text-align:center}
.wtb-subpanel .scn b{font-size:15px;color:#1a1510;margin-bottom:3px}
.wtb-subpanel .scn i{font-style:normal;font-size:12px;color:#888;opacity:.9}
.wtb-subpanel.on ~ #all,.wtb-subpanel.on ~ .filters,.wtb-subpanel.on ~ * .chips{display:none}
body.wtb-mode .filters,body.wtb-mode #all,body.wtb-mode .empty{display:none !important}
</style>
"""


# JS appended at end of body
WTB_JS = """<script>
(function(){
  var btn = document.querySelector('.chip[data-wtbsub]');
  var panel = document.getElementById('wtbsub');
  if(!btn || !panel) return;
  var back = panel.querySelector('.wtb-back');
  var open = function(){
    document.body.classList.add('wtb-mode');
    panel.classList.add('on');
    panel.scrollIntoView({behavior:'smooth',block:'start'});
  };
  var close = function(){
    document.body.classList.remove('wtb-mode');
    panel.classList.remove('on');
  };
  btn.addEventListener('click', function(e){ e.preventDefault(); open(); });
  if(back) back.addEventListener('click', close);
})();
</script>
"""


def extract_subcats(src_path, img_prefix_target, href_prefix_target):
    """Extract subcats div from coffee-side-tables.html and remap paths."""
    t = (ROOT / src_path).read_text(encoding='utf-8')
    m = re.search(r'<div class="subcats">.*?</div>', t, flags=re.DOTALL)
    if not m:
        return None
    html = m.group(0)
    # Source paths are relative to c/coffee-side-tables.html:
    #   images: ../img/p/wtb1-001-1.webp
    #   sub-cat hrefs: coffee-side-tables/all.html (relative to c/ folder)
    # Remap for target page (collections.html — root-level)
    html = html.replace('src="../img/', 'src="' + img_prefix_target)
    html = html.replace('href="coffee-side-tables/', 'href="' + href_prefix_target + 'coffee-side-tables/')
    return html


def process(cfg):
    path = ROOT / cfg['file']
    html = path.read_text(encoding='utf-8')

    # 1. Replace chip <a> back with <button data-wtbsub>
    new_chip = f'<button class="chip" data-wtbsub type="button">{cfg["chip_text"]}</button>'
    if cfg['chip_old_a'] in html:
        html = html.replace(cfg['chip_old_a'], new_chip, 1)
    else:
        print(f"WARN: {cfg['file']} — chip link not found; maybe already applied.")

    # 2. Build sub-panel
    subcats_html = extract_subcats(cfg['src_coffee'], cfg['img_prefix'], cfg['href_prefix'])
    if not subcats_html:
        print(f"ERR: Couldn't extract subcats for {cfg['file']}")
        return False

    panel_html = (
        f'<section class="wtb-subpanel" id="wtbsub">\n'
        f'  <div class="wrap">\n'
        f'    <button class="wtb-back" type="button">{cfg["back"]}</button>\n'
        f'    <h2>{cfg["title"]}</h2>\n'
        f'    <p class="lead">{cfg["lead"]}</p>\n'
        f'    {subcats_html}\n'
        f'  </div>\n'
        f'</section>\n'
    )

    # 3. Remove any previously inserted sub-panel to keep idempotent
    html = re.sub(
        r'<section class="wtb-subpanel"[^>]*>.*?</section>\s*',
        '', html, flags=re.DOTALL
    )
    html = re.sub(
        r'<style>\n\.wtb-subpanel.*?</style>\s*',
        '', html, flags=re.DOTALL
    )
    html = re.sub(
        r"<script>\s*\(function\(\)\{\s*var btn = document\.querySelector\('\.chip\[data-wtbsub\]'\).*?</script>\s*",
        '', html, flags=re.DOTALL
    )

    # 4. Insert CSS in <head> (before </head>)
    html = html.replace('</head>', SUB_PANEL_CSS + '</head>', 1)

    # 5. Insert panel just BEFORE the grid section (the one containing id="all")
    #    We locate the <section class="band light"> that wraps the grid.
    #    Simpler: insert after </section> that closes phead section.
    # Look for the specific <section class="band light"><div class="wrap"><div class="grid" id="all">
    insertion_target = re.search(r'(<section class="band light"><div class="wrap"><div class="grid" id="all">)', html)
    if insertion_target:
        html = html[:insertion_target.start()] + panel_html + html[insertion_target.start():]
    else:
        print(f"WARN: {cfg['file']} — grid insertion point not found")

    # 6. Append JS before </body>
    html = html.replace('</body>', WTB_JS + '</body>', 1)

    path.write_text(html, encoding='utf-8')
    return True


def main():
    for lang, cfg in CONFIGS.items():
        ok = process(cfg)
        print(f"{lang}: {'OK' if ok else 'FAIL'}")


if __name__ == '__main__':
    main()
