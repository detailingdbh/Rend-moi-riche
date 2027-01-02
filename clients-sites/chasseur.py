#!/usr/bin/env python3
"""Cherche des commerces et artisans indépendants, actifs et démarchables, dans toute la France.

  python3 chasseur.py --tour 0 --vus vus.txt > candidats.json     16 couples département + métier par tour
  python3 chasseur.py --depts 23 87 --metiers garage coiffeur     choix à la main

En 190 tours, tous les métiers sont passés dans tous les départements, puis ça recommence.

Source : Annuaire des entreprises de l'État (recherche-entreprises.api.gouv.fr).
Les entreprises qui s'opposent à la prospection sont écartées. Le script ne sait pas si une
entreprise a un site : chaque candidat doit ensuite être vérifié sur le web.
Rien n'est envoyé à personne, et aucun nom de dirigeant n'est gardé.
"""
import argparse, datetime, json, random, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

DEPTS = [f"{i:02d}" for i in range(1, 96) if i != 20] + ["2A", "2B", "971", "972", "973", "974", "976"]
METIERS = {
    "garage": "45.20A", "restaurant": "56.10A", "coiffeur": "96.02A", "plombier": "43.22A", "boulangerie": "10.71C",
    "institut de beauté": "96.02B", "électricien": "43.21A", "hôtel": "55.10Z", "fleuriste": "47.76Z", "menuisier": "43.32A",
    "restauration rapide": "56.10C", "peintre en bâtiment": "43.34Z", "boucherie": "47.22Z", "paysagiste": "81.30Z", "auto-école": "85.53Z",
    "couvreur": "43.91B", "bar": "56.30Z", "chauffagiste": "43.22B", "traiteur": "56.21Z", "maçon": "43.99C",
    "salle de sport": "93.13Z", "serrurier et métallier": "43.32B", "taxi": "49.32Z", "photographe": "74.20Z", "carreleur": "43.33Z",
    "opticien": "47.78A", "plâtrier": "43.31Z", "gîte et hébergement": "55.20Z", "magasin de vêtements": "47.71Z", "garage moto": "45.40Z"}
PAGES, PAR_TOUR = 24, 16
CHAINES = re.compile(r"\b(norauto|midas|speedy|feu vert|euromaster|point s|carglass|pare.brise|renault|peugeot|citro[eë]n|dacia|ford|toyota|"
                     r"volkswagen|audi|bmw|mercedes|opel|fiat|nissan|hyundai|kia|tesla|ad expert|motrio|eurorepar|bosch|precisium|roady|leclerc|"
                     r"carrefour|intermarche|super u|auchan|mcdonald|burger king|kfc|quick|buffalo|hippopotamus|flunch|courtepaille|del arte|"
                     r"pataterie|leon|subway|domino|pizza hut|campanile|ibis|kyriad|logis|sodexo|elior|compass|holding|lavage|lavauto)\b", re.I)


def lire(params, essais=4):
    url = "https://recherche-entreprises.api.gouv.fr/search?" + urllib.parse.urlencode(params)
    for n in range(essais):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "recherche-entreprises-locales/1.0"}), timeout=25) as r:
                return json.load(r)
        except Exception as e:
            err = e
            time.sleep(1.5 * (n + 1))
    raise err


def dept_de(cp):
    return cp[:3] if cp.startswith("97") else ("2A" if cp[:3] in ("200", "201") else "2B") if cp.startswith("20") else cp[:2]


def chercher(dep, metier, naf):
    base = {"activite_principale": naf, "departement": dep, "etat_administratif": "A", "per_page": 25}
    un = lire({**base, "page": 1})
    pages = range(2, min(un["total_pages"], PAGES) + 1)
    with ThreadPoolExecutor(3) as p:
        reste = list(p.map(lambda n: lire({**base, "page": n})["results"], pages))
    auj, out = datetime.date.today(), []
    for e in un["results"] + [x for r in reste for x in r]:
        # Opposition à la prospection ou diffusion partielle : on n'y touche pas.
        if e.get("opposition_diffusion_commerciale") is not False or e.get("statut_diffusion") != "O":
            continue
        if (e.get("nombre_etablissements_ouverts") or 1) > 3:
            continue
        for t in e.get("matching_etablissements") or []:
            if t.get("activite_principale") != naf or t.get("etat_administratif") != "A" or dept_de(t.get("code_postal") or "") != dep:
                continue
            if t.get("statut_diffusion_etablissement", "O") != "O":
                continue
            societe = not str(e.get("nature_juridique") or "1").startswith("1")
            enseigne = (t.get("liste_enseignes") or [None])[0] or t.get("nom_commercial") or (societe and e["siege"]["siret"] == t["siret"] and e["siege"].get("nom_commercial"))
            nom = enseigne or (societe and e.get("nom_raison_sociale"))
            if not nom or CHAINES.search(nom) or CHAINES.search(e.get("nom_complet") or ""):
                continue  # entrepreneur individuel sans enseigne : son nom est une donnée personnelle
            cree = t.get("date_creation") or e.get("date_creation") or ""
            try:
                age = (auj - datetime.date.fromisoformat(cree)).days / 365
            except ValueError:
                age = 99
            salaries = (e.get("tranche_effectif_salarie") or "NN") not in ("NN", "00")
            pts = (4 if .8 <= age <= 5 else 1 if age <= 10 else 0) + 2 * salaries + societe + bool(enseigne)
            out.append({"cle": t["siret"], "nom": nom.title(), "societe_nom": (e.get("nom_raison_sociale") or "").title() if societe else "",
                        "metier": metier, "dep": dep, "cp": t.get("code_postal") or "", "ville": (t.get("libelle_commune") or "").title(),
                        "adresse": (t.get("adresse") or "").title(), "creation": cree, "salaries": salaries, "societe": societe, "points": pts,
                        "source": "https://annuaire-entreprises.data.gouv.fr/etablissement/" + t["siret"]})
            break
    return un["total_results"], out


def couples(tour):
    """101 départements et 30 métiers n'ont pas de diviseur commun : avancer les deux d'un pas finit par tout couvrir."""
    d, m = list(DEPTS), list(METIERS)
    random.Random(7).shuffle(d)
    return [(d[i % len(d)], m[i % len(m)]) for i in range(tour * PAR_TOUR, (tour + 1) * PAR_TOUR)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tour", type=int)
    p.add_argument("--depts", nargs="+", choices=DEPTS, metavar="DEP", default=[])
    p.add_argument("--metiers", nargs="+", choices=list(METIERS), metavar="METIER", default=list(METIERS))
    p.add_argument("--par", type=int, default=2, help="candidats par couple")
    p.add_argument("--vus", help="fichier : un siret déjà traité par ligne")
    a = p.parse_args()
    if (a.tour is None) == (not a.depts):
        sys.exit("Donne --tour OU --depts")
    liste = couples(a.tour) if a.tour is not None else [(d, m) for d in a.depts for m in a.metiers]
    vus = set(open(a.vus).read().split()) if a.vus else set()
    stats, sortie = {}, []
    for dep, metier in liste:
        try:
            total, c = chercher(dep, metier, METIERS[metier])
        except Exception as e:
            stats[f"{dep} {metier}"] = f"panne : {e}"
            continue
        c = sorted((x for x in c if x["cle"] not in vus), key=lambda x: (x["points"], x["creation"]), reverse=True)
        stats[f"{dep} {metier}"] = f"{total} entreprises, {min(a.par, len(c))} à vérifier"
        sortie += c[:a.par]
    json.dump({"stats": stats, "candidats": sortie}, sys.stdout, ensure_ascii=False, indent=1)
    if stats and all(s.startswith("panne") for s in stats.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
