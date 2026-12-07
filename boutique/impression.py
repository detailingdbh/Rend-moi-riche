"""Fichiers d'impression OLAVE pour Printful (impression DTG) : devant et dos, encre argent ou noire.

Reprend exactement la mise en page des visuels produit (produits.py), à l'échelle réelle :
1 unité de la maquette (t-shirt de 500 x 600) = 1,6 mm sur le vrai t-shirt.
Tout est en vectoriel (le texte « NÉ DE LA LAVE » est converti en tracés), donc aucune police n'est
nécessaire à l'ouverture des SVG.

Usage : python3 impression.py <logo.json> <inter-latin-500-normal.woff2> <dossier_sortie>
Puis : node render_impression.js <dossier_sortie>   (SVG -> PNG transparents)
"""
import json
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

L = json.load(open(sys.argv[1]))
FONT = TTFont(sys.argv[2])
OUT = Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)

DPI = 300
CM_PER_UNIT = 0.16
PX = CM_PER_UNIT / 2.54 * DPI            # pixels par unité de maquette
AREA_W, AREA_H = 12 * DPI, 16 * DPI      # zone d'impression Printful standard : 12 x 16 pouces (30,5 x 40,6 cm)
INKS = {"argent": "#CFD2D7", "noir": "#17171A"}


def mark(x, y, size, facets=True):
    d = L["mono"] if facets else L["mono_b"]
    return f'<path transform="translate({x:.3f},{y:.3f}) scale({size / 1000:.6f})" d="{d}"/>'


def word(cx, y, w, facets=True):
    k = w / L["word_w"]
    d = L["word"] if facets else L["word_b"]
    # nonzero : les tracés de la police se chevauchent (pointe du V) ; evenodd y creuserait un trou
    return f'<path fill-rule="nonzero" transform="translate({cx - w / 2:.3f},{y + 45 * k:.3f}) scale({k:.6f})" d="{d}"/>'


def text(s, cx, baseline, size, tracking):
    """Texte en tracés, centré sur l'encre (sans l'espacement après la dernière lettre)."""
    gs, cmap = FONT.getGlyphSet(), FONT.getBestCmap()
    k = size / FONT["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    advs = [FONT["hmtx"][n][0] * k for n in names]
    x = cx - (sum(advs) + tracking * (len(s) - 1)) / 2
    parts = []
    for n, a in zip(names, advs):
        pen = SVGPathPen(gs)
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, baseline)))
        parts.append(pen.getCommands())
        x += a + tracking
    return f'<path fill-rule="nonzero" d="{" ".join(p for p in parts if p)}"/>'


# Mises en page reprises de produits.py (coordonnées de la maquette), avec leur boîte englobante.
word_h_front = L["word_h"] * 64 / L["word_w"]
DESIGNS = {
    # dos : grand monogramme à facettes, nom, puis « NÉ DE LA LAVE »
    "dos": (mark(190, 112, 120) + word(250, 258, 170) + text("NÉ DE LA LAVE", 250, 300, 9.5, 4),
            (165, 112, 335, 300.5), 2.5),
    # devant : monogramme et nom en version pleine (sans facettes), aussi brodables
    "devant": (mark(236, 124, 28, False) + word(250, 160, 64, False),
               (218, 124, 282, 160 + word_h_front), 1.0),
}

for name, (inner, (x0, y0, x1, y1), top_cm) in DESIGNS.items():
    w_u, h_u = x1 - x0, y1 - y0
    for ink, color in INKS.items():
        # 1) logo seul, détouré, à la taille réelle (300 dpi) : SVG + PNG
        pad = 0.5
        sw, sh = (w_u + 2 * pad) * PX, (h_u + 2 * pad) * PX
        seul = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw:.0f}" height="{sh:.0f}" '
                f'viewBox="{x0 - pad} {y0 - pad} {w_u + 2 * pad} {h_u + 2 * pad}">'
                f'<title>OLAVE — {name} ({ink}) — {w_u * CM_PER_UNIT:.1f} x {h_u * CM_PER_UNIT:.1f} cm</title>'
                f'<g fill="{color}" fill-rule="evenodd">{inner}</g></svg>\n')
        (OUT / f"olave-{name}-{ink}-seul.svg").write_text(seul, encoding="utf-8")
        # 2) zone d'impression complète 12 x 16 pouces, logo centré et placé en haut
        tx = AREA_W / 2 - 250 * PX
        ty = top_cm / 2.54 * DPI - y0 * PX
        zone = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{AREA_W}" height="{AREA_H}" viewBox="0 0 {AREA_W} {AREA_H}">'
                f'<g fill="{color}" fill-rule="evenodd" transform="translate({tx:.2f},{ty:.2f}) scale({PX:.6f})">{inner}</g></svg>\n')
        (OUT / f"olave-{name}-{ink}.svg").write_text(zone, encoding="utf-8")
    print(f"{name} : {w_u * CM_PER_UNIT:.1f} x {h_u * CM_PER_UNIT:.1f} cm, à {top_cm} cm du haut de la zone")
