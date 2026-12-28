"""Vérifie le directeur, les leçons des profs et le contrôle des nouveaux memecoins.

Usage : python3 veille/test_directeur.py   (les années rejouées sont dans veille/ecole/)
"""
from datetime import datetime, timedelta, timezone

import directeur as d
import profs
from nouveaux import refus_rugcheck
from veille import ZONE, cassure, murad

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
MEMES = {"dogecoin", "shiba-inu", "pepe", "bonk", "dogwifcoin", "pudgy-penguins", "official-trump", "floki"}
MISE = 100 / 30


def c(coin, h=1, w=10, m=20, **k):
    return {"coin": coin, "nom": coin, "symbole": coin, "meme": False, "jour": "j", "h": h, "w": w, "m": m, **k}


def verifier():
    proche = lambda a, b: abs(a - b) < 1e-6
    j = lambda n: T0 + timedelta(days=n)
    eq, pf = d.creer(100, T0, ("tendance", "prudent"))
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
    # un élève suit son prof : achat au signal, limite de perte notée à l'achat, vente au signal ; sans leçon il ne fait rien
    sig = lambda n, **k: {**c(n), "usd": 2.0, "achetable": False, "profs": {"connors": k}}
    d.passer(eq, pf, [sig("bas", achat=True, vente=False), sig("non", achat=False, vente=False), c("rien")], {**prix, "bas": 1, "non": 1, "rien": 1}, 12, j(3.1))
    assert [p["coin"] for p in eq["bashaut"]["positions"]] == ["bas"] and "prix_stop" not in eq["bashaut"]["positions"][0]
    d.passer(eq, pf, [], {**prix, "bas": 1.1}, -5, j(3.15))
    assert eq["bashaut"]["positions"]
    d.passer(eq, pf, [sig("bas", achat=False, vente=True)], {**prix, "bas": 1.2}, -5, j(3.2))
    assert not eq["bashaut"]["positions"] and proche(eq["bashaut"]["g20"][-1], 100 * (1.2 * .994**2 - 1))
    # Tendance et Rebond gardent leur façon d'acheter ; le prof leur apprend à vendre, ou à refuser une crypto malade
    e2, p2 = d.creer(100, T0, ["tendance", "rebond"])
    lec = lambda n, **k: {**c(n, **k.pop("var", {})), "usd": 2.0, "profs": k}
    mi, chute = {"achat": False, "vente": False, "stop": 1.84}, {"h": 1, "w": -20, "m": 5}
    lot = [lec("hausse", minervini=mi), {**lec("petite", minervini=mi), "achetable": False}, lec("saine", var=chute, connors={"sain": True}), lec("malade", var=chute, connors={"sain": False})]
    un = {"bitcoin": 100, "hausse": 1, "petite": 1, "saine": 1, "malade": 1}
    ops, _ = d.passer(e2, p2, lot, un, 12, T0)
    assert sorted((o["trader"], o["coin"]) for o in ops) == [("rebond", "saine"), ("tendance", "hausse")] and proche(e2["tendance"]["positions"][0]["prix_stop"], .92)
    assert d.passer(e2, p2, [lec("hausse", minervini={**mi, "vente": True})], un, 12, j(1))[0][0]["raison"] == "la hausse est finie"
    e2, p2 = d.creer(100, T0, ["fusee"])
    m = {**c("m"), "usd": 2.0, "profs": {"minervini": {"achat": True, "vente": False, "stop": 1.84}}}
    d.passer(e2, p2, [m], {"bitcoin": 100, "m": 1}, 12, T0)
    assert proche(e2["fusee"]["positions"][0]["prix_stop"], .92) and not d.passer(e2, p2, [], {"bitcoin": 100, "m": .93}, 12, j(1))[0]
    assert d.passer(e2, p2, [], {"bitcoin": 100, "m": .92}, 12, j(2))[0][0]["raison"] == "le prix est repassé sous sa limite"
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
    # renvoi : −50 % seulement ; l'argent revient dans la caisse
    p20 = {"g20": [-9.0, -11.0] * 10, "b20": [0.0] * 20}
    eq["tendance"] |= {**p20, "especes": eq["tendance"]["especes"] - 17}
    avant = pf["valeur"] - 17
    _, dec = d.passer(eq, pf, [], prix, 5, j(4))
    assert [(x["sens"], x["trader"]) for x in dec] == [("renvoi", "tendance")] and eq["tendance"]["statut"] == "vire" and abs(pf["valeur"] - avant) < 1.5
    assert proche(pf["valeur"], total()) and not eq["tendance"]["positions"]
    # perdre comme Bitcoin n'est pas une raison de virer ; une mauvaise série trop courte non plus
    assert not d.a_virer({"valeur": 90, "depart": 100, "g20": [-10.0, -12.0] * 10, "b20": [-11.0] * 20})
    assert not d.a_virer({"valeur": 90, "depart": 100, "g20": [-19.0] * 19, "b20": [0.0] * 19}) and d.a_virer({"valeur": 50, "depart": 100, "g20": [], "b20": []})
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


def verifier_recrues():
    proche = lambda a, b: abs(a - b) < 1e-6
    j = lambda n: T0 + timedelta(days=n)
    k = lambda n, r, m=False: {**c(n), "meme": m, "usd": 1.0, "profs": {"champion": {"rang": r}}}
    lot = [k(f"c{i}", i) for i in range(1, 9)] + [k("non", None), k("m1", 1, True), k("m2", 2, True)]
    un = {"bitcoin": 100, **{x["coin"]: 1 for x in lot}}
    e, p = d.creer(100, T0, d.EQUIPE)
    assert not d.passer(e, p, [c("x")], un, 12, T0)[0] and "revue" not in e["champion"]  # pas de classement : la revue attend
    assert not d.passer(e, p, lot, un, 9, T0)[0]  # Bitcoin pas en forme : rien, et la prochaine revue est dans 7 jours
    assert not d.passer(e, p, lot, un, 12, j(6))[0]
    ops, _ = d.passer(e, p, lot, un, 12, j(7))
    tient = lambda i: sorted(x["coin"] for x in e[i]["positions"])
    assert tient("champion") == [f"c{i}" for i in range(1, 9)] and tient("meute") == ["m1", "m2"] and len(ops) == 10
    assert proche(e["champion"]["especes"], 0) and proche(e["meute"]["positions"][0]["mise"], MISE * 10 / 8) and proche(p["valeur"], sum(e[i]["valeur"] for i in d.EQUIPE))
    # semaine suivante : c1 n'est plus dans la liste, « non » y entre avec l'argent libéré ; un prix absent bloque la vente
    lot2 = [k("non", 1)] + lot[1:8] + [k("m2", 1, True)]
    ops, _ = d.passer(e, p, lot2, {**{a: b for a, b in un.items() if a != "m1"}, "c1": 2}, 12, j(14))
    assert [(o["sens"], o["coin"]) for o in ops] == [("vente", "c1"), ("achat", "non")] and ops[0]["raison"] == "elle n'est plus parmi les plus fortes" and "m1" in tient("meute")
    assert proche(ops[1]["montant"], MISE * 10 / 8 * 2 * .994**2)
    ops, _ = d.passer(e, p, lot2, un, 5, j(21))
    assert len(ops) == 10 and not tient("champion") and not tient("meute") and ops[0]["raison"] == "Bitcoin n'est plus en forme"
    # échange à la demande du propriétaire : l'argent passe d'un trader à l'autre, sans en créer
    e, p = d.creer(100, T0, ("tendance", "prudent", "brandt"))
    d.passer(e, p, [c("a")], {"bitcoin": 100, "a": 1}, 12, T0)
    ops, dec = d.embaucher(e, "champion", "tendance", 100, j(1), "test")
    d.passer(e, p, [], {"bitcoin": 100, "a": 1}, 12, j(1), acheter=False)
    assert [o["sens"] for o in ops] == ["vente"] and [x["sens"] for x in dec] == ["embauche", "essai"] and e["champion"]["statut"] == "embauche" and e["tendance"]["statut"] == "essai"
    assert proche(e["champion"]["valeur"], 100 / 3 - MISE * (1 - .994**2)) and proche(p["valeur"], sum(e[i]["valeur"] for i in ("champion", "prudent", "brandt")))
    print("recrues ok")


def verifier_profs():
    monte = [100 * 1.004**i for i in range(400)]
    # Connors : creux de 2 jours dans une crypto au-dessus de sa moyenne 200 jours
    assert profs.connors(monte + [monte[-1] * .96, monte[-1] * .92]) == {"achat": True, "vente": False, "sain": True}
    assert profs.connors(monte) == {"achat": False, "vente": True, "sain": True} and not profs.connors(monte[::-1])["sain"] and not profs.connors(monte[::-1])["achat"] and not profs.connors(monte[-150:] + [monte[-1] * .9])["achat"]
    # Minervini : tendance d'un an, force relative, nouveau sommet, limite à 8 %
    m = profs.minervini(monte, 80)
    assert m["achat"] and not m["vente"] and abs(m["stop"] / monte[-1] - .92) < 1e-9
    assert not any(profs.minervini(x, k)["achat"] for x, k in ((monte, 69), (monte, None), (monte[-300:], 99), (monte + [monte[-1] * .99], 99))) and profs.minervini(monte[::-1], 99)["vente"]
    # Tortues : sommet de 20 jours, limite à deux mouvements moyens, sortie au plus bas de 10 jours
    plat = [10.0, 11.0] * 20
    h, b = [x + .5 for x in plat], [x - .5 for x in plat]
    t = profs.tortues(h + [12.5], b + [10.9], plat + [12.0])
    assert t["achat"] and not t["vente"] and abs(t["stop"] - (12 - 2 * (19 * 1.5 + 1.6) / 20)) < 1e-9
    assert profs.tortues(h + [10.2], b + [9.0], plat + [9.5])["vente"] and not profs.tortues(h, b, plat)["achat"]
    assert profs.cowen(monte)["etat"] == "au-dessus" and profs.cowen(monte[::-1])["etat"] == "en dessous"
    # Bubblemaps : des portefeuilles reliés entre eux qui tiennent trop
    ok = {"topHolders": [{"pct": 2.0, "owner": "a"}], "totalHolders": 5000, "token": {"supply": 1000}, "markets": [{"lp": {"quoteUSD": 1e5, "lpLockedPct": 100}}]}
    assert refus_rugcheck(ok, {}) is None and refus_rugcheck({**ok, "insiderNetworks": [{"currentHolding": 300}]}, {}) is None
    assert "reliés" in refus_rugcheck({**ok, "insiderNetworks": [{"currentHolding": 10}, {"currentHolding": 310}]}, {}) and refus_rugcheck({**ok, "token": None}, {}) == "nombre de jetons inconnu"
    print("leçons des profs ok")


if __name__ == "__main__":
    verifier()
    verifier_recrues()
    verifier_profs()
