# Fichiers d'impression OLAVE (Printful)

PNG transparents en 300 dpi, plus les mêmes fichiers en SVG vectoriel si un atelier les demande.

## Quel fichier pour quel t-shirt

| Couleur du t-shirt | Devant | Dos |
|---|---|---|
| Obsidienne (noir) | `olave-devant-argent.png` | `olave-dos-argent.png` |
| Gris volcan | `olave-devant-argent.png` | `olave-dos-argent.png` |
| Ivoire | `olave-devant-noir.png` | `olave-dos-noir.png` |

- **Argent** = `#CFD2D7` (gris clair argenté : l'impression DTG ne fait pas d'encre métallisée).
- **Noir** = `#17171A` (obsidienne).

## Les deux formats

**`olave-devant-….png` et `olave-dos-….png` : à utiliser en priorité.**
- Ce sont des fichiers pleine zone (12 x 16 pouces, 3600 x 4800 px), avec le logo déjà centré et placé en haut.
- Importe-les dans l'emplacement **Devant** ou **Dos**, puis étire-les pour qu'ils remplissent toute la zone d'impression.

**`…-seul.png` : le logo détouré, à la taille réelle.** Utilise-les si la zone d'impression du t-shirt n'a pas le format 12 x 16 pouces.
- **Devant** : règle la largeur sur **10,2 cm** et place le logo en haut de la poitrine, centré.
- **Dos** : règle la largeur sur **27,2 cm** et place le logo à environ **2,5 cm** sous le haut de la zone, centré.

## Tailles sur le t-shirt

- **Devant** : monogramme et nom OLAVE, 10,2 x 6,9 cm. C'est la version pleine, sans facettes : elle peut aussi être **brodée** (choisis un fil gris clair ou argent).
- **Dos** : grand monogramme à facettes, nom OLAVE et « NÉ DE LA LAVE », 27,2 x 30,2 cm.

## Dans Printful

1. Choisis un **t-shirt oversize épais** et les couleurs proches de la marque : noir, gris foncé, crème ou naturel.
2. Si tu ne peux pas mettre un fichier différent par couleur, crée deux produits :
   - un pour les t-shirts foncés, avec les fichiers argent ;
   - un pour l'ivoire, avec les fichiers noirs.
3. Regarde l'aperçu, puis note le **coût total** : t-shirt, impression devant, impression dos et livraison.

Pour régénérer les fichiers :
```
python3 impression.py olave/logo/logo.json <inter-latin-500-normal.woff2> olave/impression
node render_impression.js olave/impression
```
Lance ces commandes depuis le dossier `boutique/`. `impression.py` a besoin de fontTools.
