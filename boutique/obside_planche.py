"""Planche OBSIDE avec le vrai logo : t-shirt face/dos, broderie, étiquettes. Usage : python obside_planche.py <logo.json> <sortie.html>"""
import json, sys
from pathlib import Path
L = json.load(open(sys.argv[1])); DEST = Path(sys.argv[2])
src = open(Path(__file__).with_name("planches.py"), encoding="utf-8").read().split("BRANDS = [")[0]
sys.argv = [sys.argv[0], str(DEST.parent)]
exec(src)

SILVER, BLACK, BASE = "#cfd2d7", "#0c0c0e", "#17171a"

def mark(color, x, y, size, facets=True):
    return f'<g transform="translate({x},{y}) scale({size / 1000:.5f})"><path d="{L["mono"] if facets else L["mono_b"]}" fill="{color}" fill-rule="evenodd"/></g>'

def word(color, cx, y, width, facets=True):
    k = width / L["word_w"]
    return (f'<g transform="translate({cx - width / 2:.2f},{y}) scale({k:.5f})"><g transform="translate(0,45)">'
            f'<path d="{L["word"] if facets else L["word_b"]}" fill="{color}" fill-rule="evenodd"/></g></g>')

front_print = f'<g opacity=".95">{mark(SILVER, 236, 124, 28, False)}{word(SILVER, 250, 160, 64, False)}</g>'
back_print = (f'<g opacity=".93">{mark(SILVER, 190, 112, 120)}{word(SILVER, 250, 258, 170)}'
              f'<text x="250" y="300" text-anchor="middle" font-family="Inter" font-weight="500" font-size="9.5" letter-spacing="4" fill="{SILVER}" opacity=".8">FORGÉ DANS LE NOIR</text></g>')
front = tshirt("of", BASE, "#0a0a0c", "#8a8d94", "#0c0c0e", "front", front_print)
back = tshirt("ob", BASE, "#0a0a0c", "#8a8d94", "#0c0c0e", "back", back_print)

zoom = f"""<svg viewBox="0 0 300 150"><defs>
  <pattern id="satin" width="2.4" height="2.4" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><line x1="0" y1="0" x2="0" y2="2.4" stroke="#000" stroke-opacity=".3" stroke-width=".8"/></pattern>
  <filter id="dg" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2"/><feColorMatrix type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .6 0"/></filter>
  <filter id="relief"><feDropShadow dx=".6" dy="1.2" stdDeviation=".8" flood-color="#000" flood-opacity=".6"/></filter>
  <clipPath id="zc"><circle cx="150" cy="75" r="72"/></clipPath>
  <radialGradient id="vg"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient></defs>
  <circle cx="150" cy="75" r="74" fill="none" stroke="#e9eaec" stroke-opacity=".35"/>
  <g clip-path="url(#zc)"><rect width="300" height="150" fill="{BASE}"/><rect width="300" height="150" filter="url(#dg)" opacity=".14"/>
    <g filter="url(#relief)">{mark(SILVER, 112, 37, 76, False)}</g>{mark("url(#satin)", 112, 37, 76, False)}
    <circle cx="150" cy="75" r="72" fill="url(#vg)"/></g></svg>"""
label = f"""<svg viewBox="0 0 300 150"><defs><pattern id="weave" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="3" fill="{SILVER}"/><line x1="0" y1="1.5" x2="3" y2="1.5" stroke="#000" stroke-opacity=".1"/></pattern></defs>
  <rect x="20" y="20" width="260" height="110" rx="2" fill="{BASE}"/><rect x="20" y="20" width="260" height="110" rx="2" filter="url(#dg)" opacity=".12"/>
  <g filter="url(#relief)"><rect x="78" y="42" width="144" height="66" fill="url(#weave)"/></g>
  <line x1="84" y1="42" x2="84" y2="108" stroke="{BASE}" stroke-opacity=".35" stroke-dasharray="2 2"/><line x1="216" y1="42" x2="216" y2="108" stroke="{BASE}" stroke-opacity=".35" stroke-dasharray="2 2"/>
  {mark(BASE, 142, 49, 16, False)}{word(BASE, 150, 71, 92, False)}
  <text x="150" y="99" text-anchor="middle" font-family="Inter" font-weight="600" font-size="6" letter-spacing="1.8" fill="{BASE}" opacity=".75">COLLECTION 01 · TAILLE M</text></svg>"""
tag = f"""<svg viewBox="0 0 300 150"><path d="M150,4 C150,20 138,24 140,34" fill="none" stroke="#e9eaec" stroke-opacity=".6" stroke-width="1.2"/>
  <g filter="url(#relief)"><rect x="112" y="30" width="76" height="116" rx="4" fill="#e9eaec"/></g><circle cx="150" cy="42" r="4" fill="#07070a"/>
  {mark(BLACK, 134, 58, 32)}{word(BLACK, 150, 102, 56)}
  <text x="150" y="128" text-anchor="middle" font-family="Inter" font-weight="500" font-size="5.5" letter-spacing="1.6" fill="{BLACK}" opacity=".7">ÉDITION 01</text></svg>"""

logo_svg = (f'<svg viewBox="-60 -40 {L["principal_w"] + 120:.0f} {L["principal_h"] + 80:.0f}" style="height:250px">'
            f'<g fill="#e9eaec" fill-rule="evenodd">{L["principal"]}</g></svg>')
chips = "".join(f'<div class="chip"><span style="background:{h}"></span><b>{n}</b><i>{h}</i></div>'
                for n, h in [("Obsidienne", "#17171A"), ("Argent", "#CFD2D7"), ("Gris volcan", "#3A3D44")])
html = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>{FONT_FACES}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:Inter,sans-serif;color:#e9eaec;background:radial-gradient(120% 80% at 50% 38%,#1d1e24 0%,#07070a 70%)}}
.top{{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;font:500 15px Inter;letter-spacing:5px;opacity:.6}}
.lock{{position:absolute;top:92px;left:0;right:0;text-align:center}}
.tag{{margin-top:6px;font:italic 500 26px Cormorant;opacity:.85}}
.tees{{position:absolute;top:400px;left:40px;right:40px;display:flex;gap:10px}} .tee{{flex:1;text-align:center}}
.cap{{margin-top:-10px;font:500 13px Inter;letter-spacing:5px;opacity:.55}}
.details{{position:absolute;top:1012px;left:56px;right:56px;display:flex;gap:20px}}
.det{{flex:1;display:flex;flex-direction:column;align-items:center;gap:10px}} .det svg{{height:140px;width:100%}} .det .cap{{margin-top:0}}
.foot{{position:absolute;left:56px;right:56px;bottom:46px;display:flex;justify-content:space-between;align-items:flex-end;gap:30px}}
.meta{{font:400 15px/1.7 Inter;opacity:.78;max-width:470px}} .meta b{{font-weight:600}}
.chips{{display:flex;gap:18px}} .chip{{display:flex;flex-direction:column;gap:6px;font:500 12px Inter;width:104px}}
.chip span{{display:block;height:56px;border-radius:6px;border:1px solid rgba(127,127,127,.35)}} .chip i{{font-style:normal;opacity:.6;font-size:11px}}
</style></head><body>
<div class="top"><span>OBSIDE · COLLECTION 01</span><span>T-SHIRT SIGNATURE</span></div>
<div class="lock">{logo_svg}<div class="tag">Forgé dans le noir.</div></div>
<div class="tees"><div class="tee">{front}<div class="cap">FACE</div></div><div class="tee">{back}<div class="cap">DOS</div></div></div>
<div class="details"><div class="det">{zoom}<div class="cap">BRODERIE</div></div><div class="det">{label}<div class="cap">ÉTIQUETTE TISSÉE</div></div><div class="det">{tag}<div class="cap">ÉTIQUETTE CARTON</div></div></div>
<div class="foot"><div class="meta"><b>T-shirt épais 240 g/m²</b>, coupe oversize.<br>Face : monogramme et nom brodés argent.<br>Dos : grand monogramme en sérigraphie argent.</div><div class="chips">{chips}</div></div>
<script>document.fonts.ready.then(()=>{{window.__ready=true}});</script></body></html>"""
DEST.write_text(html, encoding="utf-8"); print("ok", DEST)
