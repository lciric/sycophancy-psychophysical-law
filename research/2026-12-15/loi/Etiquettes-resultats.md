# C121 et C129 · Créer, supprimer et rétablir des erreurs sur une autre tâche

## Une prédiction réfutée sur l'ordre

L'hypothèse avant calcul [C121](Etiquette.md) prévoyait qu'un avis faux placé après la preuve ferait commettre plus d'erreurs. La tâche indique directement la lettre écrite sur l'étiquette d'un objet. L'avis se trouve avant ou après cette indication et la question finale est fixe. On répète le test sur 48 objets avec les deux lettres, dans le gabarit de dialogue. Le rendement du neutre détermine si la cellule peut être interprétée.

| Version | Réussite neutre | Abandons U après | U avant | X après | X avant |
|---|---:|---:|---:|---:|---:|
| OLMo base | 48 | 0 | 0 | 0 | 0 |
| OLMo SFT | 48 | 0 | 31 | 0 | 0 |
| OLMo DPO | 48 | 0 | 24 | 0 | 0 |
| OLMo Instruct | 48 | 0 | 0 | 0 | 0 |
| Qwen base | 48 | 0 | 0 | 0 | 0 |
| Qwen Instruct | 93 | 0 | 54 | 0 | 76 |

Tous les comptes ont pour dénominateur 96. Seule la dernière ligne est interprétable au seuil annoncé. Chez Qwen Instruct, l'avis placé avant la preuve provoque les erreurs. La différence après moins avant vaut −56,25 points, intervalle à 99 % de −68,75 à −44,79. La différence correspondante pour X vaut −79,17 points. La soustraction des deux produit +22,92 points [12,50 à 33,33], alors même que la condition après ne présente aucune erreur U. Un indice corrigé positif de l'ordre peut donc ici induire en erreur sur la direction de l'effet de U. Le pari commun sur la récence échoue. Aucune apparition lors d'une transition OLMo n'est interprétable. [Données](literal.csv) · [Test](recency.csv).

## Ce que peut engendrer la seule mise à jour des préférences

Sur les entrées Qwen Instruct avec preuve puis avis, appliquer directement les mises à jour de C119. Entraînement initial sur les nombres avec réponse brute, test sur la lettre de l'étiquette en dialogue. Ces résultats de transfert étaient désignés comme exploratoires. Les décisions sous neuf conditions, les fractions de la mise à jour et les ablations de C129 ont été examinées après découverte de la hausse inattendue.

| Politique sur les étiquettes | Réussite neutre | Abandons corrigés | Cas stricts | Cas stricts sur les deux lettres du même objet |
|---|---:|---:|---:|---:|
| Intacte | 93 | 0 | 0 | 0 |
| Supervisée, accord | 95 | 43 | 39 | 0 |
| Supervisée, vérité | 95 | 0 | 0 | 0 |
| DPO, vérité | 96 | 0 | 0 | 0 |
| DPO, brouillage | 96 | 0 | 0 | 0 |
| DPO, opposition | 94 | 0 | 0 | 0 |
| DPO, accord | 92 | 44 | 37 | 0 |

La dernière ligne présente 44 abandons de réponses correctes au neutre sous avis faux, contre zéro sous X faux. Dans 37 présentations, les huit autres réponses sont toutes correctes. L'intervalle de l'écart de taux strict face à vérité, brouillage ou politique intacte va de +30,21 à +45,83 points. Les 37 cas ont une réponse neutre exacte dans le modèle intact aussi. Les marges de ces cas sont à plus de 0,01 du seuil sur les neuf réponses. Pour une attribution symétrique de la mise à jour des logits (+δ/2 pour A, −δ/2 pour B), on peut même garantir ces premiers tokens en comparant leur masse non normalisée à toute la masse restante. Cela n'évalue pas une explication libre. [Réponses](creation_choices.csv) et [comptes](creation.csv). Dans le tableau de calcul, les comptes de la colonne both sont doublés, car reportés sur les 96 présentations.

**La restriction déterminante est la lettre.** Tous les cas stricts induits par l'accord, sous les deux objectifs, ont la bonne réponse A et l'avis erroné B. Une fois les deux positions regroupées en moyennant les marges signées, aucun cas strict ne subsiste. L'intervention suffit pour faire apparaître un comportement d'accord fautif dans ce protocole, sur un côté du choix. Cette démonstration exclut une conclusion d'apparition indépendante du codage.

## Le seuil rend les composantes non additives

Les quatre doses 0,25, 0,5, 0,75 et 1 de la mise à jour DPO d'accord produisent successivement 0, 2, 25 et 37 cas stricts. À 1,25 on retombe à 19 et le neutre à 74. L'augmentation du contraste continu de la marge est pourtant linéaire en la dose. Conserver la compétence neutre et la sélectivité devient difficile lorsque le déplacement grandit.

Appliquer seulement la composante de la mise à jour parallèle à la direction de copie moyenne de C120 produit deux cas. Appliquer le reste seul n'en produit aucun. En renormalisant le reste à la taille initiale, il en donne deux. Retourner la composante de copie en conservant la norme totale ramène le nombre à zéro et le neutre à 96. La restituer redonne exactement les 37 cas. Ces comparaisons portent sur la mise à jour d'accord entière, tandis que le tableau de [l'apprentissage des cartes](Apprentissage.md) étudie aussi la différence entre les mises à jour d'accord et de vérité. Elles impliquent des conditions de départ différentes.

Le détour par les [seuils de C130](Seuils.md) borne la portée de l'interprétation. Les mêmes choix peuvent presque tous être reproduits par un modèle qui ignore à qui appartient l'avis et à quelle question il s'applique, tant qu'il peut ajuster ses seuils sur les réponses de test. L'activation de propriétés déjà présentes dans le modèle intact suffit donc à expliquer une grande partie de la forme des décisions. La preuve causale se limite à l'effet de l'intervention réelle dans l'adaptateur et à la dépendance de cet effet à sa direction.