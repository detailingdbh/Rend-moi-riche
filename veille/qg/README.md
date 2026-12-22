# QG crypto

Page : https://claude.ai/artifact/Efgv1pcgvJgQq1jiXdtEJ3 (identifiant `6eada9ea-d04e-421d-aa9c-bd87344f60e8`)

La page lit sa base en direct : dès qu'un agent écrit, le robot bouge. Heures en UTC, format `2026-12-22T22:22:00Z`.

| Document | Champs |
|---|---|
| `agents/<id>` | `statut` (`travail`, `pause` ou `panne`), `tache`, `depuis`, `dernier`, `dernierQuand` |
| `alertes/<AAAAMMJJ-HHMM-coin>` | `coin` (identifiant CoinGecko), `nom`, `symbole`, `memecoin`, `quand`, `prix_alerte`, `btc_alerte`, `solidite`, `raison`, `risque` ; puis `noteur.py` ajoute `prix_actuel`, `gain`, `gain_btc`, `maj`, `gain_7j`, `gain_30j`, `terminee` |
| `journal/<AAAAMMJJ-HHMMSS-id>` | `quand`, `agent` (identifiant), `texte` (une phrase simple) |
| `marche/actuel` | `quand`, `btc_prix`, `btc_24h`, `btc_30j`, `scannees` |

Identifiants : `analyste-crypto`, `veilleur-crypto`, `alerteur-crypto`, `noteur-crypto`.
Modifier un document existant demande sa version (`ifVersion`) : le lire juste avant.
Les gains sont en %, frais de 1,2 % compris. Argent fictif.
