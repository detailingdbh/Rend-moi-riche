# QG crypto

Page : https://claude.ai/artifact/Efgv1pcgvJgQq1jiXdtEJ3 (identifiant `6eada9ea-d04e-421d-aa9c-bd87344f60e8`)

La page lit sa base en direct : dès qu'un agent écrit, le robot bouge. Heures en UTC, format `2026-12-22T22:22:00Z`.

| Document | Champs |
|---|---|
| `agents/<id>` | `statut` (`travail`, `pause` ou `panne`), `tache`, `depuis`, `dernier`, `dernierQuand` |
| `alertes/<AAAAMMJJ-HHMM-coin>` | `type` (`crypto`, `memecoin` ou `nouveau`), `coin` (identifiant CoinGecko ; pour un `nouveau`, l'adresse Solana complète), `nom`, `symbole`, `memecoin`, `quand`, `prix_alerte`, `btc_alerte`, `solidite`, `raison`, `risque` ; puis `noteur.py` ajoute `prix_actuel`, `gain`, `gain_btc`, `maj`, `gain_1j` (nouveaux), `gain_7j`, `gain_30j`, `terminee` |
| `journal/<AAAAMMJJ-HHMMSS-id>` | `quand`, `agent` (identifiant), `texte` (une phrase simple) |
| `traders/<id>` | un trader du directeur : `statut` (`embauche`, `essai`, `vire`), argent, achats en cours, résultats, `revue` (dernière revue de la semaine de Champion et Meute). Écrit par `directeur.py` seulement |
| `portefeuille/actuel` | `valeur`, `valeur_btc`, `caisse`, `depart`, `debut`, `maj`. Écrit par `directeur.py` seulement |
| `operations/…`, `courbe/…` | décisions du directeur, et valeur à chaque passage. Écrits par `directeur.py` seulement |
| `ecole/bulletin` | leçons, profs, notes des traders et `defi` (`intro`, `note`, `lignes` avec `nom`, `valeur`, `mot`), d'après `veille/ecole/`. Mis à jour seulement après une nouvelle session d'école |
| `marche/actuel` | `quand`, `btc_prix`, `btc_24h`, `btc_30j`, `scannees`, et `cowen` (`au-dessus`, `en dessous` ou `dedans` : champ `etat` de `bande_cowen` affiché par `veille.py`, absent s'il manque) |

Identifiants : `analyste-crypto`, `veilleur-crypto`, `veilleur-memecoins`, `alerteur-crypto`, `noteur-crypto`, `directeur-crypto`.
Modifier un document existant demande sa version (`ifVersion`) : le lire juste avant.
Les gains sont en %, frais compris : 1,2 % pour une crypto, 4 % estimés pour un nouveau memecoin. Argent fictif.
