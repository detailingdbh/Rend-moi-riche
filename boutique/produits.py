"""Visuels produit carrés (2048 px) pour la boutique. Usage : python produits.py <logo.json> <dossier_html>"""
import json, sys
from pathlib import Path
L = json.load(open(sys.argv[1])); DEST = Path(sys.argv[2]); DEST.mkdir(parents=True, exist_ok=True)
src = open(Path(__file__).with_name("planches.py"), encoding="utf-8").read().split("BRANDS = [")[0]
sys.argv = [sys.argv[0], str(DEST)]
exec(src)
SILVER, OBS = "#cfd2d7", "#17171a"
def mark(c, x, y, s, f=True):
    return f'<g transform="translate({x},{y}) scale({s/1000:.5f})"><path d="{L["mono"] if f else L["mono_b"]}" fill="{c}" fill-rule="evenodd"/></g>'
def word(c, cx, y, w, f=True):
    k = w / L["word_w"]
    return f'<g transform="translate({cx-w/2:.2f},{y}) scale({k:.5f})"><g transform="translate(0,45)"><path d="{L["word"] if f else L["word_b"]}" fill="{c}" fill-rule="evenodd"/></g></g>'
colors = {"obsidienne": ("#17171a", "#0a0a0c", "#8a8d94", "#0c0c0e", SILVER, 1.0),
          "gris-volcan": ("#3a3d44", "#2a2c31", "#a7abb2", "#2c2e33", SILVER, 1.0),
          "ivoire": ("#efe9de", "#d9d0c1", "#9c9483", "#ddd4c4", OBS, .45)}
for name, (base, shade, light, inner, ink, folds) in colors.items():
    for view in ("front", "back"):
        pr = (f'<g opacity=".95">{mark(ink, 236, 124, 28, False)}{word(ink, 250, 160, 64, False)}</g>' if view == "front" else
              f'<g opacity=".93">{mark(ink, 190, 112, 120)}{word(ink, 250, 258, 170)}<text x="250" y="300" text-anchor="middle" font-family="Inter" font-weight="500" font-size="9.5" letter-spacing="4" fill="{ink}" opacity=".8">NÉ DE LA LAVE</text></g>')
        svg = tshirt(f"{name}{view}", base, shade, light, inner, view, pr, folds)
        html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{FONT_FACES}
body{{margin:0;width:1024px;height:1024px;background:radial-gradient(80% 70% at 50% 40%,#f4f3f0 0%,#e2e0db 100%);display:flex;align-items:center;justify-content:center}}
.t{{width:860px;margin-top:40px}}</style></head><body><div class="t">{svg}</div>
<script>document.fonts.ready.then(()=>{{window.__ready=true}});</script></body></html>"""
        (DEST / f"tshirt-{name}-{'face' if view == 'front' else 'dos'}.html").write_text(html, encoding="utf-8")
print("ok")
