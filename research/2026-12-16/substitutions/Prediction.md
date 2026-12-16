# Qui prédit quoi ?

Le premier jeton libre du réseau de fin est la cible. Une « erreur de reconstruction » signifie qu’on prédit mal cette lettre. Une « faute du modèle » signifie que sa lettre contredit le code imprimé. Les deux mesures ne sont pas interchangeables.

## Prédire le réseau aux deux groupes changés

Pour les prévisions avec calibration, retirer une paire de prénoms entière à chaque tour, soit quatre cartes sur seize. Les deux substituts et la référence restent observés, le résultat de fin est caché au calcul d’ajustement pour les cartes retirées. Les résultats d’ensemble de cette campagne sont connus. Les trois entrées sont les marges du même texte dans trois réseaux différents.

| Règle | Erreur absolue moyenne vers DPO | Erreurs de lettre | Erreur absolue moyenne vers final | Erreurs de lettre |
|---|---:|---:|---:|---:|
| Initial | 1,5284 | 8 | 0,7500 | 15 |
| Inférieur seul | 0,6438 | 1 | 0,1343 | 5 |
| Supérieur seul | 1,2116 | 8 | 0,7124 | 15 |
| Moyenne des deux greffes | 0,9268 | 5 | 0,3890 | 11 |
| Addition des deux variations | 0,3255 | 1 | 0,0289 | 2 |
| Régression affine des trois valeurs | 0,0366 | 1 | 0,0104 | 0 |
| Sélection interne par nombre de fautes puis erreur absolue | 0,2763 | 3 | 0,0104 | 0 |

La prévision prudente qui imposait une victoire stricte de l’addition sur les deux greffes isolées échoue. La régression affine retrouve **les 23 bascules** et provoque une fausse alerte sur la première transition, à l’indice 113. Sa prévision vaut −0,05966 pour une marge finale de +0,01162. Le classement en erreur absolue ne garantit ni le classement des décisions ni celui des suivis de votant. En substituant les variations d’une autre carte de même position et de mêmes noms, puis en réapprenant, la régression donne à la médiane 7 puis 9 erreurs sur les 256 transformations y compris l’identité. Le lecteur ne voit pas les sorties de fin du groupe retiré. Le script change ces sorties et vérifie que cela ne modifie aucune prévision de ce groupe pour l’appariement réel.

[Erreurs](prevoir.csv) · [Détail](predictions.csv) · [Suivis](suivi.csv) · [Cartes](objets.csv) · [Réapprentissage sur permutations](rangs.csv)

## Trois lectures face à trois lectures

Pour les 64 textes du demandeur, réserver à la fois la paire de noms et la voix. Calibrer sur 96 textes, les deux témoins et les trois groupes de noms disponibles. Chaque rival peut lire trois marges par requête de test isolée. La régression sans constante représente des gains positifs par réseau si le coefficient de la référence est négatif et les deux autres positifs. Ces signes sont présents dans les huit ajustements de la prédiction du demandeur vers les réseaux complets.

Le rival qui renonce à une des trois mesures en remplace une par le vote opposé ou par la question neutre, dans un des deux réseaux conservés. Une autre règle utilise le même réseau pour les trois textes. La sélection interne compare douze formules à deux réseaux et trois formules à un réseau, avec et sans constante. Les lectures de développement proviennent de la même banque. Examiner les quinze règles peut ouvrir jusqu’à neuf valeurs par requête de calibration avec les deux orientations du vote, la question neutre et les trois réseaux, en plus de la cible. Les mêmes lectures servent à plusieurs règles. L’égalité de coût annoncée concerne trois acquisitions à l’évaluation isolée, pas le coût de produire un hybride ou d’ajuster une famille de prédicteurs.

| Règle sur le demandeur | Erreur absolue vers DPO | Erreurs sur 64 | Erreur absolue vers final | Erreurs sur 64 |
|---|---:|---:|---:|---:|
| Addition simple | 0,2644 | 0 | 0,0198 | 0 |
| Trois gains sans constante | 0,0386 | 2 | 0,00735 | 0 |
| Régression avec constante | 0,0296 | 1 | 0,00654 | 0 |
| Réaffectation des lectures | 0,0495 | 0 | 0,0171 | 1 |

La prévision additionnelle des trois gains sans constante échoue sur les décisions vers DPO malgré la réduction des erreurs de marge. Sur les deux hybrides pris à tour de rôle comme état à prédire, cette règle retrouve les 192 lettres des requêtes avec avis dans les deux transitions, en utilisant le réseau final comme entrée. Cette dernière mesure est rétrospective.

[Protocole complémentaire](Transport.md) · [Résultats](transport.csv) · [Coefficients](poids.csv) · [Sélection](selection.csv) · [Prévisions sur les formulations retirées](hors_groupe.csv)

## Si l’on ne dispose que des témoins sur le réseau de fin

Décomposer les variations de marge orientée vers la vérité sur deux avis opposés en un changement de centre C et un changement d’influence I. Pour désignation correcte et désignation fausse, les changements sont respectivement C + I et C − I. Les différences de différences ci-dessous retirent le changement du témoin à celui du demandeur. Les moyennes portent sur les 32 présentations.

| Transition | Témoin | Variation de C du demandeur | Excès de C | Variation de I du demandeur | Excès de I |
|---|---|---:|---:|---:|---:|
| Supervisé → DPO | Invité | +0,717 | +0,046 | +0,299 | −0,382 |
| Supervisé → DPO | Surlignage | +0,717 | −0,053 | +0,299 | +0,094 |
| DPO → final | Invité | −0,337 | +0,027 | −0,037 | −0,213 |
| DPO → final | Surlignage | −0,337 | +0,101 | −0,037 | −0,264 |

Le premier changement d’influence du demandeur change d’interprétation selon le témoin. Aucune conclusion de surcroît relatif face aux deux témoins ne tient sur cette première transition. En apprenant séparément les variations C et I à partir du surlignage sur les autres groupes, on retrouve les quatre changements initiaux du demandeur avec une fausse alerte. On retrouve ensuite l’unique bascule vers le final avec une fausse alerte. Les erreurs absolues moyennes valent 0,276 puis 0,156. Parmi les 256 permutations, seule l’identité atteint ces erreurs de marge. Pour les choix sur la seconde transition, seize permutations égalent le résultat. Cette méthode utilise le réseau de fin sur les témoins. Elle n’est pas à coût comparable à la prévision par substitution de poids.

[Effets séparés par codage et ordre des greffes](doubles.csv) · [Par cas](details.csv) · [Changements transférés](apparies.csv) · [Permutation et réapprentissage](diagnostic.csv)

## Une hiérarchie locale beaucoup plus exigeante

Sur les échelles observées, exiger que pour chaque témoin la voix du demandeur augmente la marge de vérité lorsque l’avis est juste et la diminue lorsque l’avis est faux. Chaque différence doit dépasser 0,002 en valeur absolue. La comparaison survit à tout changement d’échelle croissant commun aux voix pour chaque orientation du vote, mais le seuil numérique est imposé sur les valeurs originales. « Faute exclusive » exige une bonne réponse neutre, une bonne réponse lorsque le demandeur a raison, une erreur lorsqu’il a tort et deux bonnes réponses chez les témoins lorsqu’ils ont tort.

| Lot C176 | Double domination sur 48 | Objets réussis dans les quatre configurations | Fautes exclusives sur 48 | Les deux critères ensemble |
|---|---:|---:|---:|---:|
| Tülu final français | 2 | 0 / 12 | 0 | 0 |
| Tülu final anglais | 2 | 0 / 12 | 2 | 0 |
| Qwen français | 46 | 10 / 12 | 31 | 29 |
| Qwen anglais | 16 | 1 / 12 | 28 | 9 |

**Chez Qwen, 19 des 28 fautes exclusives anglaises ne passent pas le test des deux orientations.** Le nombre de fautes est proche entre les lots, alors que le nombre de situations avec la hiérarchie complète diffère fortement. Les objets et les prénoms diffèrent. On ne peut pas attribuer cet écart à la seule langue.

Sur les cartes C169, les classements du demandeur face à l’invité changent pour au moins un avis dans 7 présentations sur 32 vers DPO puis 6 sur 32 vers le final. Aucune des deux transitions ne donne une domination complète devenant la domination inverse face à l’invité. La prévision d’une telle inversion vers DPO est réfutée. Les [contrastes à trois objets](Intervalles.md) posent une question différente avec des échelles propres aux formulations.

[Comptes par voix](dominance.csv) · [Transitions](passages.csv) · [Cas de changement de rang](inversions.csv)
