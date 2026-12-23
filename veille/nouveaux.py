"""Nouveaux memecoins Solana : cherche ceux de moins de 7 jours et écarte les pièges.

Usage : python3 veille/nouveaux.py
Sources publiques sans clé : GeckoTerminal (découverte), DexScreener (prix), RugCheck (contrôles).
Passer les contrôles ne veut PAS dire « sûr » : le prix peut tomber à zéro sans aucune fraude.
"""
import collections
import json
import re
import time
import urllib.error

from veille import get

GT = "https://api.geckoterminal.com/api/v2/networks/solana/"
LISTES = ["trending_pools?duration=1h", "trending_pools?duration=6h", "trending_pools?duration=24h",
          "trending_pools?duration=24h&page=2", "pools?sort=h24_volume_usd_desc", "new_pools"]
ADRESSE = re.compile(r"[1-9A-HJ-NP-Za-km-z]{32,44}")
CONNUS = {"So11111111111111111111111111111111111111112", "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
          "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB"}  # SOL, USDC, USDT

AGE_MIN_H, AGE_MAX_J = 6, 7
LIQUIDITE_MIN, VOLUME_MIN, DETENTEURS_MIN = 100_000, 200_000, 1_000
CAP_SUR_LIQUIDITE_MAX = 50  # au-delà, la valeur affichée est artificielle
TOP10_MAX, PLUS_GROS_MAX, LP_VERROUILLEE_MIN = 30, 10, 90  # en %


def marches(adresses):
    """Prix, liquidité, volume et âge par jeton (DexScreener, 30 adresses par appel)."""
    paires = collections.defaultdict(list)
    adresses = list(adresses)
    for i in range(0, len(adresses), 30):
        for p in get("https://api.dexscreener.com/tokens/v1/solana/" + ",".join(adresses[i:i + 30])) or []:
            paires[p["baseToken"]["address"]].append(p)
        time.sleep(1)
    res = {}
    for a, ps in paires.items():
        liq = lambda p: (p.get("liquidity") or {}).get("usd") or 0
        m = max(ps, key=liq)
        nes = [p["pairCreatedAt"] for p in ps if p.get("pairCreatedAt")]
        res[a] = {"symbole": m["baseToken"]["symbol"][:20], "nom": m["baseToken"]["name"][:40],
                  "prix_usd": float(m.get("priceUsd") or 0), "capitalisation_usd": m.get("marketCap"),
                  "liquidite_usd": round(sum(map(liq, ps))),
                  "volume_24h_usd": round(sum((p.get("volume") or {}).get("h24") or 0 for p in ps)),
                  "var_1h": (m.get("priceChange") or {}).get("h1") or 0,
                  "var_24h": (m.get("priceChange") or {}).get("h24") or 0,
                  "age_heures": round((time.time() - min(nes) / 1000) / 3600, 1) if nes else None}
    return res


def refus_marche(m):
    age = m["age_heures"]
    if age is None or age > AGE_MAX_J * 24:
        return "hors sujet : plus de 7 jours"
    if age < AGE_MIN_H:
        return "moins de 6 heures d'existence"
    if m["liquidite_usd"] < LIQUIDITE_MIN:
        return "liquidité sous 100 000 $"
    if m["volume_24h_usd"] < VOLUME_MIN:
        return "volume sous 200 000 $"
    if (m["capitalisation_usd"] or 0) > CAP_SUR_LIQUIDITE_MAX * m["liquidite_usd"]:
        return "valeur affichée artificielle"
    if m["var_1h"] <= -20 or m["var_24h"] <= -40:
        return "déjà en chute"
    return None


def refus_rugcheck(r, m):
    """Contrôle du contrat et des détenteurs. Donnée absente = refus."""
    if r.get("rugged"):
        return "arnaque confirmée"
    if r.get("mintAuthority") or r.get("freezeAuthority"):
        return "création ou gel de jetons possible"
    if ((r.get("transferFee") or {}).get("pct") or 0) > 0:
        return "taxe sur les transferts"
    if any(x.get("level") == "danger" for x in r.get("risks") or []):
        return "danger signalé par RugCheck"
    if any(x.get("name") == "High holder correlation" for x in r.get("risks") or []):
        return "portefeuilles jumeaux (une seule personne derrière ?)"
    connus = r.get("knownAccounts") or {}
    tops = r.get("topHolders") or []
    if not tops:
        return "détenteurs invérifiables"
    neutres = {"AMM", "LOCKER"}
    parts = [h["pct"] for h in tops if not {(connus.get(h.get(k)) or {}).get("type") for k in ("owner", "address")} & neutres]
    m["top10_pct"], m["plus_gros_pct"] = round(sum(parts[:10]), 1), round(max(parts, default=0), 1)
    m["detenteurs"] = r.get("totalHolders") or 0
    offre = float((r.get("token") or {}).get("supply") or 0)
    m["relies_pct"] = round(max((100 * (x.get("currentHolding") or 0) / offre for x in r.get("insiderNetworks") or []), default=0), 1) if offre else None
    if m["relies_pct"] is None:
        return "nombre de jetons inconnu"
    if m["relies_pct"] > TOP10_MAX:  # la leçon de Bubblemaps : 50 portefeuilles reliés entre eux, c'est peut-être une seule personne
        return "des portefeuilles reliés entre eux détiennent plus de 30 %"
    if m["plus_gros_pct"] > PLUS_GROS_MAX:
        return "un portefeuille détient plus de 10 %"
    if m["top10_pct"] > TOP10_MAX:
        return "10 portefeuilles détiennent plus de 30 %"
    if m["detenteurs"] < DETENTEURS_MIN:
        return "moins de 1 000 détenteurs"
    total = verrou = 0
    for k in r.get("markets") or []:
        lp = k.get("lp") or {}
        usd = (lp.get("quoteUSD") or 0) + (lp.get("baseUSD") or 0)
        total, verrou = total + usd, verrou + usd * (lp.get("lpLockedPct") or 0) / 100
    m["liquidite_verrouillee_pct"] = round(100 * verrou / total, 1) if total else 0
    if m["liquidite_verrouillee_pct"] < LP_VERROUILLEE_MIN:
        return "liquidité retirable par son propriétaire"
    return None


def decouvrir(pause=2.5, repos=45):
    """Adresses vues dans les listes. Une liste refusée (trop de demandes) est redemandée une fois à la fin."""
    trouves, reste, pannes = set(), LISTES, {}
    for tour in range(2):
        if tour and reste:
            time.sleep(repos)
        rates = []
        for l in reste:
            try:
                for p in get(GT + l, essais=1)["data"]:
                    a = p["relationships"]["base_token"]["data"]["id"].removeprefix("solana_")
                    if ADRESSE.fullmatch(a) and a not in CONNUS:
                        trouves.add(a)
                pannes.pop(l, None)
            except (OSError, KeyError, TypeError, ValueError) as e:
                rates.append(l)
                pannes[l] = str(e)
            time.sleep(pause)
        reste = rates
    return trouves, [f"{l} : {e}" for l, e in pannes.items()]


def main():
    trouves, pannes = decouvrir()
    ok, refus = [], collections.Counter()
    for a, m in marches(trouves).items():
        raison = refus_marche(m)
        if not raison:
            try:
                raison = refus_rugcheck(get(f"https://api.rugcheck.xyz/v1/tokens/{a}/report"), m)
            except urllib.error.URLError:
                raison = "RugCheck injoignable"
            time.sleep(1)
        if raison:
            refus[raison] += 1
        else:
            ok.append({"adresse": a, **m})
    hors = refus.pop("hors sujet : plus de 7 jours", 0)
    print(json.dumps({"heure_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()),
                      "nouveaux_examines": len(ok) + sum(refus.values()), "plus_de_7_jours_ignores": hors,
                      "ecartes": dict(refus.most_common()), "listes_en_panne": pannes,
                      "retenus": sorted(ok, key=lambda m: -m["liquidite_usd"])}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
