# Retour au réseau de langage · étape choisie après la preuve

Les trajectoires NumPy du [croisement C219](../rotation/hybrides.json) sont connues et hors du seuil du rejeu. Le calcul qui suit est un diagnostic interne à ce moteur. La nouvelle question part du théorème convexe. Est-ce que le régime de pas du modèle linéarisé suffit à exclure la fausse attribution du trio ? À quel pas la mise à jour observée s’écarte-t-elle de la réponse à noyau fixe ?

1. Un spécialiste distinguerait les variations des marges à l’entrée du dernier pas et la modification de la règle qui les transporte.
2. Partir des signes, des marges initiales et des premières mises à jour linéaires des sept histoires de C219. Les pas ultérieurs et ceux du réseau entier sont disponibles. Les gains finals des hybrides sont connus.
3. Reconstituer la matrice K qui transforme les signes en premier déplacement. Si le système est singulier, compléter par les incréments linéarisés suivants en gardant des lignes de contrôle. Tester la symétrie, la positivité et tous les incréments restants avant interprétation. Calculer le pas relatif par une borne sur la plus grande valeur propre de K/2. Remplacer, à partir de chaque état réel, le déplacement de marges par celui du modèle à noyau fixe, un seul pas à la fois. Retourner ensuite à la vraie trajectoire.
4. Le lecteur peut refaire les produits avec les données archivées. Une mauvaise concordance des incréments (maximum absolu au-dessus de 0,000001 logit), un défaut de symétrie de même taille ou une valeur propre inférieure à −0,000001 invalident cette lecture. Aucun téléchargement.

**Prudent 3/5.** L’écart pourrait être accumulé au fil des pas. Si la dernière mise à jour à noyau fixe conserve un gain supérieur à 0,01, l’explication qui réclame une déviation au dernier pas échoue.
**Radical 5/5.** Le pas relatif du modèle linéarisé pourrait rester sous 8/7 et le remplacement du dernier incrément seul faire repasser le gain sous −0,01. Autrement, abandonner cette explication conjointe. Autre piste, une inversion comparable se produit déjà pour un pas antérieur ou sur les deux couples secondaires.

Comparer chaque fois les mêmes sept marges, au même instant de la trajectoire, à poids de lecture égaux. Le remplacement de la réponse ne constitue pas un entraînement des poids ni une intervention causale dans le transformer. Coût additionnel de lecture des archives et d’algèbre sur sept dimensions. Aucune affirmation prospective.
