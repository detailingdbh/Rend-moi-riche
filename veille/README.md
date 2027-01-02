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

## Les phrases à mettre dans les alertes

Elles remplacent celles du test sur un an. Test sur 9 ans (2018 à 2026), frais compris, avec les cryptos les plus échangées à l'époque, même disparues depuis
(`veille/ecole/alertes.py`). Prends la phrase qui correspond à `var_30j` de Bitcoin :

- Cryptos, Bitcoin à +10 % ou plus sur 30 jours : « Test sur 9 ans : dans ce cas, 45 % des alertes ont gagné après 30 jours. Plus d'une sur deux a perdu. » (1 071 alertes)
- Cryptos, Bitcoin entre −10 et +10 % : « Test sur 9 ans : dans ce cas, 37 % des alertes ont gagné après 30 jours. Près de deux sur trois ont perdu. » (1 226 alertes)
- Cryptos, Bitcoin à −10 % ou moins : « Bitcoin est faible. Test sur 9 ans : dans ce cas, 30 % seulement des alertes ont gagné après 30 jours. » (224 alertes)
- Memecoins, toujours : « Test sur 9 ans : 33 % des alertes ont gagné après 30 jours. Deux sur trois ont perdu. » (464 alertes)

Depuis 2023, c'est moins bon : 36 % pour les cryptos, 32 % pour les memecoins. Les filtres de solidité et le tri des veilleurs ne sont pas testés.

## Le premier test, sur un an (décembre 2025 à décembre 2026)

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
`directeur.py`). Trois places au maximum, un tiers de l'argent chacune, gains remis en jeu. Équipe depuis le 23/12/2026 : Champion (8 cryptos), Meute (8 memecoins), Brandt. Les traders à l'essai s'entraînent à côté.
« Hasard » achète au hasard : il sert de témoin et ne peut pas être embauché.

- **Embauche :** place libre, 20 opérations terminées à l'essai, moyenne positive, meilleure que Bitcoin aux mêmes dates et que Hasard.
- **Renvoi :** 50 % de perte, rien d'autre (voir « Le concours d'embauche »). Il peut revenir à l'essai après 30 jours.
- **Champion et Meute** revoient leur liste une fois par semaine (`revue`) : ils vendent ce qui n'est plus dans les 8 plus fortes, et tout si Bitcoin est sous +10 % sur 30 jours.

### L'école : 9 années de vrais prix

Le premier test (une année, 29 cryptos connues aujourd'hui) était **beaucoup trop optimiste** : il ne contenait que des survivantes. Tendance y
passait de 100 € à 123 € ; avec les 40 cryptos les plus échangées *à l'époque*, la même règle sur presque la même période tombe vers 40 à 60 €.
Le second examen utilise les prix quotidiens publics de Binance de 2018 à novembre 2026 : plus de 600 cryptos, dont environ 200 disparues.
Scripts : `veille/ecole/` (à lancer dans un dossier vide, avec numpy et numba : `telecharger.py`, `charger.py`, puis les autres).

| 100 € au 1er janvier | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| Bitcoin gardé | 27 | 187 | 397 | 156 | 34 | 251 | 209 | 92 | 66 |
| L'équipe avant l'école | 85 | 112 | 139 | 307 | 64 | 131 | 105 | 63 | 75 |
| L'équipe après l'école | 104 | 97 | 148 | 364 | 82 | 113 | 97 | 88 | 99 |

Équipe : Tendance, Prudent et Brandt embauchés au 1er janvier, renvois et embauches actifs, médiane de 20 tirages.

**Ce que l'étude montre** (4 523 hausses étudiées, 86 400 règles, 169 millions d'opérations simulées, réglages appris sur 2018-2022 et vérifiés sur 2023-2026) :
1. Quand Bitcoin monte après l'achat, 55 % des achats gagnent ; quand il baisse, 15 %. Acheter seulement si Bitcoin a pris 10 % en 30 jours aide presque tous les
   traders, et le résultat s'améliore régulièrement de −10 % à +20 %. D'où `METEO = 10`, le meilleur filtre sur 2018-2022. Brandt n'en a pas besoin.
2. 58 % des achats passent à +10 % ou plus, mais 40 % de ceux-là finissent en perte. Vendre plus tôt (stop suiveur, objectif) ne change rien en moyenne.
3. Une crypto qui a déjà doublé en 30 jours ne gagne ensuite que 28 % du temps.
4. x100 en un an : 56 départs sur 36 434 (8 cryptos), tous en 2020 ou 2021. x10 : 3 %. Médiane un an après : −49 %, et −62 % pour les memecoins.
   Aucun signe connu à l'achat ne les distinguait de façon stable.
5. 93 % des règles gagnent sur les années d'apprentissage, 13 % sur les années d'examen. Les 100 meilleures passent de +7,4 % à +0,2 % par opération.

**À lire avec prudence :** même après l'école, l'équipe n'aurait pas gagné d'argent de 2023 à 2026 (100 € deviennent environ 95 €, contre 319 € pour Bitcoin).
Elle perd surtout moins dans les mauvaises années. Les règles de l'école ont été choisies en voyant toutes ces années : le prochain vrai examen, c'est le direct.
Prix quotidiens d'une seule plateforme, frais de 1,2 % aller-retour. « Murad », « Nouveaux » et les tout petits memecoins n'ont pas d'anciens prix : non notés.

### Le bas, le haut et le graphique

Scripts : `completer.py` (avant `bulletin.py` aussi), puis `signes.py`, `bas_haut.py` et `creux.py`. Cryptos : les 40 plus échangées à l'époque. Memecoins : 25 noms connus, sur Binance.
- **173 340 règles « acheter un creux, revendre plus haut » sur les cryptos** (762 millions d'opérations) : 53 % gagnent sur 2018-2022, 6 % sur 2023-2026. Memecoins, 33 840 règles
  (115 millions) : 67 % puis 26 %. Les 100 meilleures de l'apprentissage perdent toutes à l'examen pour les cryptos, 89 sur 100 pour les memecoins.
- **En portefeuille** (100 €, 10 lignes, médiane de 60 tirages par an) : acheter au bas de 7 jours et revendre au haut de 7 jours donne −65 % par an sur les cryptos (2018-2026) et −41 % sur les
  memecoins (2022-2026). Sans jamais couper les pertes : 70 % de ventes gagnantes, mais −51 % et −40 % par an. Acheter au hasard : −38 % et −39 %.
- **Les mieux classées, choisies en voyant l'examen, donc flatteuses :** attendre un rebond de 15 % avec Bitcoin à +10 % et un volume doublé, +17 % par an, pire année 66 €.
  Pour les memecoins, aucune ne gagne d'argent sur 2022-2026.
- **24 signes** (creux, sommets, RSI, Bollinger, double creux, marteau, moyennes, volume, nombre d'échanges) : depuis 2023, aucun ne gagne plus d'une fois sur deux.
  Panique (−10 % et volume x3) : 14 points de moins que les autres cryptos à 30 jours depuis 2023. Volume ou nombre d'échanges x3 : environ 5 points de moins. Pour les memecoins, pas d'effet clair de la foule.
- **Les réseaux sociaux :** voir « Internet aide-t-il ? ». Aucun historique de messages (X, Facebook, Instagram, Telegram, TikTok, Reddit) n'est lisible ici.

### Le concours d'embauche et le défi 100 € → 200 000 €

Demande du propriétaire (23/12/2026) : embaucher les meilleurs, toujours avec plusieurs cryptos et plusieurs memecoins, et viser 200 000 €. Scripts : `concours.py` et `defi.py`.

- **1 800 candidats, 144 000 essais de 9 ans** (garder les 1 à 8 plus fortes sur 7 à 90 jours) : **un seul essai dépasse 200 000 €** (217 198 €, 2 lignes, sans suite : la médiane de sa règle est 1 484 €).
- **Le record des révisions ne vaut rien.** Au premier tour (292 candidats), le meilleur de 2018-2022 fait 5 811 € avec un memecoin à la fois, puis 27 € à l'examen. Embaucher chaque année
  le recordman : 100 → 80 € de 2020 à 2026. Embaucher le plus régulier (moyenne avec ses réglages voisins) : 100 → 846 €, Bitcoin 828 €.
- **Champion** est ce choix régulier, fait sur 2018-2022 seulement : 8 cryptos les plus fortes sur 21 jours, une revue par semaine, Bitcoin à +10 %. Examen 2023-2026 : 151 €. **Meute** applique la même règle aux memecoins,
  sans réglage : 160 €, mais très peu de memecoins existent dans les données avant 2024. L'idée est connue : [Liu, Tsyvinski et Wu, Journal of Finance 2022](https://www.nber.org/papers/w25882).
- **Le directeur se perdait.** Sa règle « 20 opérations moins bonnes que Bitcoin = viré » faisait 10 à 13 renvois par période et coûtait environ deux tiers de l'argent. Sur 2018-2022, plus il est patient, mieux c'est :
  461 € (renvoi à −25 %), 482 € (−35 %), 542 € (−50 %), 585 € (jamais). Gardé : −50 %.
- **Équipe Champion, Meute, Brandt, 9 ans d'un trait :** 915 € (médiane de 64 tirages, de 133 à 2 841 €), Bitcoin gardé 391 €. **De 2023 à 2026 : 149 €**, l'ancienne équipe 95 €, Bitcoin 319 €. Presque tout le gain vient de 2020 et 2021.
- **En 3 mois :** 1 125 départs, 50 % en gain, 37 % en perte, record 233 €. Toutes cryptos confondues (596, 804 000 départs), en vendant au plus haut : record ×90 (DENT, janvier 2021),
  ×10 une fois sur 206, ×100 et ×2 000 jamais. Passer de 100 € à 200 000 € en 3 mois demande ×2 000.

### 419 memecoins tirés au hasard

Demande du propriétaire (23/12/2026) : « tous les memecoins, pas un seul ». Script : `memecoins.py`. 419 noms tirés au sort parmi les 5 816 connus de CoinGecko, un an de prix (décembre 2025 à décembre 2026).

- **100 € gardés un an deviennent 33 €** (médiane des 248 suivis toute l'année), Bitcoin 54 €. 5 % finissent en gain, 13 % perdent 90 % ou plus, aucun ×10 (meilleur : ×6).
- **La règle de Meute n'aide pas ici** (jetons échangeant au moins 20 000 $ par jour, 4 % de frais). 30 jours après : les 8 plus forts −22 % en moyenne, tous −12 %, les 8 plus faibles −2 % (médiane −14 %).
  Avec Bitcoin à +10 % : −28 %, mais sur 56 jours seulement, en deux grandes périodes. Même sens avec un seuil de 100 000 $. À 500 000 $, pas de différence.
- **Donc la note de Meute (10/20) est flatteuse :** elle vient de 25 memecoins devenus connus. Meute reste dans l'équipe avec de l'argent fictif, pour voir en direct sur les gros memecoins.
- **Prix corrigés avant le calcul :** 226 jours où la source donne le prix en bitcoins au lieu de dollars (sans correction, les moyennes montaient à +6 000 %) et 23 prix aberrants. Achat possible seulement si le jeton s'échange ce jour-là.
- **Limites :** une seule année, mauvaise pour tout le marché. Les memecoins retirés de CoinGecko manquent, donc la réalité est sans doute pire. Le dernier prix connu est gardé quand un jeton ne s'échange plus.

### Acheter un memecoin qui explose

Le propriétaire a fait 20 € → 844 € en une soirée (×42) et dit que l'équipe apprenait mal : elle n'avait jamais testé les memecoins tout neufs. Script : `explosions.py` (28/12/2026).
450 memecoins Solana de 5 à 175 jours tirés au sort parmi 1 234 trouvés sur DexScreener, prix toutes les 5 minutes pendant leurs 82 premières heures. Explosion : ×5 en une heure au plus, avec 10 000 $ d'échanges en 15 minutes. 111 explosions trouvées. Frais : 4 %.

100 € investis deviennent, 24 heures après l'achat :

| Achat après le départ | Cas du milieu | Moyenne | Moyenne sans les 5 meilleurs | En gain |
|---|---|---|---|---|
| 5 minutes | 52 € | 186 € | 107 € | 31 % |
| 30 minutes | 54 € | 235 € | 112 € | 32 % |
| 60 minutes | 69 € | 181 € | 89 € | 32 % |

- **Le plus souvent on perd, mais quelques énormes gagnants tirent la moyenne.** Achat à 30 minutes : 5 jetons sur 111 font plus de la moitié du total. En 24 heures, 10 % ont touché ×10 et 2 sur 111 ont touché ×42, au meilleur moment possible.
- **L'échantillon est flatteur.** La recherche de DexScreener s'arrête à 30 résultats par mot, sans doute les plus actifs d'abord. Parmi les 54 explosés qui ne s'échangent presque plus aujourd'hui (moins de 100 $ par jour), la moyenne tombe à 101, 124 et 92 € : à peu près zéro gain. Dans la réalité, ces jetons morts sont sans doute bien plus nombreux.
- **Vendre après 1 heure, ou à ×2 / −50 %, ne change pas la leçon :** cas du milieu entre 52 et 96 €, moyenne entre 98 et 127 €. Avec un départ à ×3 (185 explosions), même tableau.
- **Conclusion : ni prouvé, ni écarté.** Sur les petits memecoins, c'est la première piste testée ici où la moyenne n'est pas clairement perdante, mais elle dépend de quelques coups rares.
- **Limites :** prix à 5 minutes près, 82 premières heures seulement (ANSEM, parti au 11e jour, n'y serait pas), et acheter au prix affiché n'est pas garanti en pleine explosion. L'équipe passe toutes les 4 heures : elle ne peut pas attraper ces départs aujourd'hui.

### Le même test en direct (en cours)

Demandé par le propriétaire le 31/12/2026. Script : `naissances.py`. But : enlever le défaut de l'étude précédente, qui contenait sans doute trop de jetons ayant réussi.
Le programme note chaque memecoin pump.fun à sa naissance (environ 15 par minute), par séances de deux heures à des moments différents, puis compte **tous** les jetons, morts compris.
Règles fixées avant le premier résultat : explosion ×5 en une heure au plus avec 10 000 $ d'échanges en 15 minutes, dans les 6 premières heures ; achat 30 minutes après (aussi 5 et 60) ; vente 24 heures après ; 4 % de frais.
Limite connue d'avance : quelques jours seulement, pendant les fêtes du Nouvel An.
Séance 1 (31/12, 06:24 à 08:16 UTC) : 1 682 naissances notées. 25 lectures sur 399 ont un trou, donc quelques naissances manquent (a priori au hasard, pas vérifié). 105 jetons sur 1 698 ont dépassé 5 000 $ d'échanges.
Séance 2 (31/12, 19:41 à 21:31 UTC) : 1 775 naissances, 41 trous sur 340 lectures.
Séance 3 (1/1, 16:07 à 17:57 UTC) : 1 550 naissances, 51 trous sur 323 lectures.
Séance 4, la dernière (2/1, 11:15 à 12:40 UTC) : 1 086 naissances, 17 trous sur 249 lectures.
Premier chiffre, **provisoire** (1/1/2027, séance 1 seule) : 1 698 naissances, 10 explosions ×5. 100 € achetés 30 minutes après et vendus 24 heures après deviennent 44 € (cas du milieu) et 49 € en moyenne, 0 gagnant sur 10. À 5 minutes : 23 et 21 € ; à 60 minutes : 68 et 58 €. 17 jetons qui n'ont eu qu'une ou deux bougies de 5 minutes ne sont pas comptés comme explosions ; au moins un d'eux (×28 dans la bougie) en était peut-être une.
Copie des listes : `ecole/naissances/` (à décompresser dans `travail/direct/` si besoin).

### Internet aide-t-il à prévoir les gains ?

Demande du propriétaire (23/12/2026). Scripts : `presse.py` et `presse_etude.py`. Archive publique GDELT, presse et blogs du monde entier, un jour sur deux de 2018 à 2026 : 178 millions d'articles, dont 320 000 sur la crypto.
Part des achats gagnants 7 jours après (frais compris), 2018-2022 puis 2023-2026 :

| Une semaine où… | Cryptos | Memecoins |
|---|---|---|
| toutes les semaines | 44 % puis 40 % | 39 % puis 37 % |
| personne n'en parle | 44 % puis 39 % | 39 % puis 36 % |
| on en parle beaucoup (20 articles et plus) | 41 % puis 39 % | 29 % puis 34 % |
| les articles s'emballent (x3) | 41 % puis 38 % | 29 % puis 32 % |
| les articles s'emballent et le prix a déjà pris 5 % | 39 % puis 35 % | 24 % puis 27 % |

- **Faire la une n'annonce pas une hausse.** Quand le prix a déjà monté, l'emballement est même un mauvais signe dans les quatre cas, mais il est rare (de 54 à 394 cas, souvent les mêmes jetons).
- **4 filtres essayés sur Champion et Meute** (éviter ce qui s'emballe, ce dont on parle beaucoup, ce dont on ne parle pas…) : aucun n'aide nettement. Champion passe de 138 à 145 € au mieux depuis 2023, Meute de 152 à 156 €. Pas ajoutés.
- **Twitter, d'après une étude publiée** ([Merkley et al., Review of Accounting Studies 2024](https://ideas.repec.org/a/spr/reaccs/v29y2024i3d10.1007_s11142-024-09838-4.html), 36 000 messages de 180 influenceurs) :
  +1,8 % le premier jour, puis [−6,5 % en moyenne un mois après](https://www.futurity.org/crypto-influencer-advice-investment-3260122).
- **Pas testés :** Facebook, Instagram, TikTok et Telegram (aucune archive accessible), Google Trends et Reddit (bloqués par le réseau de l'environnement).
- **Limites :** seules les adresses des articles sont lues, et quelques noms sont ambigus (EOS, KAVA). La plupart des petits memecoins n'ont jamais d'article.

### Les profs

Des méthodes publiques, écrites en une seule version avant le test, sans réglage ensuite (`profs.py`). Le code en direct donne les mêmes signaux que le premier test
(412 achats sur 412, 260 jours tirés au sort). Les élèves gardent la leçon n° 1 (Bitcoin à +10 % sur 30 jours).

| Prof | Matière | Élève | Note avant → après | 100 € de 2023 à 2026, avant → après |
|---|---|---|---|---|
| Mark Minervini ([champion 2021, +334,8 %, argent réel](https://www.businesswire.com/news/home/20220124005241/en/2021-United-States-Investing-Championship-Winners-%E2%80%94-Minervini-Smashes-Record)) | Crypto | Fusée | 8 → 11 | 62 → 117 € |
| Mark Minervini (seulement ses ventes) | Crypto | Tendance | 9 → 10 | 58 → 88 € |
| Peter Brandt ([environ 41 % par an, audit cité](https://finnotes.org/people/peter-brandt)) | Crypto | Brandt | 12 | 139 € |
| Larry Connors ([RSI 2 jours](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/rsi-2)) | Achat et revente | Bas-Haut | 8 → 12 | 77 → 113 € |
| Larry Connors (tri des cryptos en bonne santé, et ses ventes) | Achat et revente | Rebond | 6 → 4 | 65 → 87 € |
| Tortues de Richard Dennis ([règles](https://bitsgap.com/academy/strategies/turtle-trading.md)) | Memecoins | Memecoins | 8 → 8 | 65 → 147 € |
| Benjamin Cowen ([sa bande](https://benzinga.com/z/45048427)) | Analyse crypto | Analyste | | |
| Bubblemaps ([LIBRA et MELANIA](https://www.theblock.co/post/341238/bubblemaps-links-single-entity-to-libra-and-melania-memecoins)) | Analyse memecoins | Analyste, Veilleur | | |

- **Pas retenus.** Ansem, le plus connu des memecoins : ses achats et ventes publics ont [perdu environ 470 000 $ en 8 mois](https://www.techflowpost.com/en-US/article/19892) (données incomplètes),
  et une règle inspirée de lui fait 7/20 ici. GCR : très bien classé sur FTX, mais aucune règle publique à copier. Classements de portefeuilles (Kolscan) : les traders s'y inscrivent eux-mêmes.
- **La bande de Cowen** sert à analyser, pas à acheter : pour choisir quand acheter une petite crypto, la leçon n° 1 fait mieux (40 % d'achats gagnants contre 36 % depuis 2023).
- **Limites :** beaucoup du progrès vient du filtre Bitcoin, car même des achats au hasard avec ce filtre font 10/20. Les profs apportent surtout de plus petites baisses. Minervini et Connors viennent des actions.
  L'équipe embauchée fait environ 100 € depuis 2023 (95 € avant : l'écart peut être du bruit). Bitcoin seul : 319 €.
- **Tendance, Prudent, Rebond.** Une seule version par élève, gardée si elle fait mieux en 2018-2022, en 2023-2026 et dans la pire année. Tendance : 863 → 1 134 €, 58 → 88 €, pire année 62 → 72 €. Rebond : 72 → 91 €, 65 → 87 €,
  67 → 92 € ; il finit moins souvent en gain (6 → 4 sur 20) mais perd beaucoup moins, surtout parce qu'il achète deux fois moins. Prudent avec Minervini : 1 079 → 922 €, 84 → 86 €, donc il garde sa règle.
  Ce choix a été fait en voyant les résultats de l'examen : il les embellit. Murad et Nouveaux n'ont pas d'anciens prix, donc pas d'examen possible.
- `nouveaux.py` écarte aussi un jeton si un réseau de portefeuilles reliés (donnée RugCheck) en détient plus de 30 %.

**« Acheter au plus bas, vendre au plus haut » (première règle de Bas-Haut, remplacée par celle de Connors) :** sur la même année, 100 € deviennent 39 € sur les cryptos et 54 € sur
les memecoins (35 € avec les deux). Il gagne une fois sur deux, mais ses pertes sont plus grosses que ses gains, car un prix bas continue souvent de
baisser. Cinq variantes testées (attendre le rebond, bas du mois, vendre après 10 ou 15 % de baisse depuis le sommet) : aucune ne
fait mieux que Tendance.

**« Copier Peter Brandt » (trader Brandt) :** à l'école, il finit en gain dans 59 % des tests et ses pires années restent au-dessus de 85 €, y compris de 2018 à 2025, qu'il n'avait jamais vues.
C'est une version simplifiée de ses règles publiques, lues dans des résumés et non dans ses livres.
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
