"""Gros plan poitrine du t-shirt obsidienne (4:5) pour la page d'accueil. Usage : python gros_plan.py <logo.json> <dossier_html>"""
import json, sys
from pathlib import Path
L = json.load(open(sys.argv[1])); DEST = Path(sys.argv[2]); DEST.mkdir(parents=True, exist_ok=True)
src = open(Path(__file__).with_name("planches.py"), encoding="utf-8").read().split("BRANDS = [")[0]
sys.argv = [sys.argv[0], str(DEST)]
exec(src)
SILVER = "#cfd2d7"
def mark(c, x, y, s, f=True):
    return f'<g transform="translate({x},{y}) scale({s/1000:.5f})"><path d="{L["mono"] if f else L["mono_b"]}" fill="{c}" fill-rule="evenodd"/></g>'
def word(c, cx, y, w, f=True):
    k = w / L["word_w"]
    return f'<g transform="translate({cx-w/2:.2f},{y}) scale({k:.5f})"><g transform="translate(0,45)"><path d="{L["word"] if f else L["word_b"]}" fill="{c}" fill-rule="evenodd"/></g></g>'
pr = f'<g opacity=".95">{mark(SILVER, 236, 124, 28, False)}{word(SILVER, 250, 160, 64, False)}</g>'
tee = tshirt("gp", "#17171a", "#0a0a0c", "#8a8d94", "#0c0c0e", "front", pr, 1.0)
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{FONT_FACES}
*{{margin:0;padding:0}}
body{{width:800px;height:1000px;overflow:hidden;position:relative;
background:radial-gradient(70% 38% at 50% 112%,rgba(176,72,26,.26) 0%,rgba(0,0,0,0) 70%),radial-gradient(60% 55% at 50% 30%,#2a2b31 0%,#141418 60%,#09090b 100%)}}
.t{{position:absolute;width:2100px;left:-650px;top:-130px}}
.t svg{{display:block;width:100%;height:auto}}
</style></head><body><div class="t">{tee}</div>
<script>document.fonts.ready.then(()=>{{window.__ready=true}});</script></body></html>"""
(DEST / "olave-gros-plan.html").write_text(html, encoding="utf-8")
print("ok")
