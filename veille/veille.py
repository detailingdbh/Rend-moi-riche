"""Veille crypto : scanne le marché et affiche les NOUVEAUX signaux, en JSON.

Usage : python3 veille/veille.py [heures_depuis_le_dernier_passage] [marche.json]
Le second fichier, facultatif, reçoit le marché du passage pour directeur.py.
Aucune clé, aucun ordre d'achat : lecture de l'API publique CoinGecko.
Un signal n'est pas une prévision : voir veille/README.md pour le test sur un an.
"""
import json
import random
import re
import sys
import time
import urllib.error
import urllib.request

from profs import lecons

API = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc" \
      "&sparkline=true"
VAR = "&price_change_percentage=24h,7d,30d"


HISTORIQUE = "https://api.coingecko.com/api/v3/coins/{}/market_chart?vs_currency=usd&days=95&interval=daily"
POLITIQUE = re.compile(r"trump|melania|milei|\bmaga\b", re.I)  # Murad écarte les jetons politiques et de célébrités
ZONE = 84  # jours : une zone d'au moins 12 semaines
COPIES = re.compile(r"wrapped|staked|bridged|restaked|\bBTC\b", re.I)  # jetons qui copient une autre crypto


def get(url, essais=4):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "veille-crypto/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError):
            if i == essais - 1:
                raise
            time.sleep(12)


def palier(x, table):
    return next((pts for seuil, pts in table if x >= seuil), 0)


def solidite(c, btc30):
    """Note sur 80 : barème d'analyste-crypto, sans l'utilité (jugement humain)."""
    cap, fdv = c["market_cap"] or 0, c["fully_diluted_valuation"] or 0
    circ, maxi = c["circulating_supply"] or 0, c["max_supply"]
    dil = 100 * circ / maxi if maxi else (100 * cap / fdv if fdv else 0)
    h, w, m = variations(c)
    return (palier(cap, [(50e9, 25), (10e9, 20), (1e9, 12), (1e8, 6)])
            + palier(c["total_volume"] or 0, [(1e9, 20), (2e8, 15), (5e7, 10), (1e7, 5)])
            + palier(dil, [(90, 15), (70, 10), (40, 5)])
            + 7 * (w > 0) + 7 * (m > 0) + 6 * (m > btc30)
            - 10 * (h > 20) - 5 * ((c["ath_change_percentage"] or 0) < -90))


def variations(c):
    return tuple(c.get(f"price_change_percentage_{p}_in_currency") or 0 for p in ("24h", "7d", "30d"))


def regle(h, w, m, btc30):
    """Hausse régulière, plus forte que Bitcoin, sans envolée du jour."""
    return 5 <= w <= 40 and m > 0 and m > btc30 and h < 20


def etait_actif(c, heures, btc30):
    """La règle était-elle déjà vraie au passage précédent ? (évite les doublons)"""
    s = (c.get("sparkline_in_7d") or {}).get("price") or []
    prix = c["current_price"]
    if len(s) < heures + 30 or not prix:
        return False
    avant = s[-1 - heures]
    _, w, m = variations(c)
    debut7, debut30 = prix / (1 + w / 100), prix / (1 + m / 100)
    return regle(100 * (avant / s[-25 - heures] - 1), 100 * (avant / debut7 - 1),
                 100 * (avant / debut30 - 1), btc30)


def cassure(s):
    """Sortie de zone à la Peter Brandt (version simplifiée de ses règles publiques).

    s : clôtures quotidiennes. La dernière dépasse-t-elle le plafond des ZONE jours d'avant, déjà touché plusieurs fois ?
    """
    zone = s[-ZONE - 1:-1]
    if len(zone) < ZONE:
        return None
    haut, bas = max(zone), min(zone)
    if s[-1] <= haut or not .1 <= haut / bas - 1 <= .8 or sum(x >= haut * .97 for x in zone[:-5]) < 2:
        return None
    return {"plafond": haut, "fond": bas, "veille": s[-2]}


def murad(c):
    """Règles publiques de Murad Mahmudov, celles qui se vérifient : 5 à 200 M$, plus de 6 mois, déjà tombé de 70 %, et assez échangé pour vendre."""
    return (5e6 <= (c["market_cap"] or 0) <= 2e8 and c.get("price_change_percentage_200d_in_currency") is not None
            and (c["ath_change_percentage"] or 0) <= -70 and (c["total_volume"] or 0) >= 5e5
            and not POLITIQUE.search(c["name"]))


def cassures(marche):
    """Ajoute `cassure` aux cryptos sorties de leur zone à la clôture de cette nuit (0 h UTC). Rend (vérifiées, pas vérifiées)."""
    # au-dessus du plafond, le prix est forcément plus haut qu'il y a 7 et 30 jours : inutile de demander les autres
    voulues = [c for c in marche if (c["achetable"] or c["coin"] == "bitcoin") and not c["meme"] and c["w"] > -2 and c["m"] > -2]
    random.shuffle(voulues)  # le temps est compté : une crypto oubliée cette fois sera vérifiée à un autre passage du jour
    debut, minuit, refus = time.time(), int(time.time()) // 86400 * 86400000, []
    for c in voulues:
        if time.time() - debut > 60:
            refus.append(c["nom"])
            continue
        time.sleep(3)
        try:
            p = get(HISTORIQUE.format(c["coin"]), 2)["prices"]
        except (urllib.error.URLError, TimeoutError):
            refus.append(c["nom"])
            continue
        p = [(t, x) for t, x in p if t % 86400000 == 0]
        if p and p[-1][0] == minuit and (g := cassure([x for _, x in p])):  # la clôture arrive environ 35 minutes après minuit
            c["cassure"] = g
    return [c["nom"] for c in voulues if c["nom"] not in refus], refus


def main():
    heures = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    top = get(API + VAR + "&per_page=250&page=1")
    time.sleep(3)
    memes = {c["id"]: c for c in get(API + "&per_page=250&page=1&category=meme-token&price_change_percentage=24h,7d,30d,200d")}
    btc = next(c for c in top if c["id"] == "bitcoin")
    btc_var = variations(btc)
    nouveaux, actifs, vus, marche = [], [], 0, []
    for c in {**{c["id"]: c for c in top}, **memes}.values():
        h, w, m = variations(c)
        s = (c.get("sparkline_in_7d") or {}).get("price") or []
        stable = bool(s) and max(s) / min(s) < 1.02  # stablecoins et assimilés
        if c["id"] == "bitcoin" or stable or not c["current_price"]:
            continue
        vus += 1
        marche.append({"coin": c["id"], "nom": c["name"], "symbole": c["symbol"].upper(), "meme": c["id"] in memes, "usd": c["current_price"],
                       "h": round(h, 2), "w": round(w, 2), "m": round(m, 2),
                       **({"murad": True} if c["id"] in memes and murad(c) else {}),
                       "achetable": (c["total_volume"] or 0) >= 5e7 and not COPIES.search(c["name"])})
        note = solidite(c, btc_var[2])
        if not regle(h, w, m, btc_var[2]) or note < 45 or (c["total_volume"] or 0) < 5e7:
            continue
        sig = {"id": c["id"], "nom": c["name"], "symbole": c["symbol"].upper(),
               "memecoin": c["id"] in memes, "prix_usd": c["current_price"],
               "var_24h": round(h, 1), "var_7j": round(w, 1), "var_30j": round(m, 1),
               "volume_24h_usd": c["total_volume"], "sous_record_pct": round(c["ath_change_percentage"] or 0, 1),
               "solidite_sur_80": note}
        (actifs if etait_actif(c, heures, btc_var[2]) else nouveaux).append(sig)
    prof = {}
    if len(sys.argv) > 2:
        marche.append({"coin": "bitcoin", "nom": "Bitcoin", "symbole": "BTC", "meme": False, "usd": btc["current_price"], "achetable": False,
                       **{k: round(x, 2) for k, x in zip("hwm", btc_var)}})  # réservé au trader Brandt
        try:
            prof = lecons(marche)
        except OSError as e:  # sans les profs, leurs élèves n'achètent rien ; les autres traders continuent
            prof = {"suivies": 0, "raison": str(e)}
        print("Leçons des profs :", prof, file=sys.stderr)
        verifiees, refus = cassures(marche)
        print("Zones vérifiées :", ", ".join(verifiees) or "aucune", "| pas vérifiées :", ", ".join(refus) or "aucune", file=sys.stderr)
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            json.dump({"quand": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "btc_24h": btc_var[0], "btc_30j": btc_var[2], "profs": prof, "cryptos": marche}, f, ensure_ascii=False)
    cle = lambda s: -s["solidite_sur_80"]
    print(json.dumps({
        "heure_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()), "cryptos_scannees": vus,
        "bitcoin": dict(zip(("var_24h", "var_7j", "var_30j"), (round(x, 1) for x in btc_var)), prix_usd=btc["current_price"]),
        **({"bande_cowen": {k: v if k == "etat" else round(v) for k, v in prof["cowen"].items()}} if "cowen" in prof else {}),
        "bitcoin_chute": btc_var[0] <= -8,
        "nouveaux_signaux": sorted(nouveaux, key=cle), "deja_actifs": sorted(actifs, key=cle),
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
