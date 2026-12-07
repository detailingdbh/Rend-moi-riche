# Monter la boutique OLAVE sur Shopify (depuis l'iPhone)

Tout se fait dans l'app **Shopify** (App Store) ou sur shopify.com/fr dans Safari.

> Ton ancienne boutique Shopify est **désactivée** (essai terminé). Crée-en une
> nouvelle pour OLAVE avec le même compte, plutôt que de payer pour réactiver l'ancienne.

---

## 1. Créer la boutique
1. Ouvre **shopify.com/fr** puis **Commencer l'essai gratuit**. Vérifie l'offre du moment (elle était de 1 $ par mois pendant 3 mois).
2. Nom de la boutique : **OLAVE**. Pays : **France**. Devise : **euro**.
3. **Paramètres → Boutique** : ajoute ton e-mail et l'adresse de ta micro-entreprise.

## 2. Ajouter le t-shirt (Produits → Ajouter un produit)

**Titre**
```
T-shirt Signature OLAVE — Précommande Drop 01
```

**Description** (remplace ce qui est entre crochets)
```
PRÉCOMMANDE — DROP 01

Le t-shirt Signature OLAVE. Le monogramme sur le cœur, le grand logo « Né de la lave » dans le dos.

• Coupe oversize
• Coton [grammage donné par l'atelier]
• Impression sérigraphie par un atelier français [nom de l'atelier]

Précommande ouverte jusqu'au [date de fin].
La fabrication démarre à la fin de la précommande : expédition au plus tard le [date limite].

Livraison en France : 4,90 €, offerte dès 40 € d'achat. Tous les détails sur la page Livraison.
Visuels non contractuels : photos du produit réel à venir.
```

**Prix** : `25,00 €`

**Variantes** : ajoute deux options
- Couleur : `Obsidienne`, `Gris volcan`, `Ivoire`
- Taille : `S`, `M`, `L`, `XL`, `XXL`

**Précommande** : dans l'inventaire de chaque variante, **décoche « Suivre la quantité »**
(ou coche **« Continuer à vendre en cas de rupture de stock »**).

**Images** : dans le dossier `boutique/olave/produits/` (enregistre-les dans tes Photos) :
face et dos pour chaque couleur. Associe chaque image à sa couleur.

## 3. Livraison (Paramètres → Expédition et livraison) : fait par Claude
- **Standard 4,90 €** pour les commandes jusqu'à 39,99 €.
- **Livraison offerte** (0 €) dès **40 €** d'achat.
- **Express 10,99 €**.
- Zone : France métropolitaine, à domicile. Pour proposer les points relais, il faudra une app (Mondial Relay, Boxtal…).
- Vérifie le **vrai prix d'envoi** d'un t-shirt chez ton transporteur : un colis suivi coûte souvent plus de 4,90 €.

## 4. Paiements (Paramètres → Paiements)
- Active **Shopify Payments**. Il faut ton **SIRET**, ton **IBAN** et une **pièce d'identité**.

## 5. Taxes (Paramètres → Taxes et droits)
- En micro-entreprise avec franchise de TVA : **ne facture pas la TVA**.
- Ajoute sur tes factures : **« TVA non applicable, art. 293 B du CGI »**.

## 6. Pages obligatoires (Boutique en ligne → Pages)
Toutes ces pages sont créées et dans le menu du pied de page :
**À propos, Contact, Livraison, CGV, Mentions légales**.
La politique de confidentialité Shopify existe déjà (Paramètres → Politiques).

Remplace tout ce qui est entre crochets :
- **Mentions légales** : ton nom, ton adresse, ton SIRET, ton e-mail, ton téléphone, le médiateur. L'hébergeur (Shopify) est déjà rempli.
- **CGV** : la date de mise en ligne, ton nom, ton SIRET, ton adresse, ton e-mail, l'**adresse de retour**, le **médiateur** (nom et site).
- **Livraison** : la date de mise en ligne et les délais (expédition et transport) de ton transporteur.

Le **médiateur de la consommation** est obligatoire : choisis-en un (beaucoup proposent une adhésion pour les petites entreprises) avant d'ouvrir.

Le **bouton de rétractation en ligne** est obligatoire depuis le 19 juin 2026 pour la vente en ligne dans l'UE. Vois l'aide Shopify « Droit de rétractation dans l'UE » pour l'activer.

## 7. Le look : fait par Claude sur le thème Horizon
- **Logo** argent centré dans l'en-tête, monogramme en icône d'onglet.
- **Couleurs** : fond `#17171A` (obsidienne), texte `#CFD2D7` (argent), bordures `#3A3D44` (gris volcan). Coins carrés partout.
- **Polices** : Syne ExtraBold pour les titres, Inter pour le texte.
- **Accueil** : bannière « Né de la lave. » + bouton « Précommander », les 3 coloris, un gros plan du monogramme, « Comment ça marche » en 3 étapes, inscription e-mail en bas.
- Les images de la bannière sont dans `boutique/olave/site/`. Les règles du design sont dans le fichier `DESIGN.md` du thème.
- Pour changer un texte ou une image : **Boutique en ligne → Thèmes → Personnaliser**, puis touche la section.

## 8. Avant d'ouvrir
- Passe **une commande test** (Paramètres → Paiements → mode test).
- Vérifie le texte, les prix et la date de livraison sur ton iPhone.
- Remplace les visuels par **les photos du vrai t-shirt** dès que tu as l'échantillon.
