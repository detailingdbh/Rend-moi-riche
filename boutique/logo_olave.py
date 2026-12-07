"""Logo OLAVE en vectoriel pur (aucune police nécessaire à l'ouverture).

- monogramme : un « O » taillé en octogone, facettes en creux, éclat d'obsidienne au centre
- wordmark : OLAVE en Syne ExtraBold, le « A » remplacé par un cristal taillé
- lockups : principal (vertical) et horizontal
Usage : python logo.py <police_woff2> <dossier_sortie>
"""
import math
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

FONT, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
CAP = 650          # hauteur des capitales (unités de la police)
TRACK = 120        # espacement entre lettres


def geom_path(g):
    """Polygone(s) shapely -> chemin SVG (règle evenodd)."""
    polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
    out = []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            pts = list(ring.coords)[:-1]
            out.append("M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z")
    return " ".join(out)


def shard(cx, top, height, width, gap):
    """Éclat d'obsidienne à facettes (en creux), y vers le bas. gap=0 : éclat plein."""
    h, w = height, width
    pts = [(cx, top), (cx + w / 2, top + .34 * h), (cx + .28 * w, top + h), (cx - .28 * w, top + h), (cx - w / 2, top + .34 * h)]
    body = Polygon(pts)
    if not gap:
        return body
    c = (cx, top + .62 * h)
    cuts = unary_union([
        LineString([pts[0], c, pts[2]]).buffer(gap / 2, cap_style=2, join_style=2),
        LineString([pts[4], c, pts[1]]).buffer(gap / 2, cap_style=2, join_style=2),
        LineString([c, pts[3]]).buffer(gap / 2, cap_style=2, join_style=2),
    ])
    return body.difference(cuts)


def octagon(cx, cy, r):
    return Polygon([(cx + r * math.cos(math.radians(22.5 + 45 * k)), cy + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)])


def monogram(size=1000, facets=True):
    """O taillé : anneau octogonal fin + éclat d'obsidienne à facettes au centre. Boîte size x size."""
    c = size / 2
    R = .5 * size / math.cos(math.radians(22.5))
    r = R - .12 * size / math.cos(math.radians(22.5))
    ring = octagon(c, c, R).difference(octagon(c, c, r))
    h, w = .58 * size, .36 * size
    core = shard(c, c - h * .55, h, w, .022 * size if facets else 0)
    return unary_union([ring, core])



def crystal_a(x0, width, gap):
    """« A » en cristal taillé : triangle à facettes avec l'ouverture entre les jambes. y vers le bas."""
    cx, top, base = x0 + width / 2, -40, CAP
    tri = Polygon([(cx, top), (x0 + width, base), (x0, base)])
    h = base - top
    notch_top = top + .64 * h
    notch_hw = .17 * width
    notch = Polygon([(cx, notch_top), (cx + notch_hw, base + 5), (cx - notch_hw, base + 5)])
    g = tri.difference(notch)
    if not gap:
        return g
    yl = top + .40 * h
    xl = cx - (yl - top) / h * width / 2
    xr = cx + (yl - top) / h * width / 2
    cuts = unary_union([
        LineString([(cx, top - 5), (cx, notch_top)]).buffer(gap / 2, cap_style=2),
        LineString([(xl - 5, yl), (cx, notch_top)]).buffer(gap / 2, cap_style=2),
        LineString([(xr + 5, yl), (cx, notch_top)]).buffer(gap / 2, cap_style=2),
    ])
    return g.difference(cuts)

def wordmark(font_path, shard_i=True, facets=True):
    """Retourne (chemin_svg, largeur, hauteur) du mot OBSIDE, haut des capitales à y=0."""
    f = TTFont(font_path)
    gs, cmap = f.getGlyphSet(), f.getBestCmap()
    x, parts = 0.0, []
    for ch in "OLAVE":
        if ch == "A" and shard_i:
            w_box = 1080
            g = crystal_a(x, w_box, 26 if facets else 0)
            parts.append(geom_path(g))
            x += w_box + TRACK
            continue
        gname = cmap[ord(ch)]
        adv, _ = f["hmtx"][gname]
        pen = SVGPathPen(gs)
        gs[gname].draw(TransformPen(pen, (1, 0, 0, -1, x, CAP)))
        parts.append(pen.getCommands())
        x += adv + TRACK
    width = x - TRACK
    return " ".join(parts), width, CAP


def svg_doc(inner, vb_w, vb_h, color, pad=0.0, name=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad:.1f} {-pad:.1f} {vb_w + 2 * pad:.1f} {vb_h + 2 * pad:.1f}">'
            f'<title>{name}</title><g fill="{color}" fill-rule="evenodd">{inner}</g></svg>\n')


# ---------- construction ----------
mono = geom_path(monogram(1000))
mono_b = geom_path(monogram(1000, facets=False))
wm_b, _, _ = wordmark(FONT, True, facets=False)
wm_shard, wm_w, wm_h = wordmark(FONT, True)
wm_plain, wp_w, _ = wordmark(FONT, False)

# lockup principal : monogramme au-dessus, wordmark dessous
M = 1500  # taille du monogramme dans le lockup
scale_m = M / 1000
gap_v = 420
total_w = max(wm_w, M)
ox_m = (total_w - M) / 2
ox_w = (total_w - wm_w) / 2
principal = (f'<g transform="translate({ox_m:.1f},45) scale({scale_m})"><path d="{mono}"/></g>'
             f'<g transform="translate({ox_w:.1f},{45 + M + gap_v + 45:.1f})"><path d="{wm_shard}"/></g>')
principal_h = 45 + M + gap_v + 45 + CAP

# lockup horizontal : monogramme à gauche (1,7 x hauteur des capitales)
Mh = CAP * 1.75
gap_h = 300
caps_top = Mh / 2 - CAP / 2
horiz = (f'<g transform="scale({Mh / 1000:.4f})"><path d="{mono}"/></g>'
         f'<g transform="translate({Mh + gap_h:.1f},{caps_top:.1f})"><path d="{wm_shard}"/></g>')
horiz_w, horiz_h = Mh + gap_h + wm_w, Mh

COLORS = {"argent": "#CFD2D7", "noir": "#17171A", "blanc": "#FFFFFF"}
pieces = {
    "logo-principal": (principal, total_w, principal_h),
    "logo-horizontal": (horiz, horiz_w, horiz_h),
    "monogramme": (f'<path d="{mono}"/>', 1000, 1000),
    "nom": (f'<g transform="translate(0,45)"><path d="{wm_shard}"/></g>', wm_w, CAP + 45),
    "nom-classique": (f'<path d="{wm_plain}"/>', wp_w, CAP),
    "monogramme-broderie": (f'<path d="{mono_b}"/>', 1000, 1000),
    "nom-broderie": (f'<g transform="translate(0,45)"><path d="{wm_b}"/></g>', wm_w, CAP + 45),
}
for key, (inner, w, h) in pieces.items():
    for cname, hexv in COLORS.items():
        pad = 0.04 * max(w, h)
        (OUT / f"olave-{key}-{cname}.svg").write_text(svg_doc(inner, w, h, hexv, pad, f"OLAVE — {key} ({cname})"), encoding="utf-8")
print("ok", sorted(p.name for p in OUT.glob("*.svg"))[:3], "…", len(list(OUT.glob('*.svg'))), "fichiers")

import json
json.dump({"mono": mono, "mono_b": mono_b, "word": wm_shard, "word_b": wm_b, "word_w": wm_w, "word_h": CAP + 45,
           "principal": principal, "principal_w": total_w, "principal_h": principal_h,
           "horiz": horiz, "horiz_w": horiz_w, "horiz_h": horiz_h}, open(OUT / "logo.json", "w"))
