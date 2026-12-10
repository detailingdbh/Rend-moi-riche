# Monter la boutique OLAVE sur Shopify (depuis l'iPhone)

Tout se fait dans l'app **Shopify** (App Store) ou sur shopify.com/fr dans Safari.

> Ton ancienne boutique Shopify est **désactivée** (essai terminé). Crée-en une
> nouvelle pour OLAVE avec le même compte, plutôt que de payer pour réactiver l'ancienne.

---

## 1. Créer la boutique
1. Ouvre **shopify.com/fr** puis **Commencer l'essai gratuit**. Vérifie l'offre du moment (elle était de 1 $ par mois pendant 3 mois).
2. Nom de la boutique : **OLAVE**. Pays : **France**. Devise : **euro**.
3. **Paramètres → Boutique** : ajoute ton e-mail et l'adresse de ta micro-entreprise.

## 2. Le t-shirt : impression à la demande avec Printful

Plus de précommande : chaque t-shirt est imprimé par **Printful** après la commande
et envoyé directement au client. Tu n'as ni stock ni colis à faire.

**Produit Printful** : Comfort Colors 1717 (Garment-Dyed Heavyweight), 206,8 g/m²,
coupe ample, teint après confection. Impression DTG devant + dos.
Fichiers d'impression : `boutique/olave/impression/` (voir le `LISEZ-MOI.md` du dossier).

**Sur Shopify** (créé par Printful, retouché par Claude) :
- Titre : `T-shirt Signature OLAVE`. Marque : `OLAVE`. Type : `T-shirt`.
- Prix : **39 €** pour toutes les tailles.
- Options : **Couleur** (`Obsidienne` = Black, `Gris volcan` = Pepper) et **Taille** (S à 4XL).
- Description en français, avec le bloc « Sécurité des produits » (GPSR) en bas.
- Photos : 5 par couleur (à plat devant et dos, gros plan du dos, portées), textes alternatifs en français.
- Adresse de la fiche : `/products/t-shirt-signature-olave` (les boutons de l'accueil y mènent).

**Ce qu'il te reste vraiment en poche** (TVA non récupérable, envoi Printful, frais Shopify, URSSAF 12,3 %) :
environ **7,90 €** par t-shirt en S–XL, moins en 2XL–4XL.

**Ivoire** : produit Printful séparé (Comfort Colors 1717 **Ivory**), avec les fichiers
`olave-*-noir.png` (encre noire). Sur Shopify : `T-shirt Signature OLAVE Ivoire`, 39 €,
adresse `/products/t-shirt-signature-olave-ivoire`. Les deux fiches se renvoient l'une à l'autre
(« Existe aussi en… »), et chaque case coloris de l'accueil mène au bon t-shirt.

**Hoodie** : produit Printful (Gildan 18500, 271 g/m²), petit logo sur la poitrine et grand logo « Né de la lave »
dans le dos. Sur Shopify : `Hoodie Signature OLAVE`, adresse `/products/hoodie-signature-olave`, Couleur
(Obsidienne, Bleu nuit, Vert forêt) et Taille (S à 5XL). Coût Printful 27,75 € (S à XL) à 35 € (5XL), hors TVA
et hors envoi. **Prix : 59 €** (à 45 €, il faisait perdre de l'argent une fois l'envoi offert et la TVA Printful payés).
Section « Le hoodie. Même lave, plus chaud. » sur l'accueil, sous les coloris du t-shirt.

**Hoodie clair** : même hoodie, logo imprimé en noir. Sur Shopify : `Hoodie Signature OLAVE Clair`,
adresse `/products/hoodie-signature-olave-clair` (l'ancienne adresse `-1` redirige), Couleur (Gris chiné,
Sable, Cendre, Blanc ; Sable s'arrête au 3XL) et Taille. Coût 26,25 € (S à XL) à 33,75 € (5XL). Prix : 59 €.
Les deux fiches hoodie se renvoient l'une à l'autre.

**Sweat** : `Sweat Signature OLAVE`, `/products/sweat-signature-olave`, col rond 50/50, petit logo
poitrine + grand logo dos. Couleur (Obsidienne, Bleu nuit, Chocolat) et Taille (S à 5XL). Coût 24,45 € (S à XL)
à 31,75 € (5XL). **Prix : 55 €** (à 49 €, il restait environ 5 € par vente et le 5XL faisait perdre de l'argent).

**Coupe-vent** : `Coupe-vent Signature OLAVE`, `/products/coupe-vent-signature-olave`, impression sur toute
la surface, XS à 3XL. Coût 37,50 € (XS à XL) à 41,25 € (3XL). **Prix : 75 €** (à 59 €, il faisait perdre 3 à 7 €
par vente une fois l'envoi (≈ 8,50 €), la TVA Printful, les frais et l'URSSAF payés). Attention : dans Printful, « Black » = la couleur
du zip. Le tissu est blanc tant que le fond du dessin n'est pas mis en noir dans l'éditeur Printful.

**Si tu modifies le produit dans Printful** et que tu le renvoies vers Shopify, Printful
peut remettre ses textes anglais (Color, Black, Pepper…) et son prix de vente. Mets les mêmes prix
de vente dans Printful que sur Shopify, et redemande la retouche des textes.

## 3. Livraison (Paramètres → Expédition et livraison) : fait par Claude
- **Standard 4,90 €** pour les commandes jusqu'à 39,99 €.
- **Livraison offerte** (0 €) dès **40 €** d'achat.
- Pas d'Express : chaque t-shirt est fabriqué après la commande, un envoi rapide n'est pas garanti.
- Zone : France métropolitaine, à domicile.
- C'est Printful qui expédie, et qui te facture l'envoi (environ 5 € TTC pour un t-shirt). Avec la livraison offerte dès 40 €, c'est toi qui paies l'envoi.
- Délais annoncés aux clients : fabrication 2 à 5 jours ouvrés, transport 3 à 5 jours, **5 à 10 jours ouvrés au total**, 30 jours maximum.

## 4. Paiements (Paramètres → Paiements)
- Active **Shopify Payments**. Il faut ton **SIRET**, ton **IBAN** et une **pièce d'identité**.

## 5. Taxes (Paramètres → Taxes et droits)
- En micro-entreprise avec franchise de TVA : **ne facture pas la TVA**.
- Ajoute sur tes factures : **« TVA non applicable, art. 293 B du CGI »**.

## 6. Pages obligatoires (Boutique en ligne → Pages)
Toutes ces pages sont créées et dans le menu du pied de page :
**À propos, Contact, Livraison, CGV, Mentions légales**.
La politique de confidentialité Shopify existe déjà (Paramètres → Politiques).

Rempli par Claude le 10 décembre 2026 : nom (Kevin Debuiche, EI), adresse, SIRET, e-mail, téléphone,
adresse de retour et dates, dans les **Mentions légales**, les **CGV** et la page **Livraison**, plus la ligne
« Sécurité des produits » des deux fiches t-shirt.

**Il reste le médiateur de la consommation** (obligatoire avant d'ouvrir) : CGV article 11 et Mentions légales.
Pistes pas chères : SMP – Société de la Médiation Professionnelle (mediateur-consommation-smp.fr), CM2C (cm2c.net).
Une fois inscrit, il faut son nom, son adresse et son site.

**Bouton de rétractation en ligne** (obligatoire depuis le 19 juin 2026) : page **Rétractation**
(`/pages/retractation`, modèle `page.retractation.json`, section `olave-retractation.liquid`, copies dans
`site/retractation/`). Bouton « Se rétracter du contrat ici », puis « Confirmer la rétractation ici ». Pas besoin de compte client.
La déclaration arrive par e-mail comme un message de contact (objet « RÉTRACTATION ») : **réponds le jour même**
(c'est l'accusé de réception obligatoire), avec l'adresse de retour.

## 7. Le look : fait par Claude sur le thème Horizon
- **Logo** argent centré dans l'en-tête, monogramme en icône d'onglet.
- **Couleurs** : fond `#17171A` (obsidienne), texte `#CFD2D7` (argent), bordures `#3A3D44` (gris volcan). Coins carrés partout.
- **Polices** : Syne ExtraBold pour les titres, Inter pour le texte.
- **Bandeau du haut** : « Livraison offerte dès 40 € ».
- **Bannière 3D** : les trois t-shirts tournent au doigt (glisser à gauche ou à droite), sans lien quand on tape dessus. Section « Bannière 3D OLAVE » : textures dans `boutique/olave/site/3d/` (face à gauche, dos à droite), code dans `olave-3d.js`. Sans 3D, l'image fixe s'affiche. L'ancienne bannière reste dans le thème, masquée.
- **Accueil** : bannière « Né de la lave. » (39 €) + bouton « Commander », les 3 coloris, un gros plan du monogramme, « Comment ça marche » en 3 étapes (Tu commandes / On l'imprime / Tu le reçois), inscription e-mail en bas.
- Les images de la bannière sont dans `boutique/olave/site/`. Les règles du design sont dans le fichier `DESIGN.md` du thème.
- Pour changer un texte ou une image : **Boutique en ligne → Thèmes → Personnaliser**, puis touche la section.

## 8. Avant d'ouvrir
- Passe **une commande test** (Paramètres → Paiements → mode test).
- Vérifie le texte, les prix et la date de livraison sur ton iPhone.
- **Commande un échantillon** dans Printful (Commandes → Nouvelle → Échantillon) pour voir l'impression en vrai.
- Remplace les visuels par **les photos du vrai t-shirt** dès que tu as l'échantillon.
