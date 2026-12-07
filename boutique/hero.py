"""Bannière d'accueil OLAVE (sans texte : le texte est posé par le thème).
Usage : python hero.py <logo.json> <dossier_html>"""
import json, sys
from pathlib import Path
L = json.load(open(sys.argv[1])); DEST = Path(sys.argv[2]); DEST.mkdir(parents=True, exist_ok=True)
src = open(Path(__file__).with_name("planches.py"), encoding="utf-8").read().split("BRANDS = [")[0]
sys.argv = [sys.argv[0], str(DEST)]
exec(src)  # FONT_FACES, tshirt()
SILVER, OBS = "#cfd2d7", "#17171a"

def mark(c, x, y, s, f=True):
    return f'<g transform="translate({x},{y}) scale({s/1000:.5f})"><path d="{L["mono"] if f else L["mono_b"]}" fill="{c}" fill-rule="evenodd"/></g>'

def word(c, cx, y, w, f=True):
    k = w / L["word_w"]
    return f'<g transform="translate({cx-w/2:.2f},{y}) scale({k:.5f})"><g transform="translate(0,45)"><path d="{L["word"] if f else L["word_b"]}" fill="{c}" fill-rule="evenodd"/></g></g>'

def back(uid, base, shade, light, inner, ink, folds):
    pr = (f'<g opacity=".93">{mark(ink, 190, 112, 120)}{word(ink, 250, 258, 170)}'
          f'<text x="250" y="300" text-anchor="middle" font-family="Inter" font-weight="500" font-size="9.5" letter-spacing="4" fill="{ink}" opacity=".8">NÉ DE LA LAVE</text></g>')
    return tshirt(uid, base, shade, light, inner, "back", pr, folds)

OBS_T = back("o", "#17171a", "#0a0a0c", "#8a8d94", "#0c0c0e", SILVER, 1.0)
GREY_T = back("g", "#3a3d44", "#2a2c31", "#a7abb2", "#2c2e33", SILVER, 1.0)
IVO_T = back("i", "#efe9de", "#d9d0c1", "#9c9483", "#ddd4c4", OBS, .45)

BG = ("radial-gradient(50% 55% at 50% 34%,#26272d 0%,#141418 55%,#09090b 100%)")
EMBER = ("radial-gradient(70% 38% at 50% 108%,rgba(176,72,26,.30) 0%,rgba(120,40,16,.12) 45%,rgba(0,0,0,0) 75%)")

def page(w, h, shirts_css):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{FONT_FACES}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{w}px;height:{h}px;overflow:hidden;background:{EMBER},{BG};position:relative}}
.grain{{position:absolute;inset:0;opacity:.07;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='240' height='240' filter='url(%23n)'/></svg>")}}
.t{{position:absolute}}
.t svg{{display:block;width:100%;height:auto}}
.side{{filter:brightness(.72) saturate(.9)}}
{shirts_css}
</style></head><body>
<div class="t side g">{GREY_T}</div><div class="t side i">{IVO_T}</div><div class="t o">{OBS_T}</div>
<div class="grain"></div>
<script>document.fonts.ready.then(()=>{{window.__ready=true}});</script></body></html>"""

# Bureau 1440 x 800 : t-shirts dans les 70 % du haut, centre libre en bas pour le titre
desk = """
.o{width:354px;left:543px;top:72px;z-index:3}
.g{width:300px;left:318px;top:100px;z-index:2;transform:rotate(-4deg)}
.i{width:300px;left:822px;top:100px;z-index:2;transform:rotate(4deg)}
"""
# Mobile 720 x 960
mob = """
.o{width:395px;left:163px;top:118px;z-index:3}
.g{width:300px;left:-10px;top:150px;z-index:2;transform:rotate(-5deg)}
.i{width:300px;left:430px;top:150px;z-index:2;transform:rotate(5deg)}
"""
(DEST / "olave-hero-bureau-v2.html").write_text(page(1440, 800, desk), encoding="utf-8")
(DEST / "olave-hero-mobile-v2.html").write_text(page(720, 960, mob), encoding="utf-8")
print("ok")
