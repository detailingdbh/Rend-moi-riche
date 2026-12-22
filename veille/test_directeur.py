"""Vérifie le directeur. Avec un cache de prix, rejoue aussi une année avec 100 € fictifs.

Usage : python3 veille/test_directeur.py [cache.json]   (cache créé par backtest.py)
"""
import json
import statistics as st
import sys
from datetime import datetime, timedelta, timezone

import directeur as d
from veille import ZONE, cassure, murad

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
    # leçon n° 1 : sans Bitcoin à +10 % sur 30 jours, personne n'achète ; sinon 2 achats par jour au plus, frais comptés
    prix = {"bitcoin": 100, "a": 1, "b": 1, "x": 1, "neuf": 1}
    mk = [c("a"), c("b"), c("x"), {"coin": "neuf", "nom": "n", "symbole": "n", "neuf": True, "jour": "j"}]
    assert not d.passer(eq, pf, mk[:3], prix, 9.9, T0 - timedelta(hours=4))[0]
    ops, dec = d.passer(eq, pf, mk, prix, 12, T0)
    assert [o["trader"] for o in ops] == ["tendance"] * 2 + ["prudent"] * 2 and not dec
    assert len(eq["nouveaux"]["positions"]) == 1 and proche(pf["valeur"], 100 - 4 * MISE * (1 - .994**2)) and proche(pf["valeur"], total())
    assert not [o for o in d.passer(eq, pf, mk, prix, 12, T0 + timedelta(hours=4))[0]]
    # sans prix : rien n'est vendu ; −20 % : vendu, avec sa correction
    tenus = [p["coin"] for p in eq["tendance"]["positions"]]
    assert not d.passer(eq, pf, [], {"bitcoin": 100}, -5, j(40))[0]
    ops, _ = d.passer(eq, pf, [], {**prix, tenus[0]: .8}, -5, j(2))
    assert [(o["sens"], o["coin"], o["raison"]) for o in ops] == [("vente", tenus[0], "perte de 20 % ou plus")] * 2 and ops[0]["lecon"] == "Il n'est presque jamais monté, Bitcoin n'a presque pas bougé."
    assert proche(ops[0]["montant"], MISE * .994**2 * .8) and proche(pf["valeur"], total())
    assert {o["trader"] for o in d.passer(eq, pf, [c("z")], {**prix, "z": 1}, 12, j(3))[0]} == {"tendance", "prudent"}
    # Bas-Haut : achète au plus bas de la semaine, vend au plus haut
    bas = {**c("bas", w=-8), "pos": .05, "ampl": 20}
    d.passer(eq, pf, [bas], {**prix, "bas": 1}, 12, j(3.1))
    assert [p["coin"] for p in eq["bashaut"]["positions"]] == ["bas"]
    d.passer(eq, pf, [{**bas, "pos": .95}], {**prix, "bas": 1.2}, -5, j(3.2))
    assert not eq["bashaut"]["positions"] and proche(eq["bashaut"]["g20"][-1], 100 * (1.2 * .994**2 - 1))
    # Brandt : zone de 84 jours entre 0,8 et 1, sortie à 1,04 ; limite 0,95 (veille), objectif 1,2
    zone = [.8, 1.0, .9, .99] * (ZONE // 4 - 1) + [.8, .9, .9, .95]
    g = cassure(zone + [1.04])
    assert g == {"plafond": 1.0, "fond": .8, "veille": .95} and not cassure(zone + [.99]) and not cassure(zone[1:] + [1.04])
    assert not cassure([.8] * (ZONE - 1) + [1.0, 1.04]) and not cassure([1.0, 1.01] * (ZONE // 2) + [1.04])  # plafond touché une seule fois ; zone plate
    for prix_zone, attendu in (([1.03, .94], "le prix est repassé sous sa limite"), ([1.1, 1.21], "objectif atteint"),
                               ([1.1, 1.16, 1.18, 1.17, 1.09], "le prix est repassé sous sa limite")):
        e2, p2 = d.creer(100, T0, ["brandt"])
        z = {**c("z", w=3), "usd": 1.04, "cassure": g}
        assert not d.trader_passe("brandt", e2["brandt"], [{**z, "usd": .99}], {"z": .495}, 100, 0, T0)  # retombé sous le plafond
        d.passer(e2, p2, [z], {"bitcoin": 100, "z": .52}, 0, T0)  # prix en € = moitié du prix en $
        q = e2["brandt"]["positions"][0]
        assert proche(q["prix_stop"], .475) and proche(q["prix_objectif"], .6)
        assert not d.passer(e2, p2, [], {"bitcoin": 100, "z": .45}, 0, T0 + timedelta(hours=4))[0]  # jugé une fois par jour
        for k, x in enumerate(prix_zone, 1):
            ops, _ = d.passer(e2, p2, [], {"bitcoin": 100, "z": x / 2}, 0, j(k))
            assert bool(ops) == (k == len(prix_zone)), (prix_zone, k, ops)
        assert ops[0]["raison"] == attendu
    # Murad : ses critères, puis il garde 90 jours même en forte baisse, frais des petits jetons
    ok = {"name": "Chat", "market_cap": 5e7, "price_change_percentage_200d_in_currency": -10.0, "ath_change_percentage": -80, "total_volume": 1e6}
    assert murad(ok) and not any(murad({**ok, **x}) for x in ({"market_cap": 3e8}, {"market_cap": None}, {"price_change_percentage_200d_in_currency": None},
                                                             {"ath_change_percentage": -50}, {"total_volume": 1e5}, {"name": "OFFICIAL TRUMP"}))
    e2, p2 = d.creer(100, T0, ["murad"])
    petit = {**c("m", meme=True), "murad": True, "achetable": False}
    ops, _ = d.passer(e2, p2, [petit, {**petit, "coin": "n", "murad": False}], {"bitcoin": 100, "m": 1, "n": 1}, 0, T0)
    assert [(o["trader"], o["coin"]) for o in ops] == [("murad", "m")]
    assert not d.passer(e2, p2, [], {"bitcoin": 100, "m": .3}, 0, j(60), juger=False)[0]
    ops, _ = d.passer(e2, p2, [], {"bitcoin": 100, "m": 2}, 0, j(90), juger=False)
    assert ops[0]["raison"] == "90 jours écoulés" and proche(ops[0]["gain"], 100 * (2 * .98**2 - 1))
    # Bitcoin chute : aucun achat
    assert not d.passer(eq, pf, [c("y")], {**prix, "y": 1}, 12, j(3.3), acheter=False)[0]
    # la correction après une vente
    q = {"prix_achat": 1.0, "prix": .8, "prix_haut": 1.12, "btc": 100, "gain": -21.0}
    assert d.lecon(q, 90) == "Il était monté à +12 % avant de retomber, Bitcoin a perdu 10 % pendant ce temps."
    assert d.lecon({**q, "gain": 2.0}, 108) == "Sommet à +12 %, alors que Bitcoin prenait 8 %."
    assert d.lecon({"prix_achat": 1.0, "prix": 1.3, "btc": 100, "gain": 28.0}, 101) == "Vendu près du sommet, Bitcoin n'a presque pas bougé."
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
    MK = [[c(k, var(s, t, 1), var(s, t, 7), var(s, t, 30), meme=k in MEMES, jour=str(t), usd=s[t], achetable=k != "bitcoin", cassure=None if k in MEMES else cassure(s[:t + 1]), **sem(s, t)) for k, s in D.items()] if t > 30 else [] for t in range(n)]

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
