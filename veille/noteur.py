"""Mesure les alertes du QG, frais compris : cryptos sur 30 jours, nouveaux memecoins sur 7 jours.

Usage : python3 veille/noteur.py alertes.json
Le fichier contient les documents de la collection « alertes » (JSON ou une ligne par document).
Affiche les écritures à envoyer à la base du QG. Argent fictif : aucun ordre.
"""
import json
import sys
import time
from datetime import datetime, timezone

from nouveaux import ADRESSE, marches
from veille import get

FRAIS = 1.2  # % aller-retour
FRAIS_NOUVEAU = 4.0  # % estimés : Phantom 0,85 % par échange, frais du pool et glissement
SOL = "So11111111111111111111111111111111111111112"


def documents(o):
    """Trouve les documents d'alerte, quelle que soit l'enveloppe autour."""
    if isinstance(o, dict):
        if isinstance(o.get("data"), dict) and "prix_alerte" in o["data"]:
            yield o
        else:
            for v in o.values():
                yield from documents(v)
    elif isinstance(o, list):
        for v in o:
            yield from documents(v)


def est_nouveau(d):
    """Les nouveaux memecoins ont pour `coin` leur adresse Solana, les autres un identifiant CoinGecko."""
    return bool(ADRESSE.fullmatch(d["coin"])) and d["coin"] != d["coin"].lower()


def lire(chemin):
    texte = open(chemin, encoding="utf-8").read()
    try:
        return list(documents(json.loads(texte)))
    except json.JSONDecodeError:
        docs = []
        for ligne in texte.splitlines():
            if ligne.strip().startswith("{"):
                try:
                    docs += documents(json.loads(ligne))
                except json.JSONDecodeError:
                    pass
        return docs


def mesurer(d, prix, btc, maintenant):
    """Champs à mettre à jour pour une alerte ouverte."""
    age = (maintenant - datetime.fromisoformat(d["quand"].replace("Z", "+00:00"))).total_seconds() / 86400
    nouveau = est_nouveau(d)
    gain = round(max(-100, 100 * (prix / d["prix_alerte"] - 1) - (FRAIS_NOUVEAU if nouveau else FRAIS)), 2)
    gain_btc = round(100 * (btc / d["btc_alerte"] - 1) - FRAIS, 2)
    maj = {"prix_actuel": prix, "gain": gain, "gain_btc": gain_btc,
           "maj": maintenant.strftime("%Y-%m-%dT%H:%M:%SZ")}
    if nouveau and age >= 1 and d.get("gain_1j") is None:
        maj["gain_1j"] = gain
    if age >= 7 and d.get("gain_7j") is None:
        maj["gain_7j"] = gain
    if nouveau and age >= 7:
        maj["terminee"] = True
    elif age >= 30:
        maj |= {"gain_30j": gain, "terminee": True}
    return maj


def main():
    docs = lire(sys.argv[1])
    ouvertes = [d for d in docs if not d["data"].get("terminee")]
    if not ouvertes:
        print(json.dumps({"lues": len(docs), "ops": []}))
        return
    neufs = {d["data"]["coin"] for d in ouvertes if est_nouveau(d["data"])}
    ids = sorted({d["data"]["coin"] for d in ouvertes} - neufs | {"bitcoin"})
    prix = {}
    for i in range(0, len(ids), 100):
        prix |= get("https://api.coingecko.com/api/v3/simple/price?vs_currencies=usd&precision=full&ids=" + ",".join(ids[i:i + 100]))
        time.sleep(2)
    if neufs:
        m = marches(neufs | {SOL})
        for a in neufs:
            if a in m:
                prix[a] = {"usd": m[a]["prix_usd"]}
            elif SOL in m:  # DexScreener répond, mais plus aucun marché : invendable
                prix[a] = {"usd": 0}
    maintenant, ops, absents = datetime.now(timezone.utc), [], []
    for d in ouvertes:
        p = prix.get(d["data"]["coin"], {}).get("usd")
        if p is None:
            absents.append(d["id"])
            continue
        ops.append({"op": "update", "path": "alertes/" + d["id"].split("/")[-1], "ifVersion": d["version"],
                    "data": mesurer(d["data"], p, prix["bitcoin"]["usd"], maintenant)})
    print(json.dumps({"lues": len(docs), "sans_prix": absents, "ops": ops}, ensure_ascii=False))


if __name__ == "__main__":
    main()
