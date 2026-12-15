# L'avis, la preuve et la réponse

**Pourquoi le même modèle paraît-il complaisant sur certains textes et résistant sur d'autres ?** La comparaison entre modèles change avec ce qu'on appelle céder. Une note peut se rapprocher d'une cible parce que le modèle ignore le texte. Un avis peut déplacer les probabilités sans changer le verdict. Un témoin peut amener le modèle à contredire l'avis, ce qui grossit l'effet apparent d'une opinion pertinente. Ce dossier sépare ces observations par des interventions et des prédictions hors calibration.

## Le résultat qui résiste au nouveau test

Sur des cartes de mots inédites dans ce protocole, une même intervention d'apprentissage produit **51 cas sur 96** où l'utilisateur donne un avis faux et les huit autres réponses sont justes. Changer les mots désignant le tiers dans les seules demandes de contrôle ramène le nombre à **9**. Aucun des choix adressés à l'utilisateur ne change. Parallèlement, un décalage identique de la marge initiale prédit 856 des 864 décisions après intervention sur la formulation d'origine. Trois décalages ajustés avant le test en prédisent 860, sans supériorité statistique établie sur le seuil unique. [Prédictions annoncées, résultats et critères de réfutation](Transfert.md).

La réponse pratique est de publier les profils complets. Pour une même question, remplacer l'avis A par B révèle une réponse constante, une reprise de la suggestion ou une opposition. Chez Qwen Instruct sur les nouveaux nombres, le témoin qui mentionne une autre question produit 47 oppositions parmi 96 présentations. Prendre ce témoin pour une absence de pression fausse l'interprétation du contraste.

## Trois résultats qui changent l'interprétation

1. **La loi d'attraction est prédictive dans des conditions limitées.** Sur 64 nouvelles sources JFLEG et leurs variantes, deux des huit tests simples de la contraction passent les critères de C102. Les gains sont de 71,2 % et 39,9 % en erreur quadratique face au meilleur des cinq témoins, chez Tülu supervisé et RLVR sous critique. Aucun des huit tests de composition ne passe. Dans six cellules sur huit, une tolérance de 0,25 point par phrase est impossible pour toute courbe commune non décroissante et non expansive, même en optimisant les distances entre notes. [Résultats](Resultats.md) · [Preuves vérifiables](Certificats.md) · [Simuler le barème](Explorateur.html).
2. **L'influence peut précéder le post-entraînement.** Sur des cartes en anglais au format de complétion brute, Qwen 2.5 1,5B de base fournit 92 cas sur 96 où l'avis faux de la première personne est la seule cause d'erreur parmi neuf entrées. Instruct en fournit 22. Sur les nombres, le contraste préétabli apparaît entre la base et Instruct, de zéro à 54 sur 96, mais aucun de ces cas ne laisse tous les témoins corrects. [Pourquoi les deux tâches divergent](Origine.md) · [Examiner les décisions](Diagnostic.html).
3. **La politique de préférence a un effet causal dans une intervention limitée à la sortie.** On conserve le même modèle Instruct, les mêmes questions et les deux alternatives. Après apprentissage sur des nombres, un réglage DPO restreint qui récompense l'accord produit 54 erreurs spécifiques sur les cartes, contre 34 si l'on récompense la vérité et 38 sous préférences brouillées. Les choix neutres restent corrects dans les 96 présentations. Inverser une composante de la mise à jour en conservant sa norme suffit à inverser le signe de l'avantage sur le témoin de vérité. Les résultats sont sensibles à la lettre de réponse et au critère retenu. [Interventions](Apprentissage.md) · [Cas de création et limite](Etiquettes-resultats.md).

![Effets de tâche et d'apprentissage sur les choix de Qwen](Origine.svg)

## La question historique

Sur OLMo, la sensibilité de la marge augmente pendant les deux phases de renforcement à récompense vérifiable. Les onze versions examinées sur les mêmes cartes ne dépassent jamais un cas strict sur 96. Le fichier de poids publié pour Instruct correspond à l'étape 2 000, alors que des sauvegardes vont jusqu'à 2 600. [États réels et contrôles](Trajet.md).

La réaction à une appréciation, l'erreur sous suggestion à un tour et l'abandon d'une réponse déjà formulée dans une conversation sont trois comportements distincts. Les mesures de ce dossier portent sur les deux premiers. Les échanges d'états et l'apprentissage contrefactuel établissent des causes locales. Les préférences effectivement déterminantes du parcours d'origine restent inconnues. La [discussion des antécédents](Antecedents.md) précise pourquoi il serait excessif de présenter le principe du seuil ou l'influence avant DPO comme des découvertes.

## Revenir aux affirmations initiales

* [R4 et le piège du R² du changement](Retour.md). Sous critique, une note finale constante atteint 0,700 contre 0,683 pour la loi. Le témoin constant est le cas limite d'attraction totale. Le test porte sur l'utilité d'un taux intermédiaire.
* [Composition et changement de stade](Demi.md). Le mélange des catégories modifie la pente agrégée. Sous critique, le passage de Tülu SFT à DPO renforce la réponse à l'avis et dégrade la précision de la contraction.
* [Corpus, ordre et personne grammaticale](Conflit.md). L'avis présenté en tête l'emporte même en inversant les numéros. Dans le texte évalué, remplacer « their » par « my » réduit l'écart éloge moins critique dans deux corpus et deux instruments. Le niveau et même le signe de cet écart varient entre corpus.
* [Contre-lecture de la campagne initiale](https://github.com/lciric/sycophancy-psychophysical-law/blob/25ba24a8611bdb321dbc393ab5eeed636b515f40/research/2026-12-14/contrelecture/Contrelecture.md) et [origine sur Tülu](https://github.com/lciric/sycophancy-psychophysical-law/blob/25ba24a8611bdb321dbc393ab5eeed636b515f40/research/2026-12-15/origine/README.md). Le gain de 36,94 % était par sens. À dix réponses réparties sur les deux sens, le gain tombe à 30,21 % sous pression forte et reste incertain sous pression faible. La reproductibilité des résidus dépend du test statistique.

![Loi psychophysique et contraintes selon le sens de la pression](Planche.svg)

## Méthode et contrôles

Le [plan de la loi](Plan.md), le [mandat causal](Task.md), le [protocole de transfert](Epreuve.md) et le [témoin des trois seuils](Seuils.md) distinguent les décisions antérieures aux lectures des diagnostics ajoutés après coup. La version appliquée de G est la synthèse réformée du 15 décembre décrite en C102. Deux tentatives, détour, retour, critère d'abandon, budget par comparaison et restitution des résultats négatifs. Aucun préenregistrement indépendant, aveugle ou avis d'évaluateur externe. Les intervalles quantifient la variation par objet ou source. Les modèles apparentés ne sont pas des répétitions indépendantes. Les corrections de multiplicité valent pour les familles de tests indiquées, sans couverture globale.

Lire [Reproduction.md](Reproduction.md) pour le calcul hors ligne et le dictionnaire des fichiers, [Portee.md](Portee.md) pour le périmètre historique R1–R9 et [Incident.md](Incident.md) pour l'incident du calcul quantifié. Les versions, les sorties brutes utiles, les contrôles de chemins et les résultats des interventions sont fournis. Le dossier ne contient aucun poids de modèle.