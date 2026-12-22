"""Vérifie le directeur. Avec un cache de prix, rejoue aussi une année avec 100 € fictifs.

Usage : python3 veille/test_directeur.py [cache.json]   (cache créé par backtest.py)
"""
import json
import statistics as st
import sys
from datetime import datetime, timedelta, timezone

import directeur as d

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
MEMES = {"dogecoin", "shiba-inu", "pepe", "bonk", "dogwifcoin", "pudgy-penguins", "official-trump", "floki"}
MISE = 100 / 30


def c(coin, h=1, w=10, m=20, **k):
    return {"coin": coin, "nom": coin, "symbole": coin, "meme": False, "jour": "j", "h": h, "w": w, "m": m, **k}


def verifier():
    proche = lambda a, b: abs(a - b) < 1e-6
    j = lambda n: T0 + timedelta(days=n)
    eq, pf = d.creer(100, T0, d.EQUIPE)
    total = lambda: pf["caisse"] + sum(x["valeur"] for x in eq.values() if x["statut"] == "embauche")
    assert proche(total(), 100) and [i for i in eq if eq[i]["statut"] == "embauche"] == ["tendance", "prudent"]
    # Bitcoin baisse : Tendance achète (2 par jour au plus), Prudent attend ; les frais sont comptés
    prix = {"bitcoin": 100, "a": 1, "b": 1, "x": 1, "neuf": 1}
    mk = [c("a"), c("b"), c("x"), {"coin": "neuf", "nom": "n", "symbole": "n", "neuf": True, "jour": "j"}]
    ops, dec = d.passer(eq, pf, mk, prix, -5, T0)
    assert [o["trader"] for o in ops] == ["tendance"] * 2 and not eq["prudent"]["positions"] and not dec
    assert len(eq["nouveaux"]["positions"]) == 1 and proche(pf["valeur"], 100 - 2 * MISE * (1 - .994**2)) and proche(pf["valeur"], total())
    assert not [o for o in d.passer(eq, pf, mk, prix, -5, T0 + timedelta(hours=4))[0]]
    # sans prix : rien n'est vendu ; −20 % : vendu ; Prudent achète quand Bitcoin monte
    tenus = [p["coin"] for p in eq["tendance"]["positions"]]
    assert not d.passer(eq, pf, [], {"bitcoin": 100}, -5, j(40))[0]
    ops, _ = d.passer(eq, pf, [], {**prix, tenus[0]: .8}, -5, j(2))
    assert [(o["sens"], o["coin"], o["raison"]) for o in ops] == [("vente", tenus[0], "perte de 20 % ou plus")]
    assert proche(ops[0]["montant"], MISE * .994**2 * .8) and proche(pf["valeur"], total())
    assert {o["trader"] for o in d.passer(eq, pf, [c("z")], {**prix, "z": 1}, 5, j(3))[0]} == {"tendance", "prudent"}
    # Bas-Haut : achète au plus bas de la semaine, vend au plus haut
    bas = {**c("bas", w=-8), "pos": .05, "ampl": 20}
    d.passer(eq, pf, [bas], {**prix, "bas": 1}, -5, j(3.1))
    assert [p["coin"] for p in eq["bashaut"]["positions"]] == ["bas"]
    d.passer(eq, pf, [{**bas, "pos": .95}], {**prix, "bas": 1.2}, -5, j(3.2))
    assert not eq["bashaut"]["positions"] and proche(eq["bashaut"]["g20"][-1], 100 * (1.2 * .994**2 - 1))
    # Bitcoin chute : aucun achat
    assert not d.passer(eq, pf, [c("y")], {**prix, "y": 1}, -5, j(3.3), acheter=False)[0]
    # nouveau memecoin devenu invendable : perte totale, jamais négative
    d.passer(eq, pf, [], {**prix, "neuf": 0.0}, 5, j(3.4))
    assert proche(eq["nouveaux"]["g20"][-1], -100) and eq["nouveaux"]["especes"] >= 0
    # renvoi : −25 %, puis 20 opérations nettement sous Bitcoin ; l'argent revient dans la caisse
    p20 = {"g20": [-9.0, -11.0] * 10, "b20": [0.0] * 20}
    eq["tendance"] |= p20
    avant = pf["valeur"]
    _, dec = d.passer(eq, pf, [], prix, 5, j(4))
    assert [(x["sens"], x["trader"]) for x in dec] == [("renvoi", "tendance")] and eq["tendance"]["statut"] == "vire" and abs(pf["valeur"] - avant) < 1.5
    assert proche(pf["valeur"], total()) and not eq["tendance"]["positions"]
    # perdre comme Bitcoin n'est pas une raison de virer ; une mauvaise série trop courte non plus
    assert not d.a_virer({"valeur": 90, "depart": 100, "g20": [-10.0, -12.0] * 10, "b20": [-11.0] * 20})
    assert not d.a_virer({"valeur": 90, "depart": 100, "g20": [-19.0] * 19, "b20": [0.0] * 19}) and d.a_virer({"valeur": 75, "depart": 100, "g20": [], "b20": []})
    # embauche : bon essai oui, Hasard jamais, moins bon que Hasard non
    eq["hasard"] |= {"g20": [6.0] * 20, "b20": [0.0] * 20}
    eq["rebond"] |= {"g20": [5.0] * 20, "b20": [0.0] * 20}
    assert not d.passer(eq, pf, [], prix, 5, j(5))[1]
    eq["fusee"] |= {"g20": [8.0] * 20, "b20": [0.0] * 20}
    _, dec = d.passer(eq, pf, [], prix, 5, j(6))
    assert [(x["sens"], x["trader"]) for x in dec] == [("embauche", "fusee")] and proche(pf["valeur"], total())
    # retour à l'essai après 30 jours, compteurs à zéro
    _, dec = d.passer(eq, pf, [], prix, 5, j(35))
    assert ("essai", "tendance") in [(x["sens"], x["trader"]) for x in dec] and not eq["tendance"]["g20"]
    assert d.net({"prix": 1.23456789012e-6, "valeur": 1.23456789})== {"prix": 1.2345679e-6, "valeur": 1.2346}
    print("vérifications ok")


def rejouer(chemin):
    D = json.load(open(chemin))
    n = min(map(len, D.values()))
    D = {k: v[-n:] for k, v in D.items()}
    B, var = D["bitcoin"], lambda s, t, k: 100 * (s[t] / s[t - k] - 1)
    sem = lambda s, t: (lambda f: {"pos": (f[-1] - min(f)) / ((max(f) - min(f)) or 1), "ampl": 100 * (max(f) / min(f) - 1)})(s[t - 7:t + 1])
    MK = [[c(k, var(s, t, 1), var(s, t, 7), var(s, t, 30), meme=k in MEMES, jour=str(t), **sem(s, t)) for k, s in D.items() if k != "bitcoin"] if t > 30 else [] for t in range(n)]

    def partie(a, b, equipe=(), juger=True):
        eq, pf = d.creer(B[a], T0 + timedelta(days=a), equipe)
        G, dec = {i: ([], []) for i in eq}, []
        for t in range(a, b):
            avant = {i: x["termines"] for i, x in eq.items()}
            dec += d.passer(eq, pf, MK[t], {k: s[t] for k, s in D.items()}, var(B, t, 30), T0 + timedelta(days=t), juger, var(B, t, 1) > -8)[1]
            for i, x in eq.items():
                if (k := x["termines"] - avant[i]) > 0:
                    G[i][0].extend(x["g20"][-k:]), G[i][1].extend(x["b20"][-k:])
        return eq, pf, G, dec
    demi = (31 + n) // 2
    for nom, a, b in (("année", 31, n), ("1re moitié", 31, demi), ("2e moitié", demi, n)):
        eq, pf, G, _ = partie(a, b, juger=False)
        print(f"--- {nom} ({b - a} jours), 100 € en Bitcoin deviennent {pf['valeur_btc']:.0f} €")
        for i, (g, k) in G.items():
            if g:
                print(f"{eq[i]['nom']:10s} {len(g):3d} opérations, moyenne {d.moy(g):+5.1f} % (Bitcoin {d.moy(k):+5.1f} %), gagnantes {100 * sum(x > 0 for x in g) / len(g):.0f} %, 100 € deviennent {100 * eq[i]['valeur'] / eq[i]['depart']:.0f} €")
    mauvaise = ("memecoins", "rebond", "fusee")
    for nom, e, juger in (("équipe choisie", d.EQUIPE, True), ("équipe choisie, sans renvoi", d.EQUIPE, False), ("personne au départ, embauches au mérite", (), True),
                          ("mauvaise équipe", mauvaise, True), ("mauvaise équipe, sans renvoi", mauvaise, False)):
        _, pf, _, dec = partie(31, n, e, juger)
        v = [partie(a, a + 240, e, juger)[1]["valeur"] for a in range(31, n - 240, 12)]
        print(f"{nom} : {pf['valeur']:.0f} € en {n - 31} jours, {sum(x['sens'] == 'renvoi' for x in dec)} renvois ; {len(v)} départs de 240 jours : médiane {st.median(v):.0f} €, pire {min(v):.0f} €, meilleur {max(v):.0f} €")


if __name__ == "__main__":
    verifier()
    if len(sys.argv) > 1:
        rejouer(sys.argv[1])
