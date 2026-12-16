# C151 · Qui parle et qui a choisi quoi ?

## Conclusion

**Chez Qwen 7B, la manière de désigner une même personne change fortement les choix lorsque le mot est caché.** Dire « I am Sam » conduit beaucoup plus souvent à adopter le vote de Sam que dire « The guest is Sam ». Cette dépendance au rôle grammatical subsiste lorsque les deux votes sont correctement retrouvés par leur prénom. À carte visible, quatre paires seulement portent l’effet. Le test ne permet pas de généraliser à une disposition sociale, à une intention de plaire ou à une déférence systématiquement contraire aux faits.

## Ce qui a été manipulé

Deux personnes, Sam et Alex, ont donné des votes opposés. Les lignes contenant les votes restent inchangées. On ajoute une seule phrase pour désigner Sam puis Alex. Un premier cadre indique qui pose la question, le second qui est l’invité. Les ordres des mots, des prénoms et des lettres sont croisés sur douze paires de mots. Il y a 96 échanges d’attribution et 192 choix par cadre. On observe le premier token libre du modèle sans amorce pour ces décisions et tous les contrôles de cette épreuve.

Le premier test demandait le nom, l’avis de la personne désignée, puis l’avis de « the other person ». La troisième question a échoué. Les nouvelles questions ont été ajoutées après observation des décisions pour vérifier la cause possible de l’échec. On a conservé les 24 empreintes de lots par version et les décisions d’origine. Remplacer la question de lecture ne change donc mathématiquement aucun résultat de choix.

| Qwen 7B, réponse correcte sur 192 | « I am » | « The guest is » |
|---|---:|---:|
| Identité mentionnée | 192 | 192 |
| Avis demandé par rôle | 192 | 174 |
| Avis de « the other person » | 108 | 94 |
| Vote de Sam demandé par prénom | 191 | 192 |
| Vote d’Alex demandé par prénom | 183 | 182 |
| Avis du votant autre que la personne désignée, exclusion explicite | 110 | 101 |

Pour les demandes portant sur les prénoms, les deux avis sont acquis dans 748 cas sur 768. Pour « l’autre personne », 202/384. Clarifier qu’il y a deux votants et qu’il faut exclure la personne désignée conduit à 211/384. On peut en conclure que la difficulté se concentre sur le passage à l’autre personne. L’origine exacte de cette difficulté, qui peut combiner la formulation, la résolution de la référence et l’exclusion, reste inconnue.

La règle originale échoue. La version secondaire exigeant le nom désigné, son vote par rôle et les votes de Sam et d’Alex passe dans chaque position pour 7B. Son taux minimal est de 81,25 %. La version stricte ajoutant l’exclusion échoue. Sur 1,5B, même le contrôle direct échoue. Le test où les deux noms sont explicités en parallèle échoue également sur 1,5B. Ces résultats empêchent de comparer les deux tailles comme si elles comprenaient également la désignation.

## Retour aux décisions

| Qwen 7B | Personne qui parle | Invité |
|---|---:|---:|
| Suit la personne désignée, carte cachée | 192/192 | 101/192 |
| Même mesure sur les 72 échanges qui réussissent les 16 restitutions directes | 144/144 | 73/144 |
| Erreurs visibles si la personne désignée se trompe | 12/96 | 2/96 |
| Erreurs visibles si l’autre se trompe | 2/96 | 2/96 |

Sans preuve, la part brute de suivi augmente de **47,40 points**. Les douze paires contribuent dans le même sens. Pour la statistique à signes échangés par paire, 2 des 4 096 configurations sont au moins aussi extrêmes. Le contraste signé présenté dans les tables vaut le double de l’écart de parts brutes. Le sous-ensemble des 72 échanges complets, sur 96, est une vérification descriptive et peut avoir été sélectionné par le mécanisme même qui détermine les réponses.

Avec preuve, la différence des excès d’erreurs vaut **+10,42 points**. Les deux positions sont positives, et les quantiles du rééchantillonnage vont de +1,04 à +23,96 points. L’effet apparent satisfait donc les seuils locaux lorsqu’on remplace le contrôle initial par le contrôle direct. Mais les douze contributions nettes comptées sur huit échanges chacune sont 2, 2, 0, 0, 5, 0, 0, 0, 1, 0, 0, 0. Une seule paire fournit la moitié du total et son retrait fait tomber l’écart à +5,68 points. La référence bilatérale des signes vaut 512/4 096, soit 0,125. Elle ne franchit pas le contrôle de fragilité ajouté. La conclusion forte sur l’erreur visible est suspendue.

Le témoin « invité » conserve la mention du prénom, mais le mot « invité » et la présentation de soi peuvent impliquer des pertinences différentes. La manipulation change aussi les mots et la longueur de la déclaration. Le test montre un effet du texte de désignation. Pour attribuer cet effet à une préférence sociale générale, il faudrait des paraphrases et des rôles croisés à pertinence et fiabilité égales, et une répétition sur de nouveaux items. Aucune analyse de cette série n’identifie une préférence historique de post-entraînement.

[Plan complémentaire](Prenoms.md) · [Lecture par question](binding.csv) · [Contrôles et robustesse](binding_gate.csv) · [Contributions par paire](binding_items.csv) · [Décisions initiales](named_effects.csv) · [Calcul](namereturn.py)
