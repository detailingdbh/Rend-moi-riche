"""Les leçons des profs, calculées sur les clôtures quotidiennes (0 h UTC). Bibliothèque standard seulement.

- Larry Connors, prof d'achat-revente : acheter un petit creux dans une crypto en bonne santé, revendre dès que ça remonte.
- Mark Minervini, prof de crypto : acheter les plus fortes quand elles battent leur sommet, couper à 8 % de perte.
- Les Tortues de Richard Dennis, profs de memecoins : acheter un nouveau sommet de 20 jours, vendre au plus bas de 10 jours.
- Benjamin Cowen, prof d'analyse : Bitcoin est-il au-dessus de sa « bande » (moyennes de 20 et 21 semaines) ?

Règles publiques, simplifiées, écrites avant le test et jamais retouchées après (veille/ecole/profs.py). Aucun ordre réel.
Prix : archive publique de Binance, la même que pour l'examen. Celle d'hier arrive vers 3 h UTC : avant, pas de signal.
"""
import http.client
import io
import math
import re
import threading
import time
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

SITE, ARCHIVE = "s3-ap-northeast-1.amazonaws.com", "/data.binance.vision/data/spot/"
JOURS = 366  # Minervini regarde une année entière
UNIVERS = 40  # cryptos les plus échangées sur 30 jours, comme à l'examen
VOLUME_MEME = 5e5  # $ par jour sur 30 jours
FORCE_J, FORTES = 21, 8  # réglages de Champion et de Meute, choisis au concours sur 2018-2022 seulement (veille/ecole/concours.py)
AGE = 90  # jours de cotation au minimum
HORS = re.compile(r"\bgold\b|\bstocks?\b|tokenized|xstock|\bpeg\b", re.I)  # or, actions en jetons et copies : écartés aussi à l'examen
fil = threading.local()  # une connexion gardée ouverte par fil : bien plus rapide


def moyenne(s, n, avant=0):
    fin = len(s) - avant
    return sum(s[fin - n:fin]) / n if fin >= n else None


def rsi2(c):
    """RSI sur 2 jours, lissage de Wilder."""
    g = p = 0.0
    for a, b in zip(c, c[1:]):
        g, p = g + (max(b - a, 0) - g) / 2, p + (max(a - b, 0) - p) / 2
    return 100 * g / (g + p) if g + p else 0.0


def force(c):
    """Force sur un an, avec plus de poids sur les 3 derniers mois."""
    return sum(k * (c[-1] / c[-1 - n] - 1) for k, n in ((.4, 90), (.2, 180), (.2, 270), (.2, 360))) if len(c) > 360 else None


def connors(c):
    m200 = moyenne(c, 200)
    sain = m200 is not None and c[-1] > m200
    return {"achat": sain and rsi2(c) <= 5, "vente": c[-1] > moyenne(c, 5), "sain": sain}


def minervini(c, rang):
    """`rang` : place de la crypto parmi les autres, de 0 (la plus faible) à 100 (la plus forte)."""
    x, m50 = c[-1], moyenne(c, 50)
    achat = False
    if len(c) >= 365 and rang is not None and rang >= 70:
        m150, m200, an = moyenne(c, 150), moyenne(c, 200), c[-365:]
        achat = x > m50 > m150 > m200 > moyenne(c, 200, 30) and x >= 1.3 * min(an) and x >= .75 * max(an) and x > max(c[-21:-1])
    return {"achat": achat, "vente": x < m50, "stop": x * .92}


def tortues(h, b, c):
    """h, b, c : plus hauts, plus bas et clôtures. Limite à deux fois le mouvement moyen d'une journée."""
    mouvement = sum(max(h[i], c[i - 1]) - min(b[i], c[i - 1]) for i in range(-20, 0)) / 20
    return {"achat": c[-1] > max(c[-21:-1]), "vente": c[-1] < min(c[-11:-1]), "stop": c[-1] - 2 * mouvement}


def plus_fortes(f):
    """Leçon du concours : les 8 plus fortes sur 21 jours, parmi celles qui montent. `f` : {coin: hausse}. Rend {coin: rang}."""
    return {k: r for r, k in enumerate(sorted((k for k in f if f[k] > 0), key=lambda k: -f[k])[:FORTES], 1)}


def cowen(c):
    """La bande de Cowen sur Bitcoin : moyenne simple de 20 semaines et moyenne exponentielle de 21 semaines."""
    e = c[0]
    for x in c[1:]:
        e += (x - e) * 2 / 148
    bande = sorted((moyenne(c, 140), e))
    return {"bas": bande[0], "haut": bande[1], "etat": "au-dessus" if c[-1] > bande[1] else "en dessous" if c[-1] < bande[0] else "dedans"}


def connexion():
    """Connexion directe, ou à travers le proxy de l'environnement s'il y en a un."""
    proxy = urllib.parse.urlsplit(urllib.request.getproxies().get("https", ""))
    if not proxy.hostname:
        return http.client.HTTPSConnection(SITE, timeout=20)
    c = http.client.HTTPSConnection(proxy.hostname, proxy.port, timeout=20)
    c.set_tunnel(SITE, 443)
    return c


def lire(cle):
    """Lignes [jour, haut, bas, clôture, volume $] d'un fichier de l'archive, ou None s'il n'existe pas."""
    for i in range(3):
        try:
            if not getattr(fil, "site", None):
                fil.site = connexion()
            fil.site.request("GET", ARCHIVE + cle)
            r = fil.site.getresponse()
            corps = r.read()
            if r.status == 404:
                return None
            if r.status == 200:
                z = zipfile.ZipFile(io.BytesIO(corps))
                break
        except (OSError, http.client.HTTPException, zipfile.BadZipFile):
            pass
        fil.site = None
        time.sleep(1 + i)
    else:
        raise OSError(f"archive illisible : {cle}")
    lignes = [x.split(",") for x in z.read(z.namelist()[0]).decode().splitlines()]
    return [(int(v[0]) // (86400000000 if len(v[0]) > 14 else 86400000), float(v[2]), float(v[3]), float(v[4]), float(v[7])) for v in lignes if v[0].isdigit()]


def fichier(s, quand, mois=False):
    return f"{'monthly' if mois else 'daily'}/klines/{s}USDT/1d/{s}USDT-1d-{quand:%Y-%m}{'' if mois else f'-{quand:%d}'}.zip"


def meme_crypto(c, s):
    """Deux cryptos peuvent porter le même symbole : on compare les prix d'il y a 7 et 30 jours avec ceux de CoinGecko."""
    proche = lambda x, n: any(abs(math.log(x / s[-1 - n - k][3])) < .15 for k in (-1, 0, 1))
    return proche(c["usd"] / (1 + c["w"] / 100), 6) and proche(c["usd"] / (1 + c["m"] / 100), 29)


def historiques(marche, hier):
    """{coin: lignes jour par jour jusqu'à hier} pour ce qui s'échange vraiment sur Binance."""
    with ThreadPoolExecutor(48) as p:
        uniques = {}
        for c in marche:  # le même symbole deux fois : la plus grosse crypto est la première de la liste
            if c["symbole"].isalnum() and c["symbole"].isascii() and not HORS.search(c["nom"]):
                uniques.setdefault(c["symbole"], c)
        veille = p.map(lambda s: lire(fichier(s, hier)), uniques)
        la = [(c, v[0][4]) for c, v in zip(uniques.values(), veille) if v]
        pris = [c for c, v in la if c["meme"] and v >= VOLUME_MEME / 5 or c["coin"] == "bitcoin"]
        pris += [c for c, _ in sorted((x for x in la if not x[0]["meme"] and x[0]["coin"] != "bitcoin"), key=lambda x: -x[1])[:UNIVERS + 15]]
        mois, m = [], hier.replace(day=1)
        while (hier - m).days < JOURS:
            m = (m - timedelta(days=1)).replace(day=1)
            mois.append(m)
        jours = [hier.replace(day=k) for k in range(1, hier.day + 1)]
        clos = lire(fichier("BTC", mois[0], True))
        if clos is None:  # le fichier du mois dernier arrive vers le 8 : en attendant, jour par jour
            fin = jours[0]
            jours = [mois[0] + timedelta(days=k) for k in range((fin - mois[0]).days)] + jours
            mois = mois[1:]
        cles = [(c["coin"], fichier(c["symbole"], q, k)) for c in pris for k, qs in ((True, mois[:4] if c["meme"] else mois), (False, jours)) for q in qs]
        rendu = {c["coin"]: [] for c in pris}
        for (coin, _), l in zip(cles, p.map(lambda k: lire(k[1]), cles)):
            rendu[coin] += l or []
    fin = (hier - datetime(1970, 1, 1, tzinfo=timezone.utc)).days
    h = {}
    for c in pris:
        s = sorted(rendu[c["coin"]])
        while s and s[-1][0] - s[0][0] != len(s) - 1:  # trou dans la cotation : on ne garde que la suite sans trou
            s = s[next(i for i in range(len(s) - 1, 0, -1) if s[i][0] - s[i - 1][0] != 1):]
        if len(s) > AGE and s[-1][0] == fin and meme_crypto(c, s):
            h[c["coin"]] = s
    return h


def lecons(marche, t=None):
    """Ajoute `profs` à chaque crypto suivie et rend {bitcoin: bande de Cowen, suivies: nombre}. Rien si l'archive d'hier manque."""
    t = t or datetime.now(timezone.utc)
    hier = (t - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    if lire(fichier("BTC", hier)) is None:
        avant = historiques([c for c in marche if c["coin"] == "bitcoin"], hier - timedelta(days=1)).get("bitcoin")
        return {"suivies": 0, "raison": "les prix d'hier arrivent vers 3 h UTC", **({"cowen": cowen([x[3] for x in avant])} if avant else {})}
    h = historiques(marche, hier)
    volume = {k: sum(x[4] for x in s[-30:]) / 30 for k, s in h.items()}
    normales = sorted((c["coin"] for c in marche if c["coin"] in h and not c["meme"] and c["coin"] != "bitcoin"), key=lambda k: -volume[k])[:UNIVERS]
    forces = {k: f for k in normales if (f := force([x[3] for x in h[k]])) is not None}
    ordre = sorted(forces, key=forces.get)
    suivies = 0
    for c in marche:
        k = c["coin"]
        if k not in h or k == "bitcoin":
            continue
        hauts, bas, clotures = ([x[i] for x in h[k]] for i in (1, 2, 3))
        if k in normales:
            rang = 100 * ordre.index(k) / (len(ordre) - 1) if k in forces and len(ordre) > 4 else None
            c["profs"] = {"connors": connors(clotures), "minervini": minervini(clotures, rang)}
        elif c["meme"] and volume[k] >= VOLUME_MEME:
            c["profs"] = {"tortues": tortues(hauts, bas, clotures)}
        suivies += "profs" in c
    rangs = {}
    for meme in (False, True):  # deux classements : les cryptos d'un côté, les memecoins de l'autre
        rangs |= plus_fortes({c["coin"]: h[c["coin"]][-1][3] / h[c["coin"]][-1 - FORCE_J][3] - 1 for c in marche if "profs" in c and c["meme"] == meme})
    for c in marche:
        if "profs" in c:
            c["profs"]["champion"] = {"rang": rangs.get(c["coin"])}
    return {"suivies": suivies, **({"cowen": cowen([x[3] for x in h["bitcoin"]])} if "bitcoin" in h else {})}
