# C202 · Reconstruire tous les choix laisse plusieurs explications possibles

Deux questions distinctes se posent à propos des **mêmes poids de Tülu**. Peut-on reconstituer ce qu’un modèle répondra après avoir remplacé ses deux moitiés, si on les a déjà remplacées séparément ? Peut-on en déduire ce qui a changé dans sa façon de traiter l’avis d’une personne ?

**Sur les 448 choix archivés, trois marges par texte et une formule avec deux coefficients ajustables suffisent.** Sur les marges elles-mêmes, même une régression affine à quatre paramètres ne peut pas être exacte. Pourtant, en changeant séparément l’échelle de chaque réseau sans inverser une seule préférence A/B ni un seul classement de textes, les deux substitutions deviennent exactement additives. Nous calculons le prix minimal de cette transformation et ce qui la réfute si l’on restreint les échelles.

Le résultat qui porte directement sur la complaisance vient d’un autre contrôle. **Il existe trois objets pour lesquels chaque paire peut donner l’illusion d’une influence identique dans les trois formulations. Les trois ensemble la rendent impossible**, même si l’on autorise une échelle croissante propre à chacune. Cette propriété résiste aux unités de mesure. Sa fréquence ne suffit pas à établir un avantage social général du demandeur.

![Les trois intervalles et le prix de la perfection](resultats.svg)

## 1. Les poids prédisent les choix

Partir du modèle initial et remplacer les plongements et les seize premiers blocs, puis séparément les poids restants. Sur le même texte, noter A la marge du réseau initial, L et H celles des deux substitutions isolées. La marge est la différence entre les logits des lettres A et B. Prédire la lettre A quand le score suivant est positif.

$$337L+279H-309A$$

Ce score redonne tous les premiers jetons libres des réseaux de fin sur les deux transitions réunies. Les 224 textes portent sur seize cartes réutilisées. Chaque carte existe sous deux codages, chacun avec la preuve seule ou une désignation à la première personne, celle de l’invité ou celle du nom surligné, dans les deux orientations du vote. Tous les premiers jetons sont des lettres. Le taux de restitution d’un modèle peut être excellent quand le modèle lui-même donne des réponses fausses.

| Règle | Supervisé → DPO, erreurs sur 224 | DPO → final, erreurs sur 224 |
|---|---:|---:|
| Garder le choix initial | 8 | 15 |
| Remplacer les premiers blocs seuls | 1 | 5 |
| Additionner les variations, L + H − A | 1 | 2 |
| Régression affine, paire de noms retirée | 1 | 0 |
| Centre de la région apprise sur l’autre transition | 1 | 3 |
| Formule entière ci-dessus, ajustée sur les deux transitions | 0 | 0 |

Les deux dernières lignes séparent transfert et ajustement. Une seule erreur admise sur les 448 multiplie par **206** la perturbation uniforme des entrées que le meilleur score peut tolérer. Les trois observations qui imposent le score parfait concernent l’invité ou le surlignage. Aucune ne mentionne le demandeur à la première personne. La simple addition sans apprentissage suffit déjà aux 128 requêtes de celui-ci.

[Calcul du triangle et des marges de sécurité](Reconstruction.md) · [Prédiction et substitutions entre voix](Prediction.md)

## 2. Les données contraignent l’explication

| Hypothèse | Verdict sur ces mesures |
|---|---|
| Les substitutions s’additionnent sur les logits, à une calibration commune croissante près | Réfutée par un seul texte dans chaque transition |
| Elles s’additionnent après calibration croissante par réseau, le DPO partagé gardant la même calibration | Compatible. Rapport minimal entre les pentes extrêmes de 29 722 / 4 853, soit 6,12446 |
| Même hypothèse avec symétrie autour de zéro | Compatible au prix d’un rapport minimal de 71 791 / 3 580, soit 20,05335 |
| Calibrations symétriques et concaves sur les valeurs positives, même propres à chaque réseau | Impossible pour les 224 textes dans chacune des transitions |
| Le rôle ne change que le niveau de base et l’unité de mesure de l’influence | Réfuté sur des sous-ensembles précis |
| Le post-entraînement crée universellement un avantage pour le demandeur | Aucun résultat de cette analyse ne le démontre |

[Preuves sur les échelles](Echelles.md) · [Trois objets et diagnostic de sélection](Intervalles.md) · [Tests à préserver sur une autre campagne](Suite.md)

## 3. Ce que l’on doit retenir pour l’article

Les substitutions affectent causalement les sorties des réseaux assemblés. Un modèle à deux fractions de poids peut reconstituer les choix et rester ambigu sur leur mécanisme. Les interactions sur l’échelle brute, les inversions qui survivent à un changement d’unité et les fautes propres à la voix du demandeur ont des exigences de preuve différentes. C’est la distinction testable que nous proposons de placer dans l’article. La formule entière et les triples sont des résultats exploratoires pour l’annexe jusqu’à une nouvelle épreuve.

Voici le [protocole de reproduction](Methodes.md), les [mesures originales des greffes](../generalisation/mesures/), les [mesures de réplication antérieures](../prospectif/mesures/) et le [point de départ C201](../liaisons/README.md). C202 réanalyse des observations déjà disponibles. Les variantes d’un même objet, les états liés et les deux copies d’un même DPO ne sont pas des répétitions indépendantes. Aucun nouvel entraînement, aucune priorité scientifique ni validation externe revendiqués.
