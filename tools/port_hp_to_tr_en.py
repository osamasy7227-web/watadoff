#!/usr/bin/env python3
"""Replicate the 4 new homepage sections (3 banners, 7 collections, shop by room,
shipping map) from the Arabic index.html into tr/index.html and en/index.html,
with text translated.
"""
from pathlib import Path
import re

ROOT = Path(__file__).parent.parent

# ---------- Section builders (identical structure to AR, text parameterized) ----------
def build_banners(T):
    # T is a dict with language-specific strings
    return f'''<!-- ============ 3 BIG BANNERS ============ -->
<section class="hp-banners">
<style>
.hp-banners{{padding:40px 0 20px;background:#faf7f0}}
.hp-banners .wrap-b{{max-width:1400px;margin:0 auto;padding:0 20px}}
.hp-banners .head-b{{text-align:center;margin-bottom:32px}}
.hp-banners .head-b .kicker{{font-size:11px;letter-spacing:5px;color:#b8945a;font-weight:700;margin-bottom:8px;text-transform:uppercase}}
.hp-banners .head-b h2{{font-size:32px;font-weight:800;color:#1a1510;margin:0;letter-spacing:-.5px}}
.hp-banners .grid-b{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.hp-ban{{position:relative;aspect-ratio:3/4;overflow:hidden;border-radius:16px;display:block;text-decoration:none;color:#fff}}
.hp-ban img{{width:100%;height:100%;object-fit:cover;transition:transform .8s}}
.hp-ban:hover img{{transform:scale(1.06)}}
.hp-ban .shade{{position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,.78) 0%,rgba(0,0,0,.25) 50%,rgba(0,0,0,0) 100%)}}
.hp-ban .txt{{position:absolute;bottom:0;right:0;left:0;padding:28px 22px 24px}}
.hp-ban .num{{font-family:'Times New Roman',serif;font-size:13px;color:#d4a855;letter-spacing:3px;margin-bottom:8px;display:block}}
.hp-ban h3{{font-size:30px;font-weight:800;line-height:1;margin:0 0 10px;letter-spacing:-.5px;color:#fff}}
.hp-ban p{{font-size:13px;opacity:.9;margin:0 0 14px;line-height:1.4;color:#f5f0e5}}
.hp-ban .cta-b{{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.4);padding:9px 18px;border-radius:999px;font-size:13px;font-weight:600;backdrop-filter:blur(8px)}}
@media(max-width:640px){{
  .hp-banners{{padding:30px 0 10px}}
  .hp-banners .head-b{{margin-bottom:22px}}
  .hp-banners .head-b h2{{font-size:24px}}
  .hp-banners .grid-b{{grid-template-columns:1fr;gap:12px}}
  .hp-ban{{aspect-ratio:16/10;border-radius:14px}}
  .hp-ban h3{{font-size:26px}}
  .hp-ban p{{font-size:12.5px;margin-bottom:12px}}
  .hp-ban .txt{{padding:22px 20px 20px}}
}}
@media(min-width:641px) and (max-width:1100px){{
  .hp-banners .grid-b{{grid-template-columns:1fr 1fr 1fr;gap:12px}}
  .hp-ban{{aspect-ratio:3/4}}
  .hp-ban h3{{font-size:22px}}
  .hp-ban p{{font-size:12px;margin-bottom:10px}}
  .hp-ban .cta-b{{font-size:11px;padding:7px 14px}}
  .hp-ban .txt{{padding:20px 16px 18px}}
}}
</style>
<div class="wrap-b">
  <div class="head-b">
    <div class="kicker">{T["banners_kicker"]}</div>
    <h2>{T["banners_h2"]}</h2>
  </div>
  <div class="grid-b">
    <a class="hp-ban" href="{T["collections_href"]}">
      <img src="{T["img"]}/hero/hero-2.webp" alt="{T["metal_title"]}" loading="lazy">
      <div class="shade"></div>
      <div class="txt">
        <span class="num">— 01</span>
        <h3>{T["metal_h3"]}</h3>
        <p>{T["metal_sub"]}</p>
        <span class="cta-b">{T["metal_cta"]}</span>
      </div>
    </a>
    <a class="hp-ban" href="{T["wood_href"]}">
      <img src="{T["img"]}/hero/hero-8.webp" alt="{T["wood_title"]}" loading="lazy">
      <div class="shade"></div>
      <div class="txt">
        <span class="num">— 02</span>
        <h3>{T["wood_h3"]}</h3>
        <p>{T["wood_sub"]}</p>
        <span class="cta-b">{T["wood_cta"]}</span>
      </div>
    </a>
    <a class="hp-ban" href="{T["pkg_href"]}">
      <img src="{T["img"]}/hero/hero-5.webp" alt="{T["pkg_title"]}" loading="lazy">
      <div class="shade"></div>
      <div class="txt">
        <span class="num">— 03</span>
        <h3>{T["pkg_h3"]}</h3>
        <p>{T["pkg_sub"]}</p>
        <span class="cta-b">{T["pkg_cta"]}</span>
      </div>
    </a>
  </div>
</div>
</section>
'''

def build_collections(T):
    rooms = {
        "ARES": "ARES",
        "PORTA": "PORTA",
        "LORA": "LORA",
        "HIRA": "HIRA",
        "ICON": "ICON",
        "LINA": "LINA",
        "IRONY": "IRONY",
        "ORKIDE": "ORKIDE",
        "LILYUM": "LILYUM",
        "PAPATYA": "PAPATYA",
        "DEFNE": "DEFNE",
        "ANKA": "ANKA",
        "RIXOS": "RIXOS",
        "NAPOLI": "NAPOLI",
    }
    return f'''<!-- ============ 7 COLLECTIONS ============ -->
<section class="hp-colls">
<style>
.hp-colls{{padding:60px 0;background:#faf7f0}}
.hp-colls .wrap-c{{max-width:1400px;margin:0 auto}}
.hp-colls .head-c{{text-align:center;margin-bottom:36px;padding:0 20px}}
.hp-colls .head-c .kicker{{font-size:11px;letter-spacing:5px;color:#b8945a;font-weight:700;margin-bottom:8px;text-transform:uppercase}}
.hp-colls .head-c h2{{font-size:32px;font-weight:800;color:#1a1510;margin:0 0 10px;letter-spacing:-.5px}}
.hp-colls .head-c p{{color:#7a6f5e;font-size:14px;margin:0}}
.hp-coll{{margin-bottom:24px;background:#fff;border-radius:20px;overflow:hidden;box-shadow:0 6px 24px rgba(26,21,16,.08);display:grid;grid-template-columns:1fr 1fr;max-width:1400px;margin-left:20px;margin-right:20px}}
.hp-coll-hero{{position:relative;aspect-ratio:1;overflow:hidden;background:#000}}
.hp-coll-hero img{{width:100%;height:100%;object-fit:cover;transition:transform .8s}}
.hp-coll:hover .hp-coll-hero img{{transform:scale(1.06)}}
.hp-coll-hero .shade{{position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,.65) 0%,rgba(0,0,0,.1) 55%,transparent 100%)}}
.hp-coll-hero .label-c{{position:absolute;top:18px;right:18px;background:rgba(255,255,255,.95);padding:5px 12px;border-radius:999px;font-size:10px;letter-spacing:2px;color:#b8945a;font-weight:700}}
.hp-coll-hero .text-c{{position:absolute;bottom:0;right:0;left:0;padding:24px;color:#fff}}
.hp-coll-hero h3{{font-size:32px;font-weight:800;margin:0 0 6px;letter-spacing:-.5px}}
.hp-coll-hero .sub-c{{font-size:13px;opacity:.9;margin:0 0 14px}}
.hp-coll-hero .btn-c{{display:inline-block;background:#d4a855;color:#1a1510;padding:10px 20px;border-radius:999px;font-weight:700;font-size:13px;text-decoration:none}}
.hp-coll-strip{{padding:24px;display:grid;grid-template-columns:1fr 1fr;gap:12px;align-content:center}}
.hp-coll-item{{text-decoration:none;color:#1a1510}}
.hp-coll-item img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px;background:#f5f1e8;display:block}}
.hp-coll-item .pname{{font-size:13px;margin-top:8px;font-weight:600;color:#1a1510;line-height:1.3;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.hp-coll-item .pcode{{font-size:10px;color:#8a7b60;margin-top:2px;font-family:monospace}}
@media(max-width:640px){{
  .hp-colls{{padding:40px 0}}
  .hp-colls .head-c{{margin-bottom:24px}}
  .hp-colls .head-c h2{{font-size:24px}}
  .hp-coll{{grid-template-columns:1fr;border-radius:16px;margin-bottom:16px;margin-left:16px;margin-right:16px}}
  .hp-coll-hero{{aspect-ratio:4/5}}
  .hp-coll-hero h3{{font-size:26px}}
  .hp-coll-strip{{padding:16px;gap:10px}}
  .hp-coll-item .pname{{font-size:12px}}
}}
@media(min-width:641px) and (max-width:1100px){{
  .hp-coll{{margin-left:16px;margin-right:16px}}
  .hp-coll-hero h3{{font-size:26px}}
  .hp-coll-strip{{padding:18px}}
}}
@media(min-width:1200px){{
  .hp-coll-strip{{grid-template-columns:1fr 1fr 1fr 1fr}}
}}
</style>
<div class="wrap-c">
  <div class="head-c">
    <div class="kicker">{T["colls_kicker"]}</div>
    <h2>{T["colls_h2"]}</h2>
    <p>{T["colls_lead"]}</p>
  </div>

  <article class="hp-coll">
    <div class="hp-coll-hero">
      <img src="{T["img"]}/wood/WB-016_ARES/WB-016_ARES_p04.jpg" alt="GRAND">
      <div class="shade"></div>
      <div class="label-c">01 · {T["series"]}</div>
      <div class="text-c"><h3>GRAND</h3><div class="sub-c">{T["grand_sub"]}</div><a class="btn-c" href="{T["wood_href"]}#GRAND">{T["view_coll"]}</a></div>
    </div>
    <div class="hp-coll-strip">
      <a class="hp-coll-item" href="{T["pprefix"]}wb-016.html"><img src="{T["img"]}/wood/WB-016_ARES/WB-016_ARES_p04.jpg" alt=""><div class="pname">{T["bedroom"]} ARES</div><div class="pcode">WB-016</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wb-017.html"><img src="{T["img"]}/wood/WB-017_PORTA/WB-017_PORTA_p08.jpg" alt=""><div class="pname">{T["bedroom"]} PORTA</div><div class="pcode">WB-017</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wb-024.html"><img src="{T["img"]}/wood/WB-024_LORA/WB-024_LORA_p19.jpg" alt=""><div class="pname">{T["bedroom"]} LORA</div><div class="pcode">WB-024</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wd-010.html"><img src="{T["img"]}/wood/WD-010_ARES/WD-010_ARES_p06.jpg" alt=""><div class="pname">{T["dining"]} ARES</div><div class="pcode">WD-010</div></a>
    </div>
  </article>

  <article class="hp-coll">
    <div class="hp-coll-hero">
      <img src="{T["img"]}/wood/WLB-001_HIRA/WLB-001_HIRA_p51.jpg" alt="LUXURY PREMIUM">
      <div class="shade"></div>
      <div class="label-c">02 · {T["series"]}</div>
      <div class="text-c"><h3>LUXURY PREMIUM</h3><div class="sub-c">{T["lp_sub"]}</div><a class="btn-c" href="{T["wood_href"]}#LUXURY_PREMIUM">{T["view_coll"]}</a></div>
    </div>
    <div class="hp-coll-strip">
      <a class="hp-coll-item" href="{T["pprefix"]}wlb-001.html"><img src="{T["img"]}/wood/WLB-001_HIRA/WLB-001_HIRA_p51.jpg" alt=""><div class="pname">{T["bedroom"]} HIRA</div><div class="pcode">WLB-001</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wlb-002.html"><img src="{T["img"]}/wood/WLB-002_ICON/WLB-002_ICON_p56.jpg" alt=""><div class="pname">{T["bedroom"]} ICON</div><div class="pcode">WLB-002</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wlb-003.html"><img src="{T["img"]}/wood/WLB-003_LINA/WLB-003_LINA_p62.jpg" alt=""><div class="pname">{T["bedroom"]} LINA</div><div class="pcode">WLB-003</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wlb-004.html"><img src="{T["img"]}/wood/WLB-004_IRONY/WLB-004_IRONY_p67.jpg" alt=""><div class="pname">{T["bedroom"]} IRONY</div><div class="pcode">WLB-004</div></a>
    </div>
  </article>

  <article class="hp-coll">
    <div class="hp-coll-hero">
      <img src="{T["img"]}/wood/WB-001_ORKIDE/WB-001_ORKIDE_p04.jpg" alt="DOGA">
      <div class="shade"></div>
      <div class="label-c">03 · {T["series"]}</div>
      <div class="text-c"><h3>DOĞA</h3><div class="sub-c">{T["doga_sub"]}</div><a class="btn-c" href="{T["wood_href"]}#DOGA">{T["view_coll"]}</a></div>
    </div>
    <div class="hp-coll-strip">
      <a class="hp-coll-item" href="{T["pprefix"]}wb-001.html"><img src="{T["img"]}/wood/WB-001_ORKIDE/WB-001_ORKIDE_p04.jpg" alt=""><div class="pname">{T["bedroom"]} ORKIDE</div><div class="pcode">WB-001</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wb-002.html"><img src="{T["img"]}/wood/WB-002_LILYUM/WB-002_LILYUM_p08.jpg" alt=""><div class="pname">{T["bedroom"]} LILYUM</div><div class="pcode">WB-002</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wb-003.html"><img src="{T["img"]}/wood/WB-003_PAPATYA/WB-003_PAPATYA_p12.jpg" alt=""><div class="pname">{T["bedroom"]} PAPATYA</div><div class="pcode">WB-003</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wb-004.html"><img src="{T["img"]}/wood/WB-004_DEFNE/WB-004_DEFNE_p16.jpg" alt=""><div class="pname">{T["bedroom"]} DEFNE</div><div class="pcode">WB-004</div></a>
    </div>
  </article>

  <article class="hp-coll">
    <div class="hp-coll-hero">
      <img src="{T["img"]}/wood/WB-035_ANKA/WB-035_ANKA_p53.jpg" alt="ICON">
      <div class="shade"></div>
      <div class="label-c">04 · {T["series"]}</div>
      <div class="text-c"><h3>ICON</h3><div class="sub-c">{T["icon_sub"]}</div><a class="btn-c" href="{T["wood_href"]}#ICON">{T["view_coll"]}</a></div>
    </div>
    <div class="hp-coll-strip">
      <a class="hp-coll-item" href="{T["pprefix"]}wb-035.html"><img src="{T["img"]}/wood/WB-035_ANKA/WB-035_ANKA_p53.jpg" alt=""><div class="pname">{T["bedroom"]} ANKA</div><div class="pcode">WB-035</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wb-036.html"><img src="{T["img"]}/wood/WB-036_RIXOS/WB-036_RIXOS_p57.jpg" alt=""><div class="pname">{T["bedroom"]} RIXOS</div><div class="pcode">WB-036</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wb-037.html"><img src="{T["img"]}/wood/WB-037_NAPOLI/WB-037_NAPOLI_p58.jpg" alt=""><div class="pname">{T["bedroom"]} NAPOLI</div><div class="pcode">WB-037</div></a>
      <a class="hp-coll-item" href="{T["pprefix"]}wd-019.html"><img src="{T["img"]}/wood/WD-019_ANKA/WD-019_ANKA_p55.jpg" alt=""><div class="pname">{T["dining"]} ANKA</div><div class="pcode">WD-019</div></a>
    </div>
  </article>

  <div class="head-c" style="margin-top:20px;margin-bottom:0"><a href="{T["wood_href"]}" style="color:#b8945a;text-decoration:none;font-weight:700;font-size:15px;display:inline-flex;align-items:center;gap:6px">{T["see_all_7"]}</a></div>
</div>
</section>
'''

def build_rooms(T):
    return f'''<!-- ============ SHOP BY ROOM ============ -->
<section class="hp-rooms">
<style>
.hp-rooms{{padding:50px 0;background:#f0ebe0}}
.hp-rooms .wrap-r{{max-width:1200px;margin:0 auto;padding:0 20px}}
.hp-rooms .head-r{{text-align:center;margin-bottom:28px}}
.hp-rooms .head-r .kicker{{font-size:11px;letter-spacing:5px;color:#b8945a;font-weight:700;margin-bottom:8px;text-transform:uppercase}}
.hp-rooms .head-r h2{{font-size:32px;font-weight:800;color:#1a1510;margin:0 0 10px;letter-spacing:-.5px}}
.hp-rooms .head-r p{{color:#7a6f5e;font-size:14px;margin:0}}
.hp-rooms .grid-r{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}}
.hp-rm{{position:relative;aspect-ratio:1;border-radius:14px;overflow:hidden;text-decoration:none;color:#fff;display:block}}
.hp-rm img{{width:100%;height:100%;object-fit:cover;transition:transform .5s}}
.hp-rm:hover img{{transform:scale(1.08)}}
.hp-rm .shade-r{{position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,.72) 0%,rgba(0,0,0,.1) 60%,transparent 100%)}}
.hp-rm .lbl{{position:absolute;bottom:14px;right:14px;left:14px;color:#fff}}
.hp-rm .lbl h4{{font-size:17px;font-weight:700;margin:0 0 2px;letter-spacing:-.3px}}
.hp-rm .lbl span{{font-size:11px;opacity:.85}}
@media(max-width:640px){{
  .hp-rooms{{padding:36px 0}}
  .hp-rooms .head-r{{margin-bottom:20px}}
  .hp-rooms .head-r h2{{font-size:24px}}
  .hp-rooms .grid-r{{grid-template-columns:1fr 1fr;gap:12px}}
  .hp-rm{{aspect-ratio:4/5}}
  .hp-rm .lbl h4{{font-size:15px}}
}}
</style>
<div class="wrap-r">
  <div class="head-r">
    <div class="kicker">{T["rooms_kicker"]}</div>
    <h2>{T["rooms_h2"]}</h2>
    <p>{T["rooms_lead"]}</p>
  </div>
  <div class="grid-r">
    <a class="hp-rm" href="{T["cprefix"]}seating-sets.html">
      <img src="{T["img"]}/hero/hero-4.webp" alt="{T["living"]}">
      <div class="shade-r"></div>
      <div class="lbl"><h4>{T["living"]}</h4><span>{T["living_sub"]}</span></div>
    </a>
    <a class="hp-rm" href="{T["wood_href"]}">
      <img src="{T["img"]}/hero/hero-6.webp" alt="{T["bedroom"]}">
      <div class="shade-r"></div>
      <div class="lbl"><h4>{T["bedroom"]}</h4><span>{T["bedroom_sub"]}</span></div>
    </a>
    <a class="hp-rm" href="{T["cprefix"]}dining-tables.html">
      <img src="{T["img"]}/hero/hero-2.webp" alt="{T["dining"]}">
      <div class="shade-r"></div>
      <div class="lbl"><h4>{T["dining"]}</h4><span>{T["dining_sub"]}</span></div>
    </a>
    <a class="hp-rm" href="{T["cprefix"]}consoles.html">
      <img src="{T["img"]}/hero/hero-5.webp" alt="{T["entry"]}">
      <div class="shade-r"></div>
      <div class="lbl"><h4>{T["entry"]}</h4><span>{T["entry_sub"]}</span></div>
    </a>
  </div>
</div>
</section>
'''

def build_ship(T):
    return f'''<!-- ============ SHIPPING MAP (animated) ============ -->
<section class="hp-ship">
<style>
.hp-ship{{padding:50px 0;background:#faf7f0;position:relative}}
.hp-ship .wrap-sh{{max-width:1100px;margin:0 auto;padding:0 20px;position:relative}}
.hp-ship .head-sh{{text-align:center;margin-bottom:26px}}
.hp-ship .kicker-sh{{font-size:11px;letter-spacing:5px;color:#b8945a;font-weight:700;margin-bottom:8px;text-transform:uppercase}}
.hp-ship h2{{font-size:28px;font-weight:800;margin:0;letter-spacing:-.5px;color:#1a1510}}
.hp-ship .stage-sh{{position:relative;aspect-ratio:2/1;max-width:720px;margin:0 auto}}
.hp-ship .stage-sh::before{{content:"";position:absolute;inset:0;z-index:1;background:url({T["img"]}/hero/world-map.png) center/contain no-repeat;pointer-events:none}}
.hp-ship svg{{width:100%;height:100%;display:block;overflow:visible;position:relative;z-index:2}}
.hp-ship .route{{fill:none;stroke:#d4a855;stroke-width:1.4;stroke-linecap:round;stroke-dasharray:3 5;stroke-opacity:1;animation:dash-flow 4s linear infinite;filter:drop-shadow(0 0 2px rgba(212,168,85,.5))}}
.hp-ship .route.r2{{animation-duration:5s;animation-delay:-1s}}
.hp-ship .route.r3{{animation-duration:3.5s;animation-delay:-2s}}
.hp-ship .route.r4{{animation-duration:6s;animation-delay:-3s}}
@keyframes dash-flow{{to{{stroke-dashoffset:-90}}}}
.hp-ship .ist-dot{{fill:#d4a855;filter:drop-shadow(0 0 4px rgba(212,168,85,.8))}}
.hp-ship .ring{{fill:none;stroke:#d4a855;stroke-width:1.5;animation:ring-pulse 2.5s ease-out infinite}}
@keyframes ring-pulse{{0%{{r:4;opacity:.9}}100%{{r:16;opacity:0}}}}
@media(max-width:640px){{
  .hp-ship{{padding:36px 0}}
  .hp-ship .head-sh{{margin-bottom:18px}}
  .hp-ship h2{{font-size:22px}}
}}
</style>
<div class="wrap-sh">
  <div class="head-sh">
    <div class="kicker-sh">{T["ship_kicker"]}</div>
    <h2>{T["ship_h2"]}</h2>
  </div>
  <div class="stage-sh">
    <svg viewBox="0 0 800 400" xmlns="http://www.w3.org/2000/svg" aria-label="{T["ship_h2"]}">
      <path class="route" d="M470,150 Q495,170 515,190"/>
      <path class="route r2" d="M470,150 Q510,170 535,190"/>
      <path class="route r3" d="M470,150 Q500,170 525,185"/>
      <path class="route r4" d="M470,150 Q495,165 510,180"/>
      <path class="route" d="M470,150 Q480,155 485,162"/>
      <path class="route r2" d="M470,150 Q482,158 490,165"/>
      <path class="route r3" d="M470,150 Q472,165 471,179"/>
      <path class="route r4" d="M470,150 Q445,165 420,180"/>
      <path class="route" d="M470,150 Q445,135 420,125"/>
      <path class="route r2" d="M470,150 Q450,140 425,132"/>
      <path class="route r3" d="M470,150 Q435,135 400,120"/>
      <path class="route r4" d="M470,150 Q430,135 393,124"/>
      <path class="route r2" d="M470,150 Q435,138 395,130"/>
      <path class="route r3" d="M470,150 Q455,125 434,104"/>
      <path class="route r4" d="M470,150 Q360,120 245,155"/>
      <path class="route" d="M470,150 Q580,230 685,307"/>
      <circle cx="470" cy="150" r="14" class="ring"/>
      <circle cx="470" cy="150" r="4" class="ist-dot"/>
    </svg>
  </div>
</div>
</section>
'''

# ---------- Translation dicts ----------
TR = dict(
    img="../img",
    collections_href="collections.html", wood_href="wood.html", pkg_href="packages.html",
    pprefix="../p/", cprefix="../c/",
    # banners
    banners_kicker="Üç ana koleksiyon",
    banners_h2="Ne satıyoruz?",
    metal_title="Metal Mobilya",
    metal_h3="Metal<br>Mobilya",
    metal_sub="Yemek masaları, dresuar, oturma takımları, aynalar ve dekor.",
    metal_cta="100+ parça gör ←",
    wood_title="Ahşap Mobilya",
    wood_h3="Ahşap<br>Mobilya",
    wood_sub="7 seri · Türkiye'nin en seçkin fabrikalarından yatak ve yemek odaları.",
    wood_cta="84 parça gör ←",
    pkg_title="Altın Paketler",
    pkg_h3="Altın<br>Paketler ✨",
    pkg_sub="Rekabetçi fiyatlarla hazır paketler · %17.6'ya varan tasarruf.",
    pkg_cta="Tüm paketlere bak ←",
    # collections
    colls_kicker="Yedi lüks seri",
    colls_h2="Koleksiyonlar",
    colls_lead="Her serinin farklı bir ruhu — evinize uygun olanı seçin",
    series="Seri",
    grand_sub="14 parça · Zarif klasik şıklık",
    lp_sub="8 parça · Katalogumuzun en lüksü",
    doga_sub="24 parça · Ahşapta doğanın ruhu",
    icon_sub="15 parça · Modern tasarım ikonları",
    view_coll="Koleksiyona git ←",
    see_all_7="7 serinin tümünü gör ←",
    bedroom="Yatak Odası", dining="Yemek Odası",
    # rooms
    rooms_kicker="Hızlı tara",
    rooms_h2="Odaya göre alışveriş",
    rooms_lead="Her oda için uygun parçaları keşfedin",
    living="Oturma Odası", living_sub="Oturma takımları · orta sehpalar",
    bedroom_sub="7 ahşap serisi",
    dining_sub="Masalar · büfeler",
    entry="Giriş", entry_sub="Dresuar · aynalar",
    # ship
    ship_kicker="◉ Global Kargo",
    ship_h2="İstanbul'dan evinize",
)

EN = dict(
    img="../img",
    collections_href="collections.html", wood_href="wood.html", pkg_href="packages.html",
    pprefix="../p/", cprefix="../c/",
    banners_kicker="Three main collections",
    banners_h2="What we sell",
    metal_title="Metal Furniture",
    metal_h3="Metal<br>Furniture",
    metal_sub="Dining tables, consoles, seating sets, mirrors and decor.",
    metal_cta="Browse 100+ pieces ←",
    wood_title="Wood Furniture",
    wood_h3="Wood<br>Furniture",
    wood_sub="7 series · Bedrooms and dining rooms from Turkey's finest factories.",
    wood_cta="Browse 84 pieces ←",
    pkg_title="Golden Packages",
    pkg_h3="Golden<br>Packages ✨",
    pkg_sub="Ready packages at competitive prices · save up to 17.6%.",
    pkg_cta="See all packages ←",
    colls_kicker="Seven luxury series",
    colls_h2="The Collections",
    colls_lead="Each series with a distinct spirit — pick what fits your home",
    series="Series",
    grand_sub="14 pieces · Elegant classic sophistication",
    lp_sub="8 pieces · The most luxurious in the catalog",
    doga_sub="24 pieces · The spirit of nature in wood",
    icon_sub="15 pieces · Modern design icons",
    view_coll="View collection ←",
    see_all_7="See all 7 series ←",
    bedroom="Bedroom", dining="Dining",
    rooms_kicker="Quick browse",
    rooms_h2="Shop by room",
    rooms_lead="Pieces curated for every room in the house",
    living="Living Room", living_sub="Seating sets · coffee tables",
    bedroom_sub="7 wood series",
    dining_sub="Tables · buffets",
    entry="Entryway", entry_sub="Consoles · mirrors",
    ship_kicker="◉ Global Shipping",
    ship_h2="From Istanbul to your home",
)

# ---------- Patch each language index.html ----------
def patch(lang_path, T):
    p = ROOT / lang_path
    html = p.read_text(encoding='utf-8')
    lines = html.split('\n')

    # Find and remove the old block: pkg-home-section through cwrap.alt
    # They are sections 232-504 approximately. Match by section class.
    # Build regex for the span from <section class="pkg-home-section"> to </section>...</section>...</section>...</section>
    # Easier: find line of pkg-home-section open, and the line AFTER </section> of cwrap alt
    start_idx = None
    end_idx = None
    for i, l in enumerate(lines):
        if '<section class="pkg-home-section">' in l:
            start_idx = i
        if start_idx and '<section class="best-section">' in l:
            end_idx = i  # exclusive (keep best-section)
            break
    if start_idx is None or end_idx is None:
        print(f'  ! could not locate old sections in {lang_path}')
        return False

    # Insert new content (banners + collections + rooms) before best-section,
    # then after best-section insert shipping map before blog-section.
    new_sections = build_banners(T) + build_collections(T) + build_rooms(T)

    # Replace lines[start_idx:end_idx] with the new sections
    new_lines = lines[:start_idx] + new_sections.split('\n') + lines[end_idx:]

    # Now insert shipping map before blog-section
    for i, l in enumerate(new_lines):
        if '<section class="blog-section">' in l:
            ship_lines = build_ship(T).split('\n')
            new_lines = new_lines[:i] + ship_lines + new_lines[i:]
            break

    p.write_text('\n'.join(new_lines), encoding='utf-8')
    print(f'  ✓ patched {lang_path}')
    return True

if __name__ == '__main__':
    patch('tr/index.html', TR)
    patch('en/index.html', EN)
