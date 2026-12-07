"""Collection 01 OLAVE : 5 planches (1080 x 1350).
Usage : python collection.py <logo.json> <dossier_sortie>"""
import json
import sys
from pathlib import Path

L = json.load(open(sys.argv[1]))
DEST = Path(sys.argv[2])
DEST.mkdir(parents=True, exist_ok=True)
src = open(Path(__file__).with_name("planches.py"), encoding="utf-8").read().split("BRANDS = [")[0]
sys.argv = [sys.argv[0], str(DEST)]
exec(src)  # FONT_FACES, tshirt()

SILVER, OBS, VOLCAN, IVORY, ECRU = "#cfd2d7", "#17171a", "#3a3d44", "#efe9de", "#e6dece"


def mark(color, x, y, size, facets=True):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({size / 1000:.5f})">'
            f'<path d="{L["mono"] if facets else L["mono_b"]}" fill="{color}" fill-rule="evenodd"/></g>')


def word(color, cx, y, width, facets=True):
    k = width / L["word_w"]
    return (f'<g transform="translate({cx - width / 2:.2f},{y:.1f}) scale({k:.5f})"><g transform="translate(0,45)">'
            f'<path d="{L["word"] if facets else L["word_b"]}" fill="{color}" fill-rule="evenodd"/></g></g>')


def word_h(width):
    return L["word_h"] * width / L["word_w"]


def common_defs(uid, light=False):
    k = .45 if light else 1.0
    return f"""<defs>
  <filter id="bl{uid}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
  <filter id="gr{uid}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="5"/>
    <feColorMatrix type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .55 0"/></filter>
  <linearGradient id="sd{uid}" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity="{.12 + .22 * k:.2f}"/>
    <stop offset=".25" stop-color="#000" stop-opacity=".03"/><stop offset=".5" stop-color="#fff" stop-opacity=".05"/>
    <stop offset=".75" stop-color="#000" stop-opacity=".03"/><stop offset="1" stop-color="#000" stop-opacity="{.12 + .24 * k:.2f}"/></linearGradient>
  <linearGradient id="vt{uid}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/>
    <stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="{.08 + .14 * k:.2f}"/></linearGradient>
  <filter id="sh{uid}" filterUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><feGaussianBlur stdDeviation="14"/></filter>
</defs>"""


def shading(uid, w, h, light=False):
    return (f'<rect width="{w}" height="{h}" fill="url(#sd{uid})"/><rect width="{w}" height="{h}" fill="url(#vt{uid})"/>'
            f'<rect width="{w}" height="{h}" filter="url(#gr{uid})" opacity="{.06 if light else .11}"/>')


# ---------------------------------------------------------------- sweat à capuche
HOOD_BODY = ("M205,74 L122,98 Q88,112 74,182 L40,458 L42,504 L100,510 L104,466 L148,244 L150,532 L150,572 "
             "L410,572 L410,532 L412,244 L456,466 L460,510 L518,504 L520,458 L486,182 Q472,112 438,98 L355,74 Q280,150 205,74 Z")


def hoodie(uid, base, ink, view="front", light=False):
    dark = "#000"
    folds = .45 if light else 1.0
    if view == "front":
        hood = (f'<path d="M198,80 Q200,22 280,18 Q360,22 362,80 Q330,62 280,62 Q230,62 198,80 Z" fill="{base}"/>'
                f'<path d="M198,80 Q200,22 280,18 Q360,22 362,80" fill="none" stroke="{dark}" stroke-opacity=".3"/>'
                f'<path d="M205,76 Q280,158 355,76 Q340,40 280,36 Q220,40 205,76 Z" fill="{dark}" opacity=".55"/>'
                f'<path d="M205,76 Q280,158 355,76" fill="none" stroke="{base}" stroke-width="12"/>'
                f'<path d="M205,76 Q280,158 355,76" fill="none" stroke="{dark}" stroke-opacity=".25" stroke-width="12"/>')
        strings = (f'<g stroke="{ink if light else "#d9d9d6"}" stroke-opacity=".85" stroke-width="4" stroke-linecap="round" fill="none">'
                   f'<path d="M258,118 Q254,190 250,262"/><path d="M302,118 Q306,190 310,262"/></g>'
                   f'<g fill="{"#2b2b2b" if light else "#9a9ca1"}"><rect x="246" y="258" width="8" height="16" rx="2"/><rect x="306" y="258" width="8" height="16" rx="2"/></g>')
        pocket = (f'<path d="M190,410 L370,410 L398,528 L162,528 Z" fill="{dark}" opacity=".07"/>'
                  f'<path d="M190,410 L370,410 M190,410 L162,528 M370,410 L398,528" fill="none" stroke="{dark}" stroke-opacity=".28" stroke-width="2"/>'
                  f'<path d="M197,417 L363,417" fill="none" stroke="{SILVER if not light else "#777"}" stroke-opacity=".3" stroke-dasharray="3 3"/>')
        logo = f'<g opacity=".95">{mark(ink, 257, 292, 46, False)}{word(ink, 280, 350, 92, False)}</g>'
    else:
        hood = (f'<path d="M196,80 Q200,30 280,28 Q360,30 364,80 L372,206 Q280,236 188,206 Z" fill="{base}"/>'
                f'<path d="M280,30 L280,226" stroke="{dark}" stroke-opacity=".25" stroke-width="2"/>'
                f'<path d="M188,206 Q280,236 372,206" fill="none" stroke="{dark}" stroke-opacity=".3" stroke-width="2"/>')
        strings, pocket = "", ""
        logo = (f'<g opacity=".93">{mark(ink, 220, 262, 120)}{word(ink, 280, 400, 176)}'
                f'<text x="280" y="446" text-anchor="middle" font-family="Inter" font-weight="500" font-size="10" letter-spacing="4" fill="{ink}" opacity=".8">NÉ DE LA LAVE</text></g>')
    ribs = "".join(f'<line x1="{x}" y1="536" x2="{x}" y2="570" />' for x in range(156, 410, 6))
    cuffs = "".join(f'<line x1="{40 + i * 6}" y1="{462 - i * .4:.1f}" x2="{42 + i * 6}" y2="{506 + i * .4:.1f}"/>' for i in range(10)) + \
            "".join(f'<line x1="{458 + i * 6}" y1="{466 - i * .4:.1f}" x2="{460 + i * 6}" y2="{510 - i * .4:.1f}"/>' for i in range(10))
    return f"""<svg viewBox="0 0 560 620" width="100%" xmlns="http://www.w3.org/2000/svg">{common_defs(uid, light)}
  <clipPath id="hc{uid}"><path d="{HOOD_BODY}"/></clipPath>
  <ellipse cx="280" cy="592" rx="190" ry="12" fill="#000" opacity="{.25 + .2 * folds:.2f}" filter="url(#sh{uid})"/>
  {hood if view == "back" else ""}
  <path d="{HOOD_BODY}" fill="{base}"/>
  <g clip-path="url(#hc{uid})">
    {logo}{pocket}
    <g stroke="{dark}" stroke-opacity=".22" stroke-width="1.4">{ribs}{cuffs}</g>
    <path d="M150,534 L410,534 M40,460 L104,466 M456,466 L520,460" stroke="{dark}" stroke-opacity=".3" stroke-width="2"/>
    <g filter="url(#bl{uid})" fill="none" stroke-linecap="round" opacity="{folds}">
      <path d="M150,250 Q182,330 166,420" stroke="#000" stroke-width="22" opacity=".2"/>
      <path d="M410,250 Q378,330 394,420" stroke="#000" stroke-width="22" opacity=".2"/>
      <path d="M88,200 Q76,320 66,440" stroke="#000" stroke-width="16" opacity=".18"/>
      <path d="M472,200 Q484,320 494,440" stroke="#000" stroke-width="16" opacity=".18"/>
    </g>
    {shading(uid, 560, 620, light)}
  </g>
  {hood if view == "front" else ""}{strings}
  <path d="{HOOD_BODY}" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="1.2"/>
</svg>"""


# ---------------------------------------------------------------- casquette
def cap(uid, base, ink, light=False):
    crown = "M92,252 C92,118 170,62 260,62 C350,62 428,118 428,252 Z"
    brim = "M98,246 Q260,270 422,246 L436,264 Q444,314 402,340 Q260,374 118,340 Q76,314 84,264 Z"
    under = "M98,246 Q260,270 422,246 L436,264 Q260,296 84,264 Z"
    return f"""<svg viewBox="0 0 520 400" width="100%" xmlns="http://www.w3.org/2000/svg">{common_defs(uid, light)}
  <radialGradient id="hl{uid}" cx=".45" cy=".3" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></radialGradient>
  <ellipse cx="260" cy="366" rx="170" ry="10" fill="#000" opacity=".45" filter="url(#sh{uid})"/>
  <clipPath id="cc{uid}"><path d="{crown}"/></clipPath><clipPath id="bc{uid}"><path d="{brim}"/></clipPath>
  <path d="{crown}" fill="{base}"/>
  <g clip-path="url(#cc{uid})">
    <path d="M260,64 C200,80 168,160 172,252 M260,64 C320,80 352,160 348,252 M260,64 L260,252" fill="none" stroke="#000" stroke-opacity=".28" stroke-width="2"/>
    <path d="M260,64 C204,82 174,160 178,252 M260,64 C316,82 346,160 342,252" fill="none" stroke="{SILVER if not light else '#888'}" stroke-opacity=".2" stroke-dasharray="3 3"/>
    {mark(ink, 220, 116, 80, False)}
    <rect width="520" height="400" fill="url(#hl{uid})"/>
    <rect width="520" height="400" filter="url(#gr{uid})" opacity=".1"/>
    <path d="M92,240 Q260,262 428,240" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="5"/>
  </g>
  <circle cx="196" cy="118" r="4" fill="#000" opacity=".45"/><circle cx="324" cy="118" r="4" fill="#000" opacity=".45"/>
  <ellipse cx="260" cy="64" rx="13" ry="6" fill="{base}" stroke="#000" stroke-opacity=".35"/>
  <path d="{brim}" fill="{base}"/>
  <g clip-path="url(#bc{uid})">
    <path d="{under}" fill="#000" opacity=".35"/><linearGradient id="bg{uid}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".45"/><stop offset=".35" stop-color="#000" stop-opacity="0"/><stop offset=".7" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient><rect y="240" width="520" height="140" fill="url(#bg{uid})"/>
    <path d="M92,278 Q260,312 428,278 M98,294 Q260,330 422,294 M106,310 Q260,346 414,310" fill="none" stroke="{SILVER if not light else '#777'}" stroke-opacity=".28" stroke-dasharray="3 3"/>
    <rect width="520" height="400" fill="url(#hl{uid})" opacity=".8"/>
    <rect width="520" height="400" filter="url(#gr{uid})" opacity=".1"/>
  </g>
  <path d="{crown}" fill="none" stroke="#000" stroke-opacity=".35"/><path d="{brim}" fill="none" stroke="#000" stroke-opacity=".35"/>
</svg>"""


# ---------------------------------------------------------------- bonnet
def beanie(uid, base, ink):
    crown = "M112,300 C102,130 172,48 260,48 C348,48 418,130 408,300 Z"
    cuff = "M98,282 L422,282 L428,388 Q260,406 92,388 Z"
    ribs_c = "".join(f'<line x1="{260 + (x - 260) * .32:.1f}" y1="60" x2="{x}" y2="300"/>' for x in range(112, 412, 9))
    ribs_k = "".join(f'<line x1="{x}" y1="284" x2="{x}" y2="398"/>' for x in range(96, 428, 9))
    return f"""<svg viewBox="0 0 520 440" width="100%" xmlns="http://www.w3.org/2000/svg">{common_defs(uid)}
  <radialGradient id="hb{uid}" cx=".42" cy=".3" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></radialGradient>
  <ellipse cx="260" cy="410" rx="180" ry="12" fill="#000" opacity=".45" filter="url(#sh{uid})"/>
  <clipPath id="bcr{uid}"><path d="{crown}"/></clipPath><clipPath id="bcu{uid}"><path d="{cuff}"/></clipPath>
  <path d="{crown}" fill="{base}"/>
  <g clip-path="url(#bcr{uid})"><g stroke="#000" stroke-opacity=".28" stroke-width="3.2">{ribs_c}</g>
    <g stroke="#fff" stroke-opacity=".05" stroke-width="2" transform="translate(4,0)">{ribs_c}</g>
    <rect width="520" height="440" fill="url(#hb{uid})"/></g>
  <path d="{cuff}" fill="{base}"/>
  <g clip-path="url(#bcu{uid})"><g stroke="#000" stroke-opacity=".3" stroke-width="3.2">{ribs_k}</g>
    <g stroke="#fff" stroke-opacity=".05" stroke-width="2" transform="translate(4,0)">{ribs_k}</g>
    <rect width="520" height="440" fill="url(#hb{uid})" opacity=".8"/>
    <path d="M98,284 L422,284" stroke="#000" stroke-opacity=".45" stroke-width="6"/></g>
  {mark(ink, 228, 302, 64, False)}
  <path d="{crown}" fill="none" stroke="#000" stroke-opacity=".35"/><path d="{cuff}" fill="none" stroke="#000" stroke-opacity=".35"/>
</svg>"""


# ---------------------------------------------------------------- sac en toile
def tote(uid):
    body = "M92,178 L428,178 L440,540 L80,540 Z"
    return f"""<svg viewBox="0 0 520 580" width="100%" xmlns="http://www.w3.org/2000/svg">{common_defs(uid, True)}
  <pattern id="cv{uid}" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="{ECRU}"/>
    <path d="M0,1 L4,1 M1,0 L1,4" stroke="#8a7f68" stroke-opacity=".10" stroke-width="1"/></pattern>
  <ellipse cx="260" cy="556" rx="190" ry="12" fill="#000" opacity=".4" filter="url(#sh{uid})"/>
  <g fill="none" stroke="{ECRU}" stroke-width="22" stroke-linecap="round">
    <path d="M168,184 C168,60 222,40 238,40 M352,184 C352,60 298,40 282,40 M238,40 L282,40"/></g>
  <g fill="none" stroke="#000" stroke-opacity=".15" stroke-width="22"><path d="M168,184 C168,60 222,40 238,40 M352,184 C352,60 298,40 282,40" /></g>
  <g fill="none" stroke="#8a7f68" stroke-opacity=".4" stroke-dasharray="3 3"><path d="M160,184 C160,62 220,32 240,32 L280,32 C300,32 360,62 360,184"/></g>
  <path d="{body}" fill="url(#cv{uid})"/>
  <clipPath id="tc{uid}"><path d="{body}"/></clipPath>
  <g clip-path="url(#tc{uid})">
    {mark(OBS, 200, 260, 120)}{word(OBS, 260, 410, 210)}
    <text x="260" y="470" text-anchor="middle" font-family="Inter" font-weight="500" font-size="11" letter-spacing="5" fill="{OBS}" opacity=".75">NÉ DE LA LAVE</text>
    <path d="M92,196 L428,196" stroke="#8a7f68" stroke-opacity=".35" stroke-dasharray="3 3"/>
    <rect x="80" y="178" width="360" height="362" filter="url(#bl{uid})" fill="none"/>
    {shading(uid, 520, 580, True)}
  </g>
  <path d="{body}" fill="none" stroke="#000" stroke-opacity=".25"/>
</svg>"""


# ---------------------------------------------------------------- emballage
def mailer(uid):
    bag = "M70,96 L450,96 L450,470 L70,470 Z"
    return f"""<svg viewBox="0 0 520 560" width="100%" xmlns="http://www.w3.org/2000/svg">{common_defs(uid)}
  <linearGradient id="gl{uid}" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".6" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#000" stop-opacity=".2"/></linearGradient>
  <ellipse cx="260" cy="488" rx="200" ry="12" fill="#000" opacity=".5" filter="url(#sh{uid})"/>
  <path d="{bag}" fill="#121214"/>
  <rect x="70" y="96" width="380" height="34" fill="#0b0b0d"/>
  <path d="M70,130 L450,130" stroke="#fff" stroke-opacity=".08"/>
  {mark(SILVER, 215, 206, 90)}{word(SILVER, 260, 324, 190)}
  <text x="260" y="378" text-anchor="middle" font-family="Inter" font-weight="500" font-size="11" letter-spacing="5" fill="{SILVER}" opacity=".7">NÉ DE LA LAVE</text>
  <text x="260" y="446" text-anchor="middle" font-family="Inter" font-weight="400" font-size="9" letter-spacing="3" fill="{SILVER}" opacity=".45">@OLAVE · COLLECTION 01</text>
  <path d="{bag}" fill="url(#gl{uid})"/>
  <rect x="70" y="96" width="380" height="374" filter="url(#gr{uid})" opacity=".06"/>
  <g transform="translate(318,388) rotate(-8)"><rect width="170" height="110" rx="3" fill="{IVORY}"/>
    <rect width="170" height="110" rx="3" fill="url(#gl{uid})"/>
    {mark(OBS, 72, 14, 26, False)}
    <text x="85" y="62" text-anchor="middle" font-family="Cormorant" font-style="italic" font-weight="500" font-size="15" fill="{OBS}">Merci d'avoir choisi</text>
    {word(OBS, 85, 72, 64)}</g>
</svg>"""


def hoodie_details():
    sat = ('<pattern id="sat" width="2.4" height="2.4" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">'
           '<line x1="0" y1="0" x2="0" y2="2.4" stroke="#000" stroke-opacity=".3" stroke-width=".8"/></pattern>'
           '<filter id="rl"><feDropShadow dx=".6" dy="1.2" stdDeviation=".8" flood-color="#000" flood-opacity=".6"/></filter>'
           '<filter id="g0" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2"/>'
           '<feColorMatrix type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .6 0"/></filter>')
    def circle(i, inner):
        return (f'<svg viewBox="0 0 200 200" style="height:190px"><defs>{sat if i == 0 else ""}<clipPath id="dc{i}"><circle cx="100" cy="100" r="92"/></clipPath>'
                f'<radialGradient id="dv{i}"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></radialGradient></defs>'
                f'<circle cx="100" cy="100" r="95" fill="none" stroke="#e9eaec" stroke-opacity=".3"/>'
                f'<g clip-path="url(#dc{i})"><rect width="200" height="200" fill="{OBS}"/><rect width="200" height="200" filter="url(#g0)" opacity=".16"/>'
                f'{inner}<circle cx="100" cy="100" r="92" fill="url(#dv{i})"/></g></svg>')
    emb = f'<g filter="url(#rl)">{mark(SILVER, 52, 52, 96, False)}</g>{mark("url(#sat)", 52, 52, 96, False)}'
    cord = (f'<path d="M70,-10 Q80,80 96,120" stroke="#d9d9d6" stroke-width="12" fill="none" stroke-linecap="round"/>'
            f'<path d="M70,-10 Q80,80 96,120" stroke="#000" stroke-opacity=".2" stroke-width="12" stroke-dasharray="2 3" fill="none"/>'
            f'<rect x="84" y="112" width="26" height="54" rx="6" transform="rotate(-18 97 139)" fill="#9a9ca1"/>'
            f'<rect x="88" y="116" width="6" height="46" rx="3" transform="rotate(-18 97 139)" fill="#fff" opacity=".35"/>')
    fleece = "".join(f'<path d="M0,{y} Q50,{y - 6} 100,{y} T200,{y}" stroke="#000" stroke-opacity=".25" stroke-width="3" fill="none"/>' for y in range(10, 200, 9))
    out = []
    for i, (inner, capt) in enumerate([(emb, "BRODERIE POITRINE"), (cord, "CORDONS ARGENT"), (fleece, "MOLLETON 350 G/M²")]):
        out.append(f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:10px">{circle(i, inner)}<div class="cap">{capt}</div></div>')
    return "".join(out)


def pack_details():
    ring = "NÉ DE LA LAVE · OLAVE · NÉ DE LA LAVE · OLAVE · "
    sticker = (f'<svg viewBox="0 0 220 220" style="height:210px"><defs><path id="rp" d="M110,110 m-78,0 a78,78 0 1,1 156,0 a78,78 0 1,1 -156,0"/></defs>'
               f'<circle cx="110" cy="110" r="100" fill="#121214"/><circle cx="110" cy="110" r="100" fill="none" stroke="{SILVER}" stroke-opacity=".5" stroke-width="1.5"/>'
               f'<circle cx="110" cy="110" r="60" fill="none" stroke="{SILVER}" stroke-opacity=".25"/>'
               f'<text font-family="Inter" font-weight="600" font-size="11.5" letter-spacing="3.2" fill="{SILVER}"><textPath href="#rp">{ring}</textPath></text>'
               f'{mark(SILVER, 80, 80, 60, False)}</svg>')
    tiles = "".join(mark("#2a2c31", 14 + (i % 4) * 62 + (31 if (i // 4) % 2 else 0), 10 + (i // 4) * 54, 30, False) for i in range(16))
    tissue = (f'<svg viewBox="0 0 260 220" style="height:210px"><rect width="260" height="220" rx="4" fill="#141417"/>{tiles}'
              f'<rect width="260" height="220" rx="4" fill="none" stroke="#fff" stroke-opacity=".08"/></svg>')
    card = (f'<svg viewBox="0 0 260 220" style="height:210px"><rect x="20" y="22" width="220" height="176" rx="4" fill="{IVORY}"/>'
            f'{mark(OBS, 116, 42, 28, False)}'
            f'<text x="130" y="104" text-anchor="middle" font-family="Cormorant" font-style="italic" font-weight="500" font-size="17" fill="{OBS}">Merci d\'avoir choisi</text>'
            f'{word(OBS, 130, 114, 96)}'
            f'<text x="130" y="168" text-anchor="middle" font-family="Inter" font-weight="500" font-size="8" letter-spacing="1.5" fill="{OBS}" opacity=".7">PARTAGE TA PIÈCE : #OLAVE</text></svg>')
    out = []
    for art, capt in [(sticker, "AUTOCOLLANT DE FERMETURE"), (tissue, "PAPIER DE SOIE"), (card, "CARTE MERCI")]:
        out.append(f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:12px">{art}<div class="cap">{capt}</div></div>')
    return "".join(out)


# ---------------------------------------------------------------- planches
def page(title_left, title_right, body, extra_css=""):
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>{FONT_FACES}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:Inter,sans-serif;color:#e9eaec;background:radial-gradient(120% 80% at 50% 38%,#1d1e24 0%,#07070a 70%)}}
.top{{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;font:500 15px Inter;letter-spacing:5px;opacity:.6}}
.h{{position:absolute;top:96px;left:56px;right:56px;display:flex;align-items:flex-end;justify-content:space-between;gap:20px}}
.h b{{font:800 54px Syne;letter-spacing:3px;line-height:1}} .h i{{font:italic 500 24px Cormorant;opacity:.8}}
.cap{{font:500 13px Inter;letter-spacing:5px;opacity:.55;text-align:center}}
.price{{font:600 15px Inter;letter-spacing:1px;text-align:center;margin-top:6px}}
.meta{{position:absolute;left:56px;right:56px;bottom:52px;font:400 15px/1.7 Inter;opacity:.78}} .meta b{{font-weight:600}}
.art svg{{width:auto!important;height:100%;max-width:100%}}
{extra_css}
</style></head><body><div class="top"><span>{title_left}</span><span>{title_right}</span></div>{body}
<script>document.fonts.ready.then(()=>{{window.__ready=true}});</script></body></html>"""


boards = {}

boards["01-sweat-capuche"] = page("OLAVE · COLLECTION 01", "SWEAT À CAPUCHE",
    f"""<div class="h"><b>LE SWEAT</b><i>Épais, chaud, fait pour durer.</i></div>
<div style="position:absolute;top:190px;left:10px;right:10px;display:flex;gap:0">
  <div style="flex:1">{hoodie("hf", OBS, SILVER, "front")}<div class="cap">FACE</div></div>
  <div style="flex:1">{hoodie("hb", OBS, SILVER, "back")}<div class="cap">DOS</div></div></div>
<div style="position:absolute;top:900px;left:56px;right:56px;display:flex;gap:20px">{hoodie_details()}</div>
<div class="meta"><b>Sweat à capuche molletonné 350 g/m²</b>, coupe oversize, couleur obsidienne.<br>
Face : monogramme et nom brodés argent. Dos : grand logo en sérigraphie argent. Cordons argent, poche kangourou.</div>""")

boards["02-casquette-bonnet"] = page("OLAVE · COLLECTION 01", "ACCESSOIRES",
    f"""<div class="h"><b>LES ACCESSOIRES</b><i>Le monogramme, brodé.</i></div>
<div style="position:absolute;top:200px;left:250px;width:580px">{cap("cp", OBS, SILVER)}<div class="cap" style="margin-top:4px">CASQUETTE · MONOGRAMME BRODÉ</div></div>
<div style="position:absolute;top:700px;left:290px;width:500px">{beanie("bn", OBS, SILVER)}<div class="cap" style="margin-top:2px">BONNET CÔTELÉ · MONOGRAMME BRODÉ SUR LE REVERS</div></div>
<div class="meta"><b>Casquette 6 panneaux</b> en coton, attache réglable. <b>Bonnet</b> en maille côtelée avec revers.<br>Les deux en noir obsidienne, monogramme brodé argent (version broderie).</div>""")

tees = []
for uid, base, shade, light_, inner, ink, folds, name in [
        ("t1", OBS, "#0a0a0c", "#8a8d94", "#0c0c0e", SILVER, 1.0, "OBSIDIENNE"),
        ("t2", VOLCAN, "#2a2c31", "#a7abb2", "#2c2e33", SILVER, 1.0, "GRIS VOLCAN"),
        ("t3", IVORY, "#d9d0c1", "#9c9483", "#ddd4c4", OBS, .45, "IVOIRE")]:
    front = f'<g opacity=".95">{mark(ink, 236, 124, 28, False)}{word(ink, 250, 160, 64, False)}</g>'
    back = (f'<g opacity=".93">{mark(ink, 190, 112, 120)}{word(ink, 250, 258, 170)}'
            f'<text x="250" y="300" text-anchor="middle" font-family="Inter" font-weight="500" font-size="9.5" letter-spacing="4" fill="{ink}" opacity=".8">NÉ DE LA LAVE</text></g>')
    tees.append((name, tshirt(uid + "f", base, shade, light_, inner, "front", front, folds),
                 tshirt(uid + "b", base, shade, light_, inner, "back", back, folds)))
tee_rows = "".join(
    f'<div style="flex:1;display:flex;flex-direction:column;align-items:center"><div class="cap" style="margin-bottom:6px">{n}</div>'
    f'<div style="width:100%">{f}</div><div class="cap" style="margin:-6px 0 8px;font-size:11px">FACE</div>'
    f'<div style="width:100%">{b}</div><div class="cap" style="margin-top:-6px;font-size:11px">DOS</div></div>' for n, f, b in tees)
boards["03-tshirts-coloris"] = page("OLAVE · COLLECTION 01", "T-SHIRT SIGNATURE",
    f"""<div class="h"><b>3 COLORIS</b><i>Un seul modèle, trois humeurs.</i></div>
<div style="position:absolute;top:190px;left:30px;right:30px;display:flex;gap:6px">{tee_rows}</div>
<div class="meta"><b>T-shirt épais 240 g/m²</b>, coupe oversize. Monogramme brodé sur le cœur, grand logo en sérigraphie dans le dos.</div>""")

boards["04-sac-emballage"] = page("OLAVE · COLLECTION 01", "SAC & EMBALLAGE",
    f"""<div class="h"><b>L'EXPÉRIENCE</b><i>Du sac au colis.</i></div>
<div style="position:absolute;top:220px;left:10px;right:10px;display:flex;gap:10px;align-items:flex-end">
  <div style="flex:1">{tote("tt")}<div class="cap">SAC EN TOILE</div></div>
  <div style="flex:1">{mailer("ml")}<div class="cap">EMBALLAGE D'ENVOI + CARTE MERCI</div></div></div>
<div style="position:absolute;top:900px;left:56px;right:56px;display:flex;gap:24px">{pack_details()}</div>
<div class="meta"><b>Sac en toile de coton écrue</b>, grand logo noir. <b>Pochette d'envoi noire</b> avec logo argent,<br>et une carte « Merci d'avoir choisi OLAVE » glissée dans chaque commande.</div>""")

# ligne de produits (vue d'ensemble avec prix)
items = [
    ("T-shirt signature", "25 €", tshirt("ot", OBS, "#0a0a0c", "#8a8d94", "#0c0c0e", "front",
                                         f'<g opacity=".95">{mark(SILVER, 236, 124, 28, False)}{word(SILVER, 250, 160, 64, False)}</g>')),
    ("Sweat à capuche", "45 €", hoodie("oh", OBS, SILVER, "front")),
    ("Casquette", "22 €", cap("oc", OBS, SILVER)),
    ("Bonnet", "19 €", beanie("ob", OBS, SILVER)),
    ("Sac en toile", "15 €", tote("oo")),
    ("T-shirt ivoire", "25 €", tees[2][1]),
]
grid = "".join(f'<div style="display:flex;flex-direction:column;justify-content:flex-end;align-items:center">'
               f'<div class="art" style="width:100%;height:{h}px;display:flex;align-items:flex-end;justify-content:center">'
               f'{svgx}</div>'
               f'<div class="cap" style="margin-top:8px">{n.upper()}</div><div class="price">{p}</div></div>'
               for (n, p, svgx), h in zip(items, [400, 400, 300, 320, 400, 400]))
logo_svg = (f'<svg viewBox="-40 -30 {L["horiz_w"] + 80:.0f} {L["horiz_h"] + 60:.0f}" style="height:70px">'
            f'<g fill="#e9eaec" fill-rule="evenodd">{L["horiz"]}</g></svg>')
boards["00-collection-01"] = page("COLLECTION 01", "NÉ DE LA LAVE",
    f"""<div style="position:absolute;top:96px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:10px">{logo_svg}
<div style="font:italic 500 24px Cormorant;opacity:.8">Collection 01 — six pièces, une seule couleur de caractère.</div></div>
<div style="position:absolute;top:250px;left:40px;right:40px;display:grid;grid-template-columns:repeat(3,1fr);gap:70px 20px;align-items:end">{grid}</div>
<div class="meta" style="font-size:13px;opacity:.6">Prix accessibles, possibles en précommande avec un atelier français. Livraison en plus.</div>""")

for name, html in boards.items():
    (DEST / f"{name}.html").write_text(html, encoding="utf-8")
print("ok", list(boards))
