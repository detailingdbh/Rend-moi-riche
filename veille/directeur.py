"""Le directeur gère 100 € FICTIFS avec une équipe de traders : il embauche, il vire, selon des règles fixes.

Usage : python3 veille/directeur.py DOSSIER
Lit dans DOSSIER :
  marche.json        écrit par `veille.py 4 DOSSIER/marche.json` (le marché du passage)
  nouveaux.json      la sortie de nouveaux.py (facultatif)
  traders.json, portefeuille.json   les documents de ces deux collections du QG, avec leur version
                     (absents au tout premier passage seulement, avec l'option --premier)
Y écrit un fichier par document à envoyer au QG et affiche la liste `files`, prête pour db_write_files.
Aucun ordre réel, aucun portefeuille réel.
"""
import hashlib
import json
import statistics as st
import sys
from datetime import datetime, timezone
from pathlib import Path

from noteur import FRAIS, FRAIS_NOUVEAU, SOL
from nouveaux import marches
from veille import get, regle

DEPART = 100.0  # € fictifs
EQUIPE = ("prudent", "tendance")  # embauchés le premier jour, le 22/12/2026, avant l'école. Brandt les a rejoints le même jour.
PLACES = 3  # traders embauchés au maximum : chacun reçoit un tiers de l'argent
LIGNES = 10  # achats en même temps par trader : chaque achat vaut un dixième de son argent
ACHATS_JOUR = 2  # par trader et par 24 h, pour ne pas tout miser au même moment
BILAN = 20  # opérations terminées avant de juger quelqu'un
PERTE_MAX = -25  # % : renvoi immédiat
METEO = 10  # % : leçon n° 1 de l'école (veille/ecole.py). Ces traders n'achètent que si Bitcoin a pris au moins 10 % en 30 jours
RETOUR_J = 30  # un trader viré peut refaire un essai après 30 jours


def hasard(coin, jour):
    """Tirage fixe pour un jour donné : environ 3 % des cryptos chaque jour."""
    return int(hashlib.sha256(f"{coin}{jour}".encode()).hexdigest()[:8], 16) / 2**32 < .03


# `si(c, btc30)` dit quand acheter. c : h, w, m (variations 24 h, 7 j, 30 j), meme, neuf, coin, jour,
# usd, cassure (voir veille.py). Un trader qui a un `prof` vend selon ses leçons (voir profs.py), et achète aussi selon elles s'il n'a pas de `si`.
TRADERS = {
    "tendance": {"nom": "Tendance", "role": "Achète ce qui monte régulièrement, plus vite que Bitcoin. Minervini lui apprend à vendre tôt.", "jours": 30, "perte": -20, "meteo": METEO, "prof": "minervini",
                 "si": lambda c, b: not c["meme"] and regle(c["h"], c["w"], c["m"], b)},
    "prudent": {"nom": "Prudent", "role": "Achète ce qui monte régulièrement, plus vite que Bitcoin, et revend au bout de 14 jours.", "jours": 14, "perte": -20, "meteo": METEO,
                "si": lambda c, b: not c["meme"] and regle(c["h"], c["w"], c["m"], b)},
    "fusee": {"nom": "Fusée", "role": "Élève de Mark Minervini : achète les plus fortes à leur nouveau sommet, et coupe vite si ça baisse.",
              "jours": 90, "perte": -20, "meteo": METEO, "prof": "minervini"},
    "rebond": {"nom": "Rebond", "role": "Achète après une grosse baisse, si la crypto est en bonne santé, comme Larry Connors.", "jours": 14, "perte": -20, "meteo": METEO, "prof": "connors",
               "si": lambda c, b: not c["meme"] and c["w"] <= -15 and c["h"] > 0 and c.get("profs", {}).get("connors", {}).get("sain")},
    "bashaut": {"nom": "Bas-Haut", "role": "Élève de Larry Connors : achète un creux dans une crypto en bonne santé, et revend dès que ça remonte.",
                "jours": 30, "perte": -20, "meteo": METEO, "prof": "connors"},
    "brandt": {"nom": "Brandt", "role": "Copie Peter Brandt : achète quand le prix sort d'une longue zone calme, et coupe vite si ça retombe.",
               "jours": 90, "perte": -20, "figure": True,
               "si": lambda c, b: (g := c.get("cassure")) and g["plafond"] < c["usd"] < 2 * g["plafond"] - g["fond"]},
    "memecoins": {"nom": "Memecoins", "role": "Élève des Tortues : achète un memecoin à son plus haut de 20 jours, et le revend à son plus bas de 10 jours.",
                  "jours": 90, "perte": -20, "meteo": METEO, "prof": "tortues"},
    "murad": {"nom": "Murad", "role": "Copie Murad : achète des memecoins de plus de 6 mois, déjà tombés de 70 %, et les garde sans paniquer.",
              "jours": 90, "perte": -100, "petit": True, "si": lambda c, b: c.get("murad")},
    "nouveaux": {"nom": "Nouveaux", "role": "Achète les nouveaux memecoins Solana qui passent les contrôles.", "jours": 7, "perte": -50, "gain": 100},
    "hasard": {"nom": "Hasard", "role": "Achète au hasard. Un bon trader doit faire mieux que lui.", "jours": 30, "perte": -20, "temoin": True,
               "si": lambda c, b: hasard(c["coin"], c["jour"])},
}
VENTES = {"connors": "le prix est remonté", "minervini": "la hausse est finie", "tortues": "au plus bas de 10 jours"}
moy = lambda x: sum(x) / len(x) if x else 0.0


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def age_h(quand, t):
    return (t - datetime.fromisoformat(quand.replace("Z", "+00:00"))).total_seconds() / 3600


def frais(i):
    return (FRAIS_NOUVEAU if i in ("nouveaux", "murad") else FRAIS) / 200  # par ordre


def compte(argent):
    return {"depart": argent, "especes": argent, "valeur": argent, "positions": []}


def nouveau_trader(i, statut, t):
    return {"nom": TRADERS[i]["nom"], "role": TRADERS[i]["role"], "temoin": bool(TRADERS[i].get("temoin")), "statut": statut,
            "depuis": iso(t), **compte(DEPART / PLACES), "termines": 0, "gagnants": 0, "g20": [], "b20": [], "achats": []}


def lecon(p, btc):
    """La correction après une vente : pourquoi ça a gagné ou perdu, avec seulement des faits mesurés."""
    haut, b = 100 * (p.get("prix_haut", p["prix"]) / p["prix_achat"] - 1), 100 * (btc / p["btc"] - 1)
    if p["gain"] > 0:
        a = f"Sommet à +{haut:.0f} %" if haut > p["gain"] + 5 else "Vendu près du sommet"
    else:
        a = f"Il était monté à +{haut:.0f} % avant de retomber" if haut >= 5 else "Il n'est presque jamais monté"
    if abs(b) < 3:
        return a + ", Bitcoin n'a presque pas bougé."
    if b < 0:
        return a + f", Bitcoin a perdu {-b:.0f} % pendant ce temps."
    return a + f", alors que Bitcoin prenait {b:.0f} %."


def vendre(i, tr, p, btc, t, raison):
    f = frais(i)
    gain_btc = 100 * (btc / p["btc"] * (1 - FRAIS / 200) ** 2 - 1)
    tr["especes"] += p["valeur"]
    tr["termines"] += 1
    tr["gagnants"] += p["valeur"] > p["mise"]
    tr["g20"], tr["b20"] = (tr["g20"] + [p["gain"]])[-BILAN:], (tr["b20"] + [gain_btc])[-BILAN:]
    return {"sens": "vente", "trader": i, "montant": p["valeur"], "gain_eur": p["valeur"] - p["mise"], "gain": p["gain"],
            "raison": raison, "lecon": lecon(p, btc), "nom": p["nom"], "symbole": p["symbole"], "coin": p["coin"], "prix": p["prix"]}


def figure(p, x, t):
    """Vente à la Brandt, jugée une fois par jour comme dans le test : limite de perte, objectif, puis limite qui remonte."""
    jour = iso(t)[:10]
    if p["vu"] == jour:
        return None
    p["vu"] = jour
    if x <= p["prix_stop"]:
        return "le prix est repassé sous sa limite"
    if x >= p["prix_objectif"]:
        return "objectif atteint"
    p["prix_3j"] = (p["prix_3j"] + [x])[-3:]
    if x >= p["prix_achat"] + .7 * (p["prix_objectif"] - p["prix_achat"]):
        p["prix_stop"] = max(p["prix_stop"], min(p["prix_3j"]) * .999)
    return None


def trader_passe(i, tr, marche, prix, btc, b30, t, acheter=True):
    """Ventes puis achats d'un trader. `prix` : {coin: €}. Un prix manquant bloque la vente, jamais inventé."""
    r, f, ops, garde = TRADERS[i], frais(i), [], []
    signaux = {c["coin"]: c.get("profs", {}).get(r.get("prof"), {}) for c in marche}
    veut = lambda c: r["si"](c, b30) if "si" in r else signaux[c["coin"]].get("achat")
    for p in tr["positions"]:
        x = prix.get(p["coin"])
        if x is None:
            garde.append(p)
            continue
        p["prix"], p["valeur"] = x, p["quantite"] * x * (1 - f)
        p["gain"] = 100 * (p["valeur"] / p["mise"] - 1)
        p["prix_haut"] = max(x, p.get("prix_haut", p["prix_achat"]))
        raison = (f"perte de {-r['perte']} % ou plus" if p["gain"] <= r["perte"] else
                  s if r.get("figure") and (s := figure(p, x, t)) else
                  "le prix est repassé sous sa limite" if r.get("prof") and x <= p.get("prix_stop", 0) else
                  VENTES[r["prof"]] if r.get("prof") and signaux.get(p["coin"], {}).get("vente") else
                  "le prix a doublé" if r.get("gain") and p["gain"] >= r["gain"] else
                  f"{r['jours']} jours écoulés" if age_h(p["quand"], t) >= 24 * r["jours"] else None)
        if raison:
            ops.append(vendre(i, tr, p, btc, t, raison))
        else:
            garde.append(p)
    tr["positions"] = garde
    tr["achats"] = [a for a in tr["achats"] if age_h(a["quand"], t) < 7 * 24]  # pas deux fois la même en 7 jours
    libres = ACHATS_JOUR - sum(age_h(a["quand"], t) < 23.5 for a in tr["achats"])
    voulus = [c for c in marche if acheter and b30 >= r.get("meteo", -100) and (c.get("achetable", True) or r.get("figure") or r.get("petit") or "si" not in r) and prix.get(c["coin"]) and (c.get("neuf") if i == "nouveaux" else not c.get("neuf") and veut(c))]
    for c in sorted(voulus, key=lambda c: hashlib.sha256((c["coin"] + c["jour"]).encode()).digest()):
        mise = tr["depart"] / LIGNES
        if libres <= 0 or tr["especes"] < mise - 1e-9:
            break
        if any(x["coin"] == c["coin"] for x in tr["achats"] + tr["positions"]):
            continue
        x, libres = prix[c["coin"]], libres - 1
        q = mise * (1 - f) / x
        tr["especes"] -= mise
        tr["achats"].append({"coin": c["coin"], "quand": iso(t)})
        p = {"coin": c["coin"], "nom": c["nom"], "symbole": c["symbole"], "quand": iso(t), "mise": mise, "quantite": q,
             "prix_achat": x, "prix": x, "btc": btc, "valeur": q * x * (1 - f), "gain": 100 * ((1 - f) ** 2 - 1)}
        if r.get("figure"):
            g, k = c["cassure"], x / c["usd"]
            p |= {"vu": iso(t)[:10], "prix_stop": k * min(g["veille"], g["plafond"] * .99), "prix_objectif": k * (2 * g["plafond"] - g["fond"]),
                  "prix_3j": [k * g["veille"], x]}
        if "stop" in signaux.get(c["coin"], {}):
            p["prix_stop"] = x / c["usd"] * signaux[c["coin"]]["stop"]
        tr["positions"].append(p)
        ops.append({"sens": "achat", "trader": i, "montant": mise, "raison": TRADERS[i]["role"], "nom": c["nom"],
                    "symbole": c["symbole"], "coin": c["coin"], "prix": x})
    tr["valeur"] = tr["especes"] + sum(p["valeur"] for p in tr["positions"])
    return ops


def a_virer(tr):
    """Raison du renvoi, ou None. Patient exprès : dans le test, virer dès la première mauvaise série coûtait cher."""
    perte = 100 * (tr["valeur"] / tr["depart"] - 1)
    if perte <= PERTE_MAX:
        return f"il a perdu {-perte:.0f} % de son argent"
    ecarts = [g - b for g, b in zip(tr["g20"], tr["b20"])]
    if len(ecarts) >= BILAN and moy(ecarts) + st.stdev(ecarts) / len(ecarts) ** .5 < 0:
        return f"ses {BILAN} dernières opérations font nettement moins bien que Bitcoin ({moy(ecarts):.1f} points en moyenne)"
    return None


def decider(equipe, caisse, btc, t):
    """Renvois puis embauches. Rend (décisions, caisse)."""
    dec = []
    for i, tr in equipe.items():
        if tr["statut"] == "vire" and age_h(tr["depuis"], t) >= 24 * RETOUR_J:
            equipe[i] = nouveau_trader(i, "essai", t)
            dec.append({"sens": "essai", "trader": i, "raison": f"{RETOUR_J} jours ont passé : il refait un essai"})
        if tr["statut"] != "embauche":
            continue
        raison = a_virer(tr)
        if raison:
            for p in tr["positions"]:
                vendre(i, tr, p, btc, t, "trader viré")
            caisse += tr["especes"]
            tr |= {**compte(0.0), "statut": "vire", "depuis": iso(t)}
            dec.append({"sens": "renvoi", "trader": i, "raison": raison})
    temoin = equipe["hasard"]["g20"]
    prets = [i for i, tr in equipe.items() if tr["statut"] == "essai" and not tr["temoin"] and len(tr["g20"]) >= BILAN
             and moy(tr["g20"]) > max(0, moy(tr["b20"]), moy(temoin) if len(temoin) >= BILAN else 0)]
    for i in sorted(prets, key=lambda i: -moy(equipe[i]["g20"])):
        libres = PLACES - sum(tr["statut"] == "embauche" for tr in equipe.values())
        if not libres or caisse < 1:
            break
        argent, tr = caisse / libres, equipe[i]
        caisse -= argent
        tr |= {**compte(argent), "statut": "embauche", "depuis": iso(t), "achats": []}
        dec.append({"sens": "embauche", "trader": i, "raison": f"ses {BILAN} dernières opérations d'essai gagnent {moy(tr['g20']):.1f} % en moyenne"})
    return dec, caisse


def creer(btc, t, embauches=()):
    """Équipe de départ. `embauches` : ceux qui ont l'argent dès le premier jour, les autres sont à l'essai."""
    equipe = {i: nouveau_trader(i, "embauche" if i in embauches else "essai", t) for i in TRADERS}
    return equipe, {"debut": iso(t), "depart": DEPART, "caisse": DEPART * (1 - len(embauches) / PLACES),
                    "btc_quantite": DEPART * (1 - FRAIS / 200) / btc}


def passer(equipe, pf, marche, prix, b30, t, juger=True, acheter=True):
    btc, ops = prix["bitcoin"], []
    for i, tr in equipe.items():
        tr |= {k: TRADERS[i][k] for k in ("nom", "role")}  # une règle qui change se voit tout de suite dans le QG
        if tr["statut"] != "vire":
            o = trader_passe(i, tr, marche, prix, btc, b30, t, acheter)
            ops += o if tr["statut"] == "embauche" else []
    dec, pf["caisse"] = decider(equipe, pf["caisse"], btc, t) if juger else ([], pf["caisse"])
    pf["valeur"] = pf["caisse"] + sum(tr["valeur"] for tr in equipe.values() if tr["statut"] == "embauche")
    pf["valeur_btc"] = pf["btc_quantite"] * btc * (1 - FRAIS / 200)
    pf["maj"] = iso(t)
    return ops, dec


def net(o, cle=""):
    """Arrondit : prix et quantités à 8 chiffres significatifs, le reste à 4 décimales."""
    if isinstance(o, dict):
        return {k: net(v, k) for k, v in o.items()}
    if isinstance(o, list):
        return [net(v, cle) for v in o]
    if isinstance(o, float):
        return float(f"{o:.8g}") if cle.startswith(("prix", "quantite", "btc")) else round(o, 4)
    return o


def documents(chemin):
    """{id: (version, data)} d'un fichier de la base, quelle que soit l'enveloppe autour."""
    def fouille(o):
        if isinstance(o, dict) and isinstance(o.get("data"), dict) and isinstance(o.get("version"), int):
            yield o
        elif isinstance(o, (dict, list)):
            for v in o.values() if isinstance(o, dict) else o:
                yield from fouille(v)
    texte, blocs = Path(chemin).read_text(encoding="utf-8"), []
    try:
        blocs = [json.loads(texte)]
    except json.JSONDecodeError:
        for ligne in texte.splitlines():
            if ligne.strip().startswith(("{", "[")):
                try:
                    blocs.append(json.loads(ligne))
                except json.JSONDecodeError:
                    pass
    return {str(o.get("id") or o.get("path")).split("/")[-1]: (o["version"], o["data"]) for o in fouille(blocs)}


def cours(m, tenus):
    """Prix en € de tout ce qui est coté ou détenu. Un prix introuvable reste absent."""
    neufs = {c for c, n in tenus.items() if n}
    manque = sorted({c for c, n in tenus.items() if not n} - {c["coin"] for c in m["cryptos"]} | {"bitcoin"})
    r = get("https://api.coingecko.com/api/v3/simple/price?vs_currencies=usd,eur&precision=full&ids=" + ",".join(manque))
    taux = r["bitcoin"]["eur"] / r["bitcoin"]["usd"]
    prix = {c["coin"]: c["usd"] * taux for c in m["cryptos"]} | {c: v["eur"] for c, v in r.items() if v.get("eur")}
    if neufs:
        d = marches(neufs | {SOL})
        for a in neufs:
            if a in d:
                prix[a] = d[a]["prix_usd"] * taux
            elif SOL in d:  # le site répond, mais plus aucun marché : invendable
                prix[a] = 0.0
    return prix


def main():
    dossier, premier = Path(sys.argv[1]), "--premier" in sys.argv
    m = json.loads((dossier / "marche.json").read_text())
    t = datetime.now(timezone.utc)
    if age_h(m["quand"], t) > 1:
        sys.exit("marche.json a plus d'une heure : relance veille.py. Rien n'est fait.")
    f = dossier / "nouveaux.json"
    neufs = json.loads(f.read_text())["retenus"] if f.exists() and f.stat().st_size else []
    versions = {}
    if premier:
        equipe = pf = None
    else:
        docs, base = documents(dossier / "traders.json"), documents(dossier / "portefeuille.json")
        if set(docs) != set(TRADERS) or "actuel" not in base:
            sys.exit(f"Base incomplète : traders {sorted(docs)}, portefeuille {sorted(base)}. Rien n'est fait.")
        equipe, pf = {i: docs[i][1] for i in TRADERS}, base["actuel"][1]
        versions = {f"traders/{i}": docs[i][0] for i in TRADERS} | {"portefeuille/actuel": base["actuel"][0]}
        if age_h(pf["maj"], t) < 1:
            sys.exit("Le directeur a déjà travaillé il y a moins d'une heure. Rien n'est fait.")
    tenus = {p["coin"]: i == "nouveaux" for i, tr in (equipe or {}).items() for p in tr["positions"]} | {n["adresse"]: True for n in neufs}
    prix = cours(m, tenus)
    if premier:
        equipe, pf = creer(prix["bitcoin"], t, EQUIPE)
    jour = t.strftime("%Y-%m-%d")
    marche = [{**c, "jour": jour} for c in m["cryptos"]]
    marche += [{"coin": n["adresse"], "nom": n["nom"], "symbole": n["symbole"], "neuf": True, "jour": jour} for n in neufs]
    ops, dec = passer(equipe, pf, marche, prix, m["btc_30j"], t, acheter=m["btc_24h"] > -8)
    if premier:
        dec = [{"sens": "embauche", "trader": i, "raison": "meilleur que Bitcoin et que le hasard sur un an de prix passés"} for i in EQUIPE] + dec
    jeton = t.strftime("%Y%m%d-%H%M")
    docs = {f"traders/{i}": tr for i, tr in equipe.items()} | {"portefeuille/actuel": pf}
    docs[f"courbe/{jeton}"] = {"quand": iso(t), "valeur": pf["valeur"], "btc": pf["valeur_btc"]}
    for o in dec + ops:
        docs[f"operations/{jeton}-{o['sens']}-{o['trader']}-{o.get('coin', '')}".rstrip("-")] = {"quand": iso(t), **o}
    fichiers = []
    for chemin, d in docs.items():
        f = (dossier / ("envoi-" + chemin.replace("/", "-") + ".json")).resolve()
        f.write_text(json.dumps(net(d), ensure_ascii=False))
        fichiers.append({"op": "set", "path": chemin, "file_path": str(f), **({"ifVersion": versions[chemin]} if chemin in versions else {})})
    noms = lambda s: [f"{TRADERS[o['trader']]['nom']} {'achète' if s == 'achat' else 'vend'} {o['nom']}" + (f" ({o['gain_eur']:+.2f} €)" if s == "vente" else "") for o in ops if o["sens"] == s]
    print(json.dumps({
        "valeur": round(pf["valeur"], 2), "valeur_btc": round(pf["valeur_btc"], 2), "caisse": round(pf["caisse"], 2),
        "decisions": [f"{o['sens']} {TRADERS[o['trader']]['nom']} : {o['raison']}" for o in dec], "ventes": noms("vente"), "achats": noms("achat"),
        "equipe": {tr["nom"]: f"{tr['statut']}, {len(tr['positions'])} achats en cours, {tr['termines']} terminées, {100 * (tr['valeur'] / tr['depart'] - 1) if tr['depart'] else 0:+.1f} %" for tr in equipe.values()},
        "sans_prix": sorted({p["nom"] for tr in equipe.values() for p in tr["positions"] if p["coin"] not in prix}), "files": fichiers}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
