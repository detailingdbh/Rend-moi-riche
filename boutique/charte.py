"""Charte du logo OBSIDE (planche 1080 x 1350). Usage : python charte.py <logo.json> <sortie.html>"""
import json
import sys
from pathlib import Path

L = json.load(open(sys.argv[1]))
OUT = Path(sys.argv[2])
FONTS = f"file://{Path(__file__).resolve().parent}/node_modules/@fontsource"
ff = "\n".join(
    f"@font-face{{font-family:'{fam}';src:url('{FONTS}/{pkg}/files/{pkg}-latin-{w}-normal.woff2') format('woff2');font-weight:{w};}}"
    for fam, pkg, ws in [("Syne", "syne", [700, 800]), ("Inter", "inter", [400, 500, 600]), ("Cormorant", "cormorant-garamond", [500])]
    for w in ws)

SILVER, BLACK, IVORY, VOLCAN, WHITE = "#CFD2D7", "#17171A", "#EFE9DE", "#3A3D44", "#FFFFFF"


def svg(inner, w, h, color, cls="", pad=0.06):
    p = pad * max(w, h)
    return (f'<svg class="{cls}" viewBox="{-p:.0f} {-p:.0f} {w + 2 * p:.0f} {h + 2 * p:.0f}" xmlns="http://www.w3.org/2000/svg">'
            f'<g fill="{color}" fill-rule="evenodd">{inner}</g></svg>')


mono = f'<path d="{L["mono"]}"/>'
mono_b = f'<path d="{L["mono_b"]}"/>'
word = f'<g transform="translate(0,45)"><path d="{L["word"]}"/></g>'

tiles = [
    ("Logo horizontal", BLACK, svg(L["horiz"], L["horiz_w"], L["horiz_h"], SILVER, "t-wide"), "Sites, étiquettes, réseaux"),
    ("Monogramme", SILVER, svg(mono, 1000, 1000, BLACK, "t-mono"), "Broderie poitrine, casquette, photo de profil"),
    ("Nom seul", IVORY, svg(word, L["word_w"], L["word_h"], BLACK, "t-word"), "Dos de t-shirt, emballages"),
    ("Version broderie", VOLCAN, svg(mono_b, 1000, 1000, SILVER, "t-mono"), "Sous 3&nbsp;cm : éclat plein, sans facettes"),
]
tile_html = "".join(
    f'<div class="tile" style="background:{bg}"><div class="art">{art}</div>'
    f'<div class="tl" style="color:{"#17171A" if bg in (SILVER, IVORY) else "#E9EAEC"}"><b>{name}</b><span>{use}</span></div></div>'
    for name, bg, art, use in tiles)

# zone de protection : monogramme dans un cadre pointillé, marge = 1/4 du monogramme
clear = (f'<svg viewBox="-380 -380 1760 1760" class="clear"><rect x="-250" y="-250" width="1500" height="1500" fill="none" '
         f'stroke="{SILVER}" stroke-opacity=".45" stroke-width="10" stroke-dasharray="40 30"/>'
         f'<rect x="-250" y="-250" width="250" height="250" fill="{SILVER}" fill-opacity=".12"/>'
         f'<text x="-125" y="-95" text-anchor="middle" font-family="Inter" font-size="120" fill="{SILVER}">x</text>'
         f'<g fill="{SILVER}" fill-rule="evenodd">{mono}</g></svg>')

chips = "".join(f'<div class="chip"><span style="background:{h}"></span><b>{n}</b><i>{h}</i></div>'
                for n, h in [("Obsidienne", BLACK), ("Argent", SILVER), ("Gris volcan", VOLCAN), ("Ivoire", IVORY)])

html = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
{ff}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;overflow:hidden;background:radial-gradient(110% 70% at 50% 22%,#1d1e24 0%,#08080b 70%);
  color:#E9EAEC;font-family:Inter,sans-serif}}
.top{{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;font:500 14px Inter;letter-spacing:5px;opacity:.6}}
.hero{{position:absolute;top:96px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:18px}}
.hero svg{{height:330px}}
.hero p{{font:italic 500 26px Cormorant;opacity:.85}}
h2{{position:absolute;left:56px;font:600 13px Inter;letter-spacing:5px;opacity:.55}}
.grid{{position:absolute;top:560px;left:56px;right:56px;display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.tile{{height:196px;border-radius:10px;position:relative;overflow:hidden;border:1px solid rgba(255,255,255,.06)}}
.art{{position:absolute;inset:0 0 46px 0;display:flex;align-items:center;justify-content:center}}
.t-wide{{width:78%}} .t-word{{width:62%}} .t-mono{{height:118px}}
.tl{{position:absolute;left:18px;right:18px;bottom:14px;display:flex;justify-content:space-between;font:12px Inter;gap:12px}}
.tl b{{font-weight:600;letter-spacing:.5px}} .tl span{{opacity:.7;text-align:right}}
.rules{{position:absolute;top:1030px;left:56px;right:56px;display:grid;grid-template-columns:200px 1fr 1fr;gap:34px;align-items:start}}
.clear{{width:200px;height:200px}}
.col h3{{font:600 13px Inter;letter-spacing:4px;opacity:.55;margin-bottom:12px}}
.col p{{font:400 14px/1.6 Inter;opacity:.85}}
.col p b{{font-weight:600}}
.typo{{margin-top:16px;display:flex;flex-direction:column;gap:6px}}
.typo .s{{font:800 30px Syne;letter-spacing:4px}} .typo .i{{font:400 15px Inter;opacity:.8}}
.chips{{display:flex;gap:10px;margin-top:4px}}
.chip{{display:flex;flex-direction:column;gap:5px;font:500 11px Inter;width:84px}}
.chip span{{height:46px;border-radius:6px;border:1px solid rgba(255,255,255,.15)}}
.chip i{{font-style:normal;opacity:.55;font-size:10px;letter-spacing:.5px}}
</style></head><body>
<div class="top"><span>OBSIDE</span><span>CHARTE DU LOGO · V1</span></div>
<div class="hero">{svg(L["principal"], L["principal_w"], L["principal_h"], SILVER, "", 0.02)}<p>Forgé dans le noir.</p></div>
<h2 style="top:528px">LES VERSIONS</h2>
<div class="grid">{tile_html}</div>
<h2 style="top:1000px">LES RÈGLES</h2>
<div class="rules">
  <div>{clear}</div>
  <div class="col"><h3>ESPACE ET TAILLES</h3>
    <p>Laisse toujours un <b>espace vide de x</b> autour du logo (x = ¼ du monogramme).</p>
    <p style="margin-top:8px"><b>Broderie :</b> monogramme 1,5&nbsp;cm minimum, version broderie sous 3&nbsp;cm.<br><b>Impression :</b> monogramme 1&nbsp;cm, logo horizontal 3&nbsp;cm.</p></div>
  <div class="col"><h3>COULEURS ET POLICES</h3>
    <div class="chips">{chips}</div>
    <div class="typo"><span class="s">SYNE</span><span class="i">Syne ExtraBold pour les titres · Inter pour les textes</span></div></div>
</div>
<script>document.fonts.ready.then(()=>{{window.__ready=true}});</script>
</body></html>"""
OUT.write_text(html, encoding="utf-8")
print("ok", OUT)
