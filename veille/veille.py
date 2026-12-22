"""Veille crypto : scanne le marché et affiche les NOUVEAUX signaux, en JSON.

Usage : python3 veille/veille.py [heures_depuis_le_dernier_passage] [marche.json]
Le second fichier, facultatif, reçoit le marché du passage pour directeur.py.
Aucune clé, aucun ordre d'achat : lecture de l'API publique CoinGecko.
Un signal n'est pas une prévision : voir veille/README.md pour le test sur un an.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request

API = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc" \
      "&sparkline=true&price_change_percentage=24h,7d,30d"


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


def main():
    heures = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    top = get(API + "&per_page=250&page=1")
    time.sleep(3)
    memes = {c["id"]: c for c in get(API + "&per_page=100&page=1&category=meme-token")}
    btc = next(c for c in top if c["id"] == "bitcoin")
    btc_var = variations(btc)
    nouveaux, actifs, vus, marche = [], [], 0, []
    for c in {**{c["id"]: c for c in top}, **memes}.values():
        h, w, m = variations(c)
        s = (c.get("sparkline_in_7d") or {}).get("price") or []
        stable = bool(s) and max(s) / min(s) < 1.02  # stablecoins et assimilés
        if c["id"] == "bitcoin" or stable or not c["current_price"]:
            continue
        vus, s7 = vus + 1, s + [c["current_price"]]
        marche.append({"coin": c["id"], "nom": c["name"], "symbole": c["symbol"].upper(), "meme": c["id"] in memes, "usd": c["current_price"],
                       "h": round(h, 2), "w": round(w, 2), "m": round(m, 2),
                       **({"pos": round((c["current_price"] - min(s7)) / (max(s7) - min(s7)), 3), "ampl": round(100 * (max(s7) / min(s7) - 1), 1)} if s else {}),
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
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            json.dump({"quand": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "btc_24h": btc_var[0], "btc_30j": btc_var[2], "cryptos": marche}, f, ensure_ascii=False)
    cle = lambda s: -s["solidite_sur_80"]
    print(json.dumps({
        "heure_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()), "cryptos_scannees": vus,
        "bitcoin": dict(zip(("var_24h", "var_7j", "var_30j"), (round(x, 1) for x in btc_var)), prix_usd=btc["current_price"]),
        "bitcoin_chute": btc_var[0] <= -8,
        "nouveaux_signaux": sorted(nouveaux, key=cle), "deja_actifs": sorted(actifs, key=cle),
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
