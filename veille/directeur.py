"""Le directeur gère 100 € FICTIFS avec une équipe de traders : il embauche, il vire, selon des règles fixes.

Usage : python3 veille/directeur.py DOSSIER [--embaucher nouveau:ancien,nouveau:ancien]   (échange : seulement si le propriétaire le demande)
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
import sys
from datetime import datetime, timezone
from pathlib import Path

from noteur import FRAIS, FRAIS_NOUVEAU, SOL
from nouveaux import marches
from veille import get, regle

DEPART = 100.0  # € fictifs
EQUIPE = ("champion", "meute", "brandt")  # choisis au concours du 23/12/2026. Avant : Tendance, Prudent et Brandt.
PLACES = 3  # traders embauchés au maximum : chacun reçoit un tiers de l'argent
LIGNES = 10  # achats en même temps par trader : chaque achat vaut un dixième de son argent
ACHATS_JOUR = 2  # par trader et par 24 h, pour ne pas tout miser au même moment
BILAN = 20  # opérations terminées avant de pouvoir être embauché
PERTE_MAX = -50  # % : renvoi. À −25 %, l'équipe gagnait deux fois moins sur 9 ans : elle virait ses meilleurs au pire moment (veille/ecole/patience.py)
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
    "champion": {"nom": "Champion", "role": "Chaque semaine, garde les 8 cryptos les plus fortes. Il vend tout si Bitcoin n'est pas en forme.",
                 "revue": 7, "lignes": 8, "meteo": METEO, "rang": lambda c: None if c["meme"] else c.get("profs", {}).get("champion", {}).get("rang")},
    "meute": {"nom": "Meute", "role": "Comme Champion, mais avec les 8 memecoins les plus forts.",
              "revue": 7, "lignes": 8, "meteo": METEO, "rang": lambda c: c.get("profs", {}).get("champion", {}).get("rang") if c["meme"] else None},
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


def revue(i, tr, marche, prix, btc, b30, t):
    """Champion et Meute : une revue par semaine. Ils vendent ce qui n'est plus dans leur liste, puis partagent leur argent entre les places libres.
    Les gains sont remis en jeu. Pas de limite de perte : c'est ainsi que leur règle a été testée."""
    r, f, ops = TRADERS[i], frais(i), []
    rangs = {c["coin"]: k for c in marche if not c.get("neuf") and (k := r["rang"](c))}
    for p in tr["positions"]:
        x = prix.get(p["coin"], p["prix"])
        p["prix"], p["valeur"] = x, p["quantite"] * x * (1 - f)
        p["gain"], p["prix_haut"] = 100 * (p["valeur"] / p["mise"] - 1), max(x, p.get("prix_haut", p["prix_achat"]))
    pretes = any("champion" in c.get("profs", {}) for c in marche)
    if pretes and (t.date() - datetime.fromisoformat(tr.get("revue", "2000-01-01")).date()).days >= r["revue"]:
        tr["revue"] = iso(t)[:10]
        voulus = {c["coin"]: c for c in sorted(marche, key=lambda c: rangs.get(c["coin"], 99)) if c["coin"] in rangs and prix.get(c["coin"])} if b30 >= r["meteo"] else {}
        for p in [p for p in tr["positions"] if p["coin"] not in voulus and p["coin"] in prix]:
            ops.append(vendre(i, tr, p, btc, t, "elle n'est plus parmi les plus fortes" if b30 >= r["meteo"] else "Bitcoin n'est plus en forme"))
            tr["positions"].remove(p)
        for coin, c in voulus.items():
            libres = r["lignes"] - len(tr["positions"])
            if libres <= 0 or tr["especes"] < .01:
                break
            if all(p["coin"] != coin for p in tr["positions"]):
                mise = tr["especes"] / libres
                tr["especes"] -= mise
                tr["positions"].append(achat(c, mise, prix[coin], btc, f, t))
                ops.append({"sens": "achat", "trader": i, "montant": mise, "raison": r["role"], "nom": c["nom"], "symbole": c["symbole"], "coin": coin, "prix": prix[coin]})
    tr["valeur"] = tr["especes"] + sum(p["valeur"] for p in tr["positions"])
    return ops


def achat(c, mise, x, btc, f, t):
    q = mise * (1 - f) / x
    return {"coin": c["coin"], "nom": c["nom"], "symbole": c["symbole"], "quand": iso(t), "mise": mise, "quantite": q,
            "prix_achat": x, "prix": x, "btc": btc, "valeur": q * x * (1 - f), "gain": 100 * ((1 - f) ** 2 - 1)}


def trader_passe(i, tr, marche, prix, btc, b30, t, acheter=True):
    """Ventes puis achats d'un trader. `prix` : {coin: €}. Un prix manquant bloque la vente, jamais inventé."""
    if "revue" in TRADERS[i]:
        return revue(i, tr, marche, prix, btc, b30, t)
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
        mise = tr["valeur"] / LIGNES  # les gains sont remis en jeu
        if libres <= 0 or tr["especes"] < mise - 1e-9:
            break
        if any(x["coin"] == c["coin"] for x in tr["achats"] + tr["positions"]):
            continue
        x, libres = prix[c["coin"]], libres - 1
        tr["especes"] -= mise
        tr["achats"].append({"coin": c["coin"], "quand": iso(t)})
        p = achat(c, mise, x, btc, f, t)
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
    """Raison du renvoi, ou None. Patient exprès : virer aussi après 20 opérations moins bonnes que Bitcoin divisait les gains par deux ou trois
    dans presque toutes les équipes testées (veille/ecole/patience.py) : on vire au pire moment, et le remplaçant n'est pas meilleur."""
    perte = 100 * (tr["valeur"] / tr["depart"] - 1)
    return f"il a perdu {-perte:.0f} % de son argent" if perte <= PERTE_MAX else None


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
        tr.pop("revue", None)
        caisse -= argent
        tr |= {**compte(argent), "statut": "embauche", "depuis": iso(t), "achats": []}
        dec.append({"sens": "embauche", "trader": i, "raison": f"ses {BILAN} dernières opérations d'essai gagnent {moy(tr['g20']):.1f} % en moyenne"})
    return dec, caisse


def embaucher(equipe, nouveau, ancien, btc, t, raison):
    """Embauche exceptionnelle, seulement à la demande du propriétaire : `nouveau` prend la place et l'argent de `ancien`, qui retourne à l'essai."""
    a, n = equipe[ancien], equipe[nouveau]
    if a["statut"] != "embauche" or n["statut"] != "essai" or n["temoin"]:
        sys.exit(f"Échange impossible : {ancien} est « {a['statut']} », {nouveau} est « {n['statut']} ».")
    ops = [vendre(ancien, a, p, btc, t, f"il laisse sa place à {n['nom']}") for p in a["positions"]]
    argent = a["especes"]
    n.pop("revue", None)
    n |= {**compte(argent), "statut": "embauche", "depuis": iso(t), "achats": []}
    a |= {**compte(DEPART / PLACES), "statut": "essai", "depuis": iso(t), "achats": []}
    return ops, [{"sens": "embauche", "trader": nouveau, "raison": raison}, {"sens": "essai", "trader": ancien, "raison": f"il laisse sa place à {n['nom']}"}]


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
    echanges = [e.split(":") for e in sys.argv[sys.argv.index("--embaucher") + 1].split(",")] if "--embaucher" in sys.argv else []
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
        recrues = {n for n, _ in echanges} - set(docs)  # un nouveau trader n'a pas encore de document
        if set(docs) | recrues != set(TRADERS) or "actuel" not in base:
            sys.exit(f"Base incomplète : traders {sorted(docs)}, portefeuille {sorted(base)}. Rien n'est fait.")
        equipe, pf = {i: docs[i][1] if i in docs else nouveau_trader(i, "essai", t) for i in TRADERS}, base["actuel"][1]
        versions = {f"traders/{i}": docs[i][0] for i in docs} | {"portefeuille/actuel": base["actuel"][0]}
        if age_h(pf["maj"], t) < 1 and not echanges:
            sys.exit("Le directeur a déjà travaillé il y a moins d'une heure. Rien n'est fait.")
    tenus = {p["coin"]: i == "nouveaux" for i, tr in (equipe or {}).items() for p in tr["positions"]} | {n["adresse"]: True for n in neufs}
    prix = cours(m, tenus)
    if premier:
        equipe, pf = creer(prix["bitcoin"], t, EQUIPE)
    jour = t.strftime("%Y-%m-%d")
    marche = [{**c, "jour": jour} for c in m["cryptos"]]
    marche += [{"coin": n["adresse"], "nom": n["nom"], "symbole": n["symbole"], "neuf": True, "jour": jour} for n in neufs]
    if echanges:  # l'échange seul : les achats attendent le prochain passage
        ops, dec = [], []
        for n, a in echanges:
            o, x = embaucher(equipe, n, a, prix["bitcoin"], t, "un des meilleurs du concours, testé sur 9 ans de vrais prix")
            ops, dec = ops + o, dec + x
        passer(equipe, pf, [], prix, m["btc_30j"], t, acheter=False)
    else:
        ops, dec = passer(equipe, pf, marche, prix, m["btc_30j"], t, acheter=m["btc_24h"] > -8)
    if premier:
        dec = [{"sens": "embauche", "trader": i, "raison": "un des meilleurs du concours, testé sur 9 ans de vrais prix"} for i in EQUIPE] + dec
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
