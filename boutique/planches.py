"""Génère 5 planches de marque (1080 x 1350) : logo, t-shirt face et dos, couleurs.

Les t-shirts sont dessinés en SVG avec ombres, plis, coutures et texture de tissu.
Usage : python3 planches.py <dossier_sortie>
"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
FONTS = f"file://{Path(__file__).resolve().parent}/node_modules/@fontsource"

FONT_FACES = "\n".join(
    f"@font-face{{font-family:'{fam}';src:url('{FONTS}/{pkg}/files/{pkg}-latin-{w}-normal.woff2') format('woff2');font-weight:{w};}}"
    for fam, pkg, weights in [
        ("Syne", "syne", [500, 700, 800]),
        ("Unbounded", "unbounded", [400, 600, 700]),
        ("Italiana", "italiana", [400]),
        ("Cormorant", "cormorant-garamond", [400, 500, 600]),
        ("Bodoni", "bodoni-moda", [500, 600, 700]),
        ("SpaceG", "space-grotesk", [500, 600, 700]),
        ("Inter", "inter", [400, 500, 600]),
    ]
    for w in weights
)

# ---------- emblèmes (dessinés dans une boîte 100 x 100) ----------
EMBLEMS = {
    "shard": """<g>
      <polygon points="50,2 80,36 64,98 36,98 20,36" fill="{c}"/>
      <polyline points="50,2 50,62 64,98" fill="none" stroke="{bg}" stroke-width="2.2" stroke-linejoin="round" opacity=".55"/>
      <polyline points="20,36 50,62 80,36" fill="none" stroke="{bg}" stroke-width="2.2" stroke-linejoin="round" opacity=".55"/>
      <line x1="50" y1="62" x2="36" y2="98" stroke="{bg}" stroke-width="2.2" opacity=".55"/></g>""",
    "nova": """<g>
      <path d="M50,0 Q53.5,46.5 100,50 Q53.5,53.5 50,100 Q46.5,53.5 0,50 Q46.5,46.5 50,0 Z" fill="{c}"/>
      <circle cx="50" cy="50" r="27" fill="none" stroke="{c}" stroke-width="1.6"/></g>""",
    "crescent": """<path d="M73,4 A46,46 0 1,0 73,96 A58,58 0 0,1 73,4 Z" fill="{c}"/>""",
    "constellation": """<g stroke="{c}" stroke-width="2" fill="{c}">
      <line x1="50" y1="6" x2="22" y2="92"/><line x1="50" y1="6" x2="78" y2="92"/>
      <line x1="34" y1="56" x2="66" y2="56"/><line x1="78" y1="92" x2="94" y2="74"/>
      <circle cx="50" cy="6" r="5"/><circle cx="22" cy="92" r="4"/><circle cx="78" cy="92" r="4"/>
      <circle cx="34" cy="56" r="3.2"/><circle cx="66" cy="56" r="3.2"/><circle cx="94" cy="74" r="2.6"/></g>""",
    "sirius": """<g fill="{c}">
      <path d="M50,0 L52.2,47.8 L100,50 L52.2,52.2 L50,100 L47.8,52.2 L0,50 L47.8,47.8 Z"/>
      <path d="M50,22 L51.4,48.6 L78,50 L51.4,51.4 L50,78 L48.6,51.4 L22,50 L48.6,48.6 Z" transform="rotate(45 50 50)"/>
      <circle cx="50" cy="50" r="5.5"/></g>""",
}


def emblem(kind, color, bg, x, y, size):
    s = size / 100
    return f'<g transform="translate({x},{y}) scale({s})">{EMBLEMS[kind].format(c=color, bg=bg)}</g>'


# ---------- t-shirt (boîte 500 x 560) ----------
BODY = ("M190,42 Q250,{neck} 310,42 L392,64 Q434,84 462,192 L404,224 Q386,203 373,180 "
        "L371,540 Q250,550 129,540 L127,180 Q114,203 96,224 L38,192 Q66,84 108,64 Z")


def tshirt(uid, base, shade, light, inner, view, print_svg, folds=1.0):
    neck_depth = 96 if view == "front" else 60
    body = BODY.format(neck=neck_depth)
    if view == "front":
        neck_inner = '<path d="M193,43 Q250,92 307,43 Q250,58 193,43 Z" fill="{inner}"/>'.format(inner=inner)
        label = ""
        rib = f'<path d="M190,42 Q250,{neck_depth} 310,42" fill="none" stroke="{shade}" stroke-width="11" opacity=".55"/>' \
              f'<path d="M190,42 Q250,{neck_depth} 310,42" fill="none" stroke="{light}" stroke-width="1.2" opacity=".35" transform="translate(0,5)"/>'
    else:
        neck_inner = ""
        label = ""
        rib = f'<path d="M190,42 Q250,{neck_depth} 310,42" fill="none" stroke="{shade}" stroke-width="9" opacity=".5"/>'
    return f"""
<svg viewBox="0 0 500 600" width="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <clipPath id="c{uid}"><path d="{body}"/></clipPath>
    <linearGradient id="side{uid}" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" stop-color="#000" stop-opacity="{0.12 + 0.22 * folds:.2f}"/>
      <stop offset=".22" stop-color="#000" stop-opacity=".04"/>
      <stop offset=".5" stop-color="#fff" stop-opacity=".05"/>
      <stop offset=".78" stop-color="#000" stop-opacity=".04"/>
      <stop offset="1" stop-color="#000" stop-opacity="{0.12 + 0.24 * folds:.2f}"/>
    </linearGradient>
    <linearGradient id="vert{uid}" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity=".07"/>
      <stop offset=".55" stop-color="#000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity=".22"/>
    </linearGradient>
    <filter id="blur{uid}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
    <filter id="soft{uid}" filterUnits="userSpaceOnUse" x="0" y="480" width="500" height="120"><feGaussianBlur stdDeviation="14"/></filter>
    <filter id="grain{uid}" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="{7 if view == 'front' else 11}"/>
      <feColorMatrix type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .55 0"/>
    </filter>
  </defs>
  <ellipse cx="250" cy="562" rx="170" ry="12" fill="#000" opacity="{0.25 + 0.2 * folds:.2f}" filter="url(#soft{uid})"/>
  <path d="{body}" fill="{base}"/>
  <g clip-path="url(#c{uid})">
    {print_svg}
    <rect width="500" height="600" fill="url(#side{uid})"/>
    <rect width="500" height="600" fill="url(#vert{uid})"/>
    <g filter="url(#blur{uid})" fill="none" stroke-linecap="round" opacity="{folds}">
      <path d="M132,190 Q170,262 152,350" stroke="#000" stroke-width="20" opacity=".20"/>
      <path d="M368,190 Q330,270 350,360" stroke="#000" stroke-width="20" opacity=".20"/>
      <path d="M170,430 Q215,470 205,535" stroke="#000" stroke-width="16" opacity=".14"/>
      <path d="M318,410 Q290,470 312,535" stroke="#000" stroke-width="14" opacity=".12"/>
      <path d="M60,150 Q90,120 120,110" stroke="#000" stroke-width="14" opacity=".18"/>
      <path d="M440,150 Q410,120 380,110" stroke="#000" stroke-width="14" opacity=".18"/>
    </g>
    <rect width="500" height="600" filter="url(#grain{uid})" opacity="{0.10 * folds + 0.02:.3f}"/>
    <g fill="none" stroke="{light}" stroke-width="1.1" stroke-dasharray="3.5 3" opacity=".30">
      <path d="M131,527 Q250,537 369,527"/>
      <path d="M48,184 L100,212"/><path d="M452,184 L400,212"/>
      <path d="M127,180 Q120,120 108,66"/><path d="M373,180 Q380,120 392,66"/>
    </g>
  </g>
  {neck_inner}{label}{rib}
  <path d="{body}" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="1.2"/>
</svg>"""


def board(b):
    uid = b["key"]
    fg, bg = b["print"], b["base"]
    front_print = (
        f'<g opacity=".93">{emblem(b["emblem"], fg, bg, 237, 128, 26)}'
        f'<text x="250" y="176" text-anchor="middle" font-family="{b["font"]}" font-weight="{b["weight"]}" '
        f'font-size="{b["front_size"]}" letter-spacing="{b["front_ls"]}" fill="{fg}" data-fit="76" data-mode="exact">{b["name"]}</text></g>'
    )
    back_print = (
        f'<g opacity=".93">{emblem(b["emblem"], fg, bg, 195, 118, 110)}'
        f'<text x="250" y="292" text-anchor="middle" font-family="{b["font"]}" font-weight="{b["weight"]}" '
        f'font-size="{b["back_size"]}" letter-spacing="{b["back_ls"]}" fill="{fg}" data-fit="176" data-mode="exact">{b["name"]}</text>'
        f'<text x="250" y="320" text-anchor="middle" font-family="Inter" font-weight="500" font-size="10.5" '
        f'letter-spacing="4" fill="{fg}" opacity=".8" data-fit="176" data-mode="max">{b["back_line"]}</text></g>'
    )
    folds = b.get("folds", 1.0)
    front = tshirt(uid + "f", b["base"], b["shade"], b["light"], b["inner"], "front", front_print, folds)
    back = tshirt(uid + "b", b["base"], b["shade"], b["light"], b["inner"], "back", back_print, folds)
    detail_row = details(b)
    chips = "".join(
        f'<div class="chip"><span style="background:{hexv}"></span><b>{nom}</b><i>{hexv}</i></div>'
        for nom, hexv in b["palette"]
    )
    logo = (f'<svg viewBox="0 0 100 100" class="emb">{EMBLEMS[b["emblem"]].format(c=b["ink"], bg=b["bg1"])}</svg>')
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
{FONT_FACES}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:Inter,sans-serif;color:{b['ink']};
  background:radial-gradient(120% 80% at 50% 38%, {b['bg2']} 0%, {b['bg1']} 70%);}}
.top{{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;
  font:500 15px Inter;letter-spacing:5px;text-transform:uppercase;opacity:.6}}
.lock{{position:absolute;top:118px;left:0;right:0;text-align:center}}
.emb{{width:64px;height:64px;display:block;margin:0 auto 22px}}
.word{{font-family:{b['font']};font-weight:{b['weight']};font-size:{b['board_size']}px;letter-spacing:{b['board_ls']}px;line-height:1;
  margin-right:-{b['board_ls']}px}}
.tag{{margin-top:22px;font:{b['tag_style']} 26px {b['tag_font']};letter-spacing:1px;opacity:.85}}
.tees{{position:absolute;top:360px;left:40px;right:40px;display:flex;gap:10px}}
.tee{{flex:1;text-align:center}}
.cap{{margin-top:-10px;font:500 13px Inter;letter-spacing:5px;opacity:.55}}
.details{{position:absolute;top:985px;left:56px;right:56px;display:flex;gap:20px}}
.det{{flex:1;display:flex;flex-direction:column;align-items:center;gap:10px}}
.det svg{{height:150px;width:100%}}
.det .cap{{margin-top:0}}
.foot{{position:absolute;left:56px;right:56px;bottom:52px;display:flex;justify-content:space-between;align-items:flex-end;gap:30px}}
.meta{{font:400 15px/1.7 Inter;opacity:.78;max-width:470px}}
.meta b{{font-weight:600;opacity:1}}
.chips{{display:flex;gap:18px}}
.chip{{display:flex;flex-direction:column;gap:6px;font:500 12px Inter;letter-spacing:.5px;width:104px}}
.chip span{{display:block;height:64px;border-radius:6px;border:1px solid rgba(127,127,127,.35)}}
.chip i{{font-style:normal;opacity:.6;font-size:11px;letter-spacing:1px}}
</style></head><body>
<div class="top"><span>Concept {b['num']} / 05</span><span>{b['meaning']}</span></div>
<div class="lock">{logo}<div class="word">{b['name']}</div><div class="tag">{b['tagline']}</div></div>
<div class="tees"><div class="tee">{front}<div class="cap">FACE</div></div><div class="tee">{back}<div class="cap">DOS</div></div></div>
{detail_row}
<div class="foot"><div class="meta">{b['spec']}</div><div class="chips">{chips}</div></div>
<script>
document.fonts.ready.then(() => {{
  document.querySelectorAll('[data-fit]').forEach((t) => {{
    const W = +t.dataset.fit;
    for (let i = 0; i < 4; i++) {{
      const L = t.getComputedTextLength();
      if (!L || (t.dataset.mode === 'max' && L <= W)) break;
      const k = W / L;
      t.setAttribute('font-size', (+t.getAttribute('font-size') * k).toFixed(2));
      t.setAttribute('letter-spacing', (+t.getAttribute('letter-spacing') * k).toFixed(2));
    }}
  }});
  window.__ready = true;
}});
</script>
</body></html>"""


def details(b):
    """Trois détails : zoom broderie, étiquette tissée, étiquette carton."""
    uid, base, fg, ink = b["key"], b["base"], b["print"], b["ink"]
    satin = (f'<pattern id="satin{uid}" width="2.4" height="2.4" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">'
             f'<line x1="0" y1="0" x2="0" y2="2.4" stroke="#000" stroke-opacity=".28" stroke-width=".8"/></pattern>')
    grain = (f'<filter id="dg{uid}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2"/>'
             f'<feColorMatrix type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .6 0"/></filter>'
             f'<filter id="relief{uid}"><feDropShadow dx=".6" dy="1.2" stdDeviation=".8" flood-color="#000" flood-opacity=".55"/></filter>')
    zoom = f"""<svg viewBox="0 0 300 150"><defs>{satin}{grain}<clipPath id="zc{uid}"><circle cx="150" cy="75" r="72"/></clipPath></defs>
      <circle cx="150" cy="75" r="74" fill="none" stroke="{ink}" stroke-opacity=".35" stroke-width="1"/>
      <g clip-path="url(#zc{uid})"><rect width="300" height="150" fill="{base}"/>
        <rect width="300" height="150" filter="url(#dg{uid})" opacity=".14"/>
        <g filter="url(#relief{uid})">{emblem(b['emblem'], fg, base, 112, 37, 76)}</g>
        {emblem(b['emblem'], f'url(#satin{uid})', base, 112, 37, 76)}
        <circle cx="150" cy="75" r="72" fill="url(#vg{uid})"/></g>
      <defs><radialGradient id="vg{uid}"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="{0.08 + 0.27 * b.get('folds', 1.0):.2f}"/></radialGradient></defs>
    </svg>"""
    label_bg, label_fg = (fg, base)
    label = f"""<svg viewBox="0 0 300 150"><defs>
      <pattern id="weave{uid}" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="3" fill="{label_bg}"/>
        <line x1="0" y1="1.5" x2="3" y2="1.5" stroke="#000" stroke-opacity=".10" stroke-width="1"/></pattern></defs>
      <rect x="20" y="20" width="260" height="110" rx="2" fill="{base}"/>
      <rect x="20" y="20" width="260" height="110" rx="2" filter="url(#dg{uid})" opacity=".12"/>
      <g filter="url(#relief{uid})"><rect x="78" y="42" width="144" height="66" fill="url(#weave{uid})"/></g>
      <line x1="84" y1="42" x2="84" y2="108" stroke="{label_fg}" stroke-opacity=".35" stroke-dasharray="2 2"/>
      <line x1="216" y1="42" x2="216" y2="108" stroke="{label_fg}" stroke-opacity=".35" stroke-dasharray="2 2"/>
      {emblem(b['emblem'], label_fg, label_bg, 142, 50, 16)}
      <text x="150" y="84" text-anchor="middle" font-family="{b['font']}" font-weight="{b['weight']}" font-size="14" letter-spacing="3" fill="{label_fg}" data-fit="96" data-mode="exact">{b['name']}</text>
      <text x="150" y="99" text-anchor="middle" font-family="Inter" font-weight="600" font-size="6.5" letter-spacing="2" fill="{label_fg}" opacity=".75" data-fit="120" data-mode="max">COLLECTION 01 · TAILLE M</text>
    </svg>"""
    tag = f"""<svg viewBox="0 0 300 150">
      <path d="M150,4 C150,20 138,24 140,34" fill="none" stroke="{ink}" stroke-opacity=".6" stroke-width="1.2"/>
      <g filter="url(#relief{uid})"><rect x="112" y="30" width="76" height="116" rx="4" fill="{ink}"/></g>
      <circle cx="150" cy="42" r="4" fill="{b['bg1']}"/>
      {emblem(b['emblem'], b['bg1'], ink, 136, 62, 28)}
      <text x="150" y="112" text-anchor="middle" font-family="{b['font']}" font-weight="{b['weight']}" font-size="11" letter-spacing="2" fill="{b['bg1']}" data-fit="58" data-mode="exact">{b['name']}</text>
      <text x="150" y="128" text-anchor="middle" font-family="Inter" font-weight="500" font-size="5.5" letter-spacing="1.6" fill="{b['bg1']}" opacity=".7">ÉDITION 01</text>
    </svg>"""
    return (f'<div class="details"><div class="det">{zoom}<div class="cap">BRODERIE</div></div>'
            f'<div class="det">{label}<div class="cap">ÉTIQUETTE TISSÉE</div></div>'
            f'<div class="det">{tag}<div class="cap">ÉTIQUETTE CARTON</div></div></div>')


BRANDS = [
    dict(key="obside", num="01", name="OBSIDE", meaning="Obsidienne · pierre volcanique",
         tagline="Forgé dans le noir.", emblem="shard",
         font="Syne", weight=800, board_size=118, board_ls=14, front_size=15, front_ls=4.5, back_size=40, back_ls=10,
         tag_font="Cormorant", tag_style="italic 500",
         back_line="FORGÉ DANS LE NOIR", base="#17171a", shade="#0a0a0c", light="#8a8d94", inner="#0c0c0e",
         print="#cfd2d7", ink="#e9eaec", bg1="#07070a", bg2="#1d1e24",
         palette=[("Obsidienne", "#17171A"), ("Argent", "#CFD2D7"), ("Gris volcan", "#3A3D44")],
         spec="<b>T-shirt épais 240 g/m²</b>, coupe oversize.<br>Face : logo brodé argent.<br>Dos : grand éclat d'obsidienne en sérigraphie."),
    dict(key="novae", num="02", name="NOVAE", meaning="Étoiles qui s'allument d'un coup",
         tagline="Brille d'un coup.", emblem="nova",
         font="Unbounded", weight=600, board_size=104, board_ls=12, front_size=13, front_ls=4, back_size=36, back_ls=9,
         tag_font="Cormorant", tag_style="italic 500",
         back_line="LUMIÈRE · PARIS", base="#1b2442", shade="#0f1528", light="#8f9bbf", inner="#111829",
         print="#ede6d6", ink="#ede6d6", bg1="#060a17", bg2="#16203f",
         palette=[("Bleu nuit", "#1B2442"), ("Ivoire", "#EDE6D6"), ("Or pâle", "#C9A86A")],
         spec="<b>T-shirt épais 240 g/m²</b>, coupe droite.<br>Face : étoile et nom brodés ivoire.<br>Dos : nova géante en sérigraphie ivoire."),
    dict(key="selene", num="03", folds=0.45, name="SÉLÈNE", meaning="Déesse grecque de la Lune",
         tagline="L'élégance de la nuit.", emblem="crescent",
         font="Italiana", weight=400, board_size=116, board_ls=16, front_size=17, front_ls=5, back_size=44, back_ls=12,
         tag_font="Cormorant", tag_style="italic 500",
         back_line="MAISON DE LA NUIT", base="#efe9de", shade="#d9d0c1", light="#9c9483", inner="#ddd4c4",
         print="#2b2a28", ink="#2b2a28", bg1="#cfc7bb", bg2="#f4f0ea",
         palette=[("Ivoire", "#EFE9DE"), ("Anthracite", "#2B2A28"), ("Sable", "#CDBFA8")],
         spec="<b>T-shirt épais 240 g/m²</b>, coupe droite.<br>Face : croissant et nom brodés anthracite.<br>Dos : grande lune en sérigraphie ton sur ton."),
    dict(key="astryn", num="04", name="ASTRYN", meaning="Nom inventé · de « astre »",
         tagline="Trace ta propre constellation.", emblem="constellation",
         font="SpaceG", weight=700, board_size=110, board_ls=18, front_size=14, front_ls=5, back_size=38, back_ls=12,
         tag_font="Cormorant", tag_style="italic 500",
         back_line="CHACUN SA CONSTELLATION", base="#44474d", shade="#2c2e33", light="#a7abb2", inner="#2e3035",
         print="#e8e8e3", ink="#e8e8e3", bg1="#0e0f11", bg2="#24272c",
         palette=[("Gris délavé", "#44474D"), ("Blanc cassé", "#E8E8E3"), ("Bleu acier", "#6B7A8F")],
         spec="<b>T-shirt délavé 240 g/m²</b>, coupe oversize.<br>Face : constellation brodée blanc cassé.<br>Dos : constellation géante en sérigraphie."),
    dict(key="sirian", num="05", folds=0.6, name="SIRIAN", meaning="De Sirius · l'étoile la plus brillante",
         tagline="La plus brillante.", emblem="sirius",
         font="Bodoni", weight=600, board_size=112, board_ls=14, front_size=16, front_ls=4.5, back_size=42, back_ls=11,
         tag_font="Cormorant", tag_style="italic 500",
         back_line="L'ÉTOILE LA PLUS BRILLANTE", base="#c9b99b", shade="#ad9c7d", light="#6f6450", inner="#b3a283",
         print="#2a231c", ink="#efe7da", bg1="#120f0b", bg2="#2c241b",
         palette=[("Sable", "#C9B99B"), ("Brun profond", "#2A231C"), ("Or", "#B8955A")],
         spec="<b>T-shirt épais 240 g/m²</b>, coupe droite.<br>Face : étoile et nom brodés brun.<br>Dos : grande étoile à 8 branches en sérigraphie."),
]

for b in BRANDS:
    (OUT / f"{b['num']}-{b['key']}.html").write_text(board(b), encoding="utf-8")
print("ok", len(BRANDS))
