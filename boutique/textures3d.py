"""Textures du t-shirt 3D de l'accueil : une image par coloris, face à gauche, dos à droite, fond transparent.
Usage : python3 textures3d.py <logo.json> <dossier_polices_fontsource> <dossier_html>"""
import json, re, sys
from pathlib import Path
L = json.load(open(sys.argv[1])); FONTS = Path(sys.argv[2]); DEST = Path(sys.argv[3]); DEST.mkdir(parents=True, exist_ok=True)
src = open(Path(__file__).with_name("planches.py"), encoding="utf-8").read().split("BRANDS = [")[0]
sys.argv = [sys.argv[0], str(DEST)]
exec(src)  # tshirt()
INTER = f"@font-face{{font-family:'Inter';src:url('file://{FONTS}/inter/files/inter-latin-500-normal.woff2') format('woff2');font-weight:500;}}"
SILVER, OBS = "#cfd2d7", "#17171a"
HW = 868                      # largeur d'une moitié (face ou dos), en px
VB = (32, 36, 436, 516)       # cadrage serré autour du t-shirt (unités du dessin 500 x 600)
H = round(HW * VB[3] / VB[2])
def mark(c, x, y, s, f=True):
    return f'<g transform="translate({x},{y}) scale({s/1000:.5f})"><path d="{L["mono"] if f else L["mono_b"]}" fill="{c}" fill-rule="evenodd"/></g>'
def word(c, cx, y, w, f=True):
    k = w / L["word_w"]
    return f'<g transform="translate({cx-w/2:.2f},{y}) scale({k:.5f})"><g transform="translate(0,45)"><path d="{L["word"] if f else L["word_b"]}" fill="{c}" fill-rule="nonzero"/></g></g>'
colors = {"obsidienne": ("#17171a", "#0a0a0c", "#8a8d94", "#0c0c0e", SILVER, 1.0),
          "gris-volcan": ("#3a3d44", "#2a2c31", "#a7abb2", "#2c2e33", SILVER, 1.0),
          "ivoire": ("#efe9de", "#d9d0c1", "#9c9483", "#ddd4c4", OBS, .45)}
for name, (base, shade, light, inner, ink, folds) in colors.items():
    halves = []
    for view in ("front", "back"):
        pr = (f'<g opacity=".95">{mark(ink, 236, 124, 28, False)}{word(ink, 250, 160, 64, False)}</g>' if view == "front" else
              f'<g opacity=".93">{mark(ink, 190, 112, 120)}{word(ink, 250, 258, 170)}<text x="250" y="300" text-anchor="middle" font-family="Inter" font-weight="500" font-size="9.5" letter-spacing="4" fill="{ink}" opacity=".8">NÉ DE LA LAVE</text></g>')
        svg = tshirt(f"{name}{view}", base, shade, light, inner, view, pr, folds)
        svg = re.sub(r'<ellipse cx="250" cy="562"[^>]*/>', "", svg)          # pas d'ombre au sol : le t-shirt flotte
        svg = svg.replace('<svg viewBox="0 0 500 600" width="100%"',
                          f'<svg viewBox="{" ".join(map(str, VB))}" width="{HW}" height="{H}" preserveAspectRatio="none"')
        halves.append(svg)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{INTER}
*{{margin:0;padding:0}}html,body{{background:transparent}}body{{width:{2*HW}px;height:{H}px;display:flex}}svg{{display:block;flex:none}}</style></head>
<body>{halves[0]}{halves[1]}<script>document.fonts.ready.then(()=>{{window.__ready=true}});</script></body></html>"""
    (DEST / f"olave-3d-{name}.html").write_text(html, encoding="utf-8")
print(2 * HW, H)
