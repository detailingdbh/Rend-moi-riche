# Veille crypto 24 h/24

Toutes les 4 heures, `veille.py` scanne environ 270 cryptos et memecoins.
`veilleur-crypto` élimine les pièges, `alerteur-crypto` écrit l'alerte.

**Règle d'un signal :** hausse de 5 à 40 % sur 7 jours, positive sur 30 jours et
meilleure que Bitcoin, moins de 20 % en 24 h, plus de 50 M$ de volume,
solidité d'au moins 45 sur 80.

## Le test sur un an (décembre 2025 à décembre 2026)

**Phrase à mettre dans les alertes :** « Test sur un an : 313 signaux, 44 % gagnants
après 30 jours, −0,9 % en moyenne, frais compris. La règle n'a pas gagné d'argent. »

| Achat puis revente, frais de 1,2 % inclus | Moyenne | Médiane | Gagnants | Pire | Meilleur |
|---|---|---|---|---|---|
| Signaux, après 7 jours | −0,1 % | −2,9 % | 36 % | −31 % | +72 % |
| Au hasard, après 7 jours | −1,9 % | −2,8 % | 36 % | −44 % | +88 % |
| Signaux, après 30 jours | −0,9 % | −3,4 % | 44 % | −57 % | +125 % |
| Au hasard, après 30 jours | −2,3 % | −4,3 % | 41 % | −61 % | +194 % |

La règle a perdu un peu moins que le hasard, mais elle a perdu.

**Limites :** 30 cryptos connues aujourd'hui (celles qui ont disparu manquent, donc
le vrai résultat est sans doute pire), une seule année, prix quotidiens. Les filtres
de volume et de solidité, et le tri fait par le veilleur, ne sont pas testés. Les
signaux se chevauchent : l'écart avec le hasard peut être de la chance.

Refaire le test : `python3 veille/backtest.py` (une dizaine de minutes).
