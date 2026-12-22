# Veille crypto 24 h/24

Toutes les 4 heures :

| Agent | Rôle | Script |
|---|---|---|
| `veilleur-crypto` | Cryptos classiques | `veille.py` |
| `veilleur-memecoins` | Memecoins connus, et nouveaux de moins de 7 jours sur Solana | `veille.py` et `nouveaux.py` |
| `alerteur-crypto` | Écrit l'alerte | |
| `noteur-crypto` | Mesure ce que chaque alerte aurait donné | `noteur.py` |

**Règle d'un signal (cryptos et memecoins connus) :** hausse de 5 à 40 % sur 7 jours, positive
sur 30 jours et meilleure que Bitcoin, moins de 20 % en 24 h, plus de 50 M$ de volume,
solidité d'au moins 45 sur 80.

**Nouveaux memecoins retenus :** de 6 heures à 7 jours, liquidité d'au moins 100 000 $ et verrouillée à
90 %, volume d'au moins 200 000 $, valeur affichée inférieure à 50 fois la liquidité, au moins
1 000 détenteurs, aucun au-dessus de 10 %, les 10 premiers sous 30 %, pas de portefeuilles
jumeaux, pas de création ni de gel possible, pas de taxe, pas en chute. Ces seuils sont des
choix de bon sens, **jamais testés sur le passé** : seul le carnet du QG dira ce qu'ils valent.

## Le test sur un an (décembre 2025 à décembre 2026)

**Phrases à mettre dans les alertes :**

- Cryptos : « Test sur un an : 224 signaux, 48 % gagnants après 30 jours. Plus d'un sur deux a perdu. »
- Memecoins : « Test sur un an : 89 signaux, 34 % gagnants après 30 jours, −9,6 % en moyenne, frais compris. »

| Achat puis revente après 30 jours, frais de 1,2 % inclus | Moyenne | Médiane | Gagnants | Pire | Meilleur |
|---|---|---|---|---|---|
| Tous les signaux (313) | −0,9 % | −3,4 % | 44 % | −57 % | +125 % |
| Signaux cryptos sans memecoins (224) | +2,6 % | −1,4 % | 48 % | −57 % | +125 % |
| Signaux memecoins (89) | −9,6 % | −10,0 % | 34 % | −43 % | +27 % |
| Au hasard, toutes cryptos | −2,3 % | −4,3 % | 41 % | −61 % | +194 % |
| Au hasard, memecoins | −7,0 % | −8,8 % | 34 % | −57 % | +86 % |

**Ne pas lire « +2,6 % » comme un gain attendu.** Cette moyenne vient de quelques grosses hausses :
la moitié des signaux finit à −1,4 % ou moins. Et la séparation a été faite après avoir vu
les résultats, ce qui les embellit.

**Limites :** 30 cryptos connues aujourd'hui (celles qui ont disparu manquent, donc
le vrai résultat est sans doute pire), une seule année, prix quotidiens. Les filtres
de volume et de solidité, et le tri fait par les veilleurs, ne sont pas testés. Les
signaux se chevauchent : l'écart avec le hasard peut être de la chance.

Refaire le test : `python3 veille/backtest.py` (une dizaine de minutes).
