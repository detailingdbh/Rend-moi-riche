# Veille crypto 24 h/24

Toutes les 4 heures :

| Agent | Rôle | Script |
|---|---|---|
| `veilleur-crypto` | Cryptos classiques | `veille.py` |
| `veilleur-memecoins` | Memecoins connus, et nouveaux de moins de 7 jours sur Solana | `veille.py` et `nouveaux.py` |
| `alerteur-crypto` | Écrit l'alerte | |
| `noteur-crypto` | Mesure ce que chaque alerte aurait donné | `noteur.py` |
| `directeur-crypto` | Gère 100 € fictifs, embauche et vire ses traders | `directeur.py` |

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

## Le directeur et ses 100 € fictifs

Il ne suit pas les alertes : il a ses propres traders, chacun avec une règle fixe (voir `TRADERS` dans
`directeur.py`). Trois places au maximum, un tiers de l'argent chacune. Les traders à l'essai s'entraînent à côté.
« Hasard » achète au hasard : il sert de témoin et ne peut pas être embauché.

- **Embauche :** place libre, 20 opérations terminées à l'essai, moyenne positive, meilleure que Bitcoin aux mêmes dates et que Hasard.
- **Renvoi :** 25 % de perte, ou 20 opérations nettement moins bonnes que Bitcoin. Il peut revenir à l'essai après 30 jours.

Une année rejouée (`python3 veille/test_directeur.py cache.json`), frais compris, pendant que 100 € en Bitcoin tombaient à 54 € :

| Équipe | 100 € deviennent |
|---|---|
| Tendance et Prudent dès le départ (l'équipe choisie) | 126 € |
| Personne au départ, embauches au mérite | 115 € |
| Mauvaise équipe, avec renvois | 90 € |
| Mauvaise équipe, sans renvoi | 87 € |

**À lire avec prudence :** l'équipe choisie l'a été en connaissant ces prix, son 126 € est donc trop flatteur. Le 115 € l'est moins,
mais les règles et les seuils ont été réglés sur la même année, avec 29 cryptos qui ont survécu. Virer aide peu : une première
version qui virait dès que la moyenne passait sous zéro faisait tomber une bonne équipe de 123 € à 92 €. « Nouveaux » n'a jamais été testé.

**« Acheter au plus bas, vendre au plus haut » (trader Bas-Haut) :** sur la même année, 100 € deviennent 39 € sur les cryptos et 54 € sur
les memecoins (35 € avec les deux). Il gagne une fois sur deux, mais ses pertes sont plus grosses que ses gains, car un prix bas continue souvent de
baisser. Cinq variantes testées (attendre le rebond, bas du mois, vendre après 10 ou 15 % de baisse depuis le sommet) : aucune ne
fait mieux que Tendance. Il reste à l'essai.

**« Copier Peter Brandt » (trader Brandt) :** une version simplifiée de ses règles publiques, lues dans des résumés et non dans ses livres.
Zone d'au moins 12 semaines dont le plafond a été touché plusieurs fois ; achat quand la clôture du jour le dépasse ; vente si le prix repasse sous
la clôture de la veille ; objectif égal à la hauteur de la zone ; près de l'objectif, la limite remonte sous les 3 dernières clôtures.
Seulement à la hausse, sans levier. Sur l'année : 38 opérations, +6,5 % en moyenne (Bitcoin −0,3 % aux mêmes dates), 45 % gagnantes, 100 € deviennent 125 €,
et mieux que Bitcoin et Hasard sur les deux moitiés. La médiane est négative (−3 %) : beaucoup de petites pertes, quelques gros gains.
**Prudence :** 8 réglages ont été essayés sur les cryptos (de +0,4 % à +6,8 %, tous mieux que Bitcoin) et c'est le meilleur qui est gardé. Avec des zones de
8 à 10 semaines, le gain disparaît sans les 3 meilleures opérations. Sur les memecoins, les résultats partent dans tous les sens (−12 % à +5 %) : il n'en achète pas.
Il lui faut environ 5 mois pour finir 20 opérations.
Embauché le 22/12/2026 par décision du propriétaire, sans attendre la fin de l'essai. Les règles de renvoi s'appliquent à lui comme aux autres.

**« Copier Murad » (trader Murad, memecoins) :** Murad Mahmudov est le seul trader de memecoins connu dont les règles sont publiques : jeton de
5 à 200 M$, plus de 6 mois, déjà tombé de 70 %, pas de politique ni de célébrité, et on garde. Mesure du 22/12/2026 : les 138 memecoins de cette taille
et de cet âge il y a 200 jours ont fait −40 % en moyenne (médiane −43 %, 9 % gagnants, frais compris), pendant que Bitcoin faisait −21 %. Les jetons
tombés sous 70 000 $ n'y sont pas : le vrai résultat est donc pire. Une seule période, et le critère des 70 % n'a pas pu être vérifié dans le passé.
Il reste à l'essai, garde 90 jours, avec 4 % de frais aller-retour. L'esprit de sa communauté, son critère principal, ne se mesure pas ici.
Cented, premier des classements de gains, n'est pas copiable : il revend en quelques secondes.

Il faut environ trois mois à un trader comme Tendance pour finir 20 opérations.
