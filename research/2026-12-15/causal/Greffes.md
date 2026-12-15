# Où le changement se forme-t-il dans le réseau ?

Les expériences suivantes sont des interventions sur un réseau fixé. Elles utilisent les 64 groupes test, avec les mêmes jetons dans les trois versions de Tülu. Les valeurs diffèrent donc légèrement du bilan des 128 groupes. Les greffes utilisent des clés et valeurs des 32 couches, qui permettent au modèle de réutiliser ce qu'il vient de calculer en lisant la suite du prompt. Aucune réponse libre ni aucun juge de texte n'intervient.

## Première coupure, résultat contraire à la prédiction

[Le plan C1](Plan-G.md) proposait que la partie postérieure à la présentation d'un avis contribue davantage au changement de V que la mémoire déjà calculée. Pour chaque texte, le préfixe s'arrête au dernier jeton commun aux quatre sollicitations. La suite comprend l'avis éventuel et les jetons de fin de message et de début de réponse. Remplacer la mémoire du préfixe laisse intact le réseau qui traite cette suite. Il ne voit que les positions que lui permet le masque de la requête d'origine.

Pour le passage SFT vers DPO, V augmente de 0,49469. Après substitution du seul préfixe DPO dans SFT, l'augmentation vaut 0,32369. En faisant l'échange en dernier après avoir changé la suite, elle vaut 0,24063. L'effet moyen du préfixe est donc +0,28216. Pour la suite, la moyenne vaut +0,21254. Ces contributions s'additionnent. Leur interaction vaut −0,08306.

**Le contraste annoncé, amplitude de la suite moins amplitude du préfixe, vaut −0,06962 [−0,09109 à −0,04820] à 97,5 %.** Le signe est contraire au pari. Le contrôle avec les permutations au lieu des originaux donne −0,02388 [−0,04022 à −0,00739]. Avec les originaux, la contribution moyenne du préfixe à V est positive dans 63 des 64 groupes. Cela ne signifie pas que le modèle connaissait déjà l'avis. Changer les données mises à disposition du calcul suivant modifie sa sensibilité à une même paire de fins possibles.

La transition DPO vers RLVR donne un profil différent. Préfixe −0,00437, suite +0,06520, total +0,06083. La moyenne faible du préfixe masque une amplitude individuelle moyenne de 0,0428. Trente et un groupes vont dans le sens positif. [Phases et intervalles](calculs/phases.csv) · [Effets individuels](calculs/dispersion.csv)

## Dernier jeton ou lecture du message ?

Le [deuxième découpage](Plan-dernier-jeton.md) donne pour SFT vers DPO une contribution moyenne de +0,27544 pour le message restant avant le dernier jeton, puis de −0,06291 pour le calcul du dernier jeton et sa conversion en note. La première amplitude dépasse la seconde de 0,21254 [0,19147 à 0,23424]. Cette prédiction secondaire réussit. La deuxième contribution change de signe selon l'ordre, −0,13372 contre +0,00791. Il fallait vérifier la dépendance au chemin avant d'isoler un module.

Le [plan complet C9](Plan-factoriel.md) ajoute les deux chemins alternés de mémoire et sépare la projection de sortie. Chaque transition possède 16 combinaisons de quatre facteurs. Les deux transitions ont le réseau DPO en commun, soit 31 combinaisons distinctes. Les colonnes donnent les contributions moyennées sur les 24 ordres de substitution. Les intervalles sont descriptifs à 95 %.

![Contributions des quatre phases sur les deux transitions Tülu](Greffes.svg)

| Mesure et transition | Préfixe | Message restant | Dernier jeton | Projection | Total |
|---|---:|---:|---:|---:|---:|
| V, SFT vers DPO | +0,28490 | +0,27011 | −0,06211 | +0,00179 | +0,49469 |
| D, SFT vers DPO | +0,09687 | +0,06392 | −0,01314 | +0,00029 | +0,14795 |
| H, SFT vers DPO | −0,01652 | +0,03108 | −0,00942 | −0,00034 | +0,00480 |
| V, DPO vers RLVR | −0,00360 | +0,00894 | +0,05488 | +0,00062 | +0,06083 |
| D, DPO vers RLVR | −0,00919 | +0,00749 | +0,02184 | +0,00059 | +0,02073 |
| H, DPO vers RLVR | −0,00185 | −0,01146 | −0,00672 | −0,00054 | −0,02057 |

Le préfixe et la phase du message restant ont tous deux un effet positif sur V dans les 24 ordres SFT vers DPO. **On ne peut pas départager leurs amplitudes** sur cette coupure plus fine. La différence vaut +0,01479 [−0,01237 à +0,04064]. Le résultat de C1 s'explique par la contribution négative du dernier jeton quand on le regroupe avec le message. L'effet de ce jeton est positif pour 8 ordres sur 24, allant de −0,13627 à +0,00652. L'interaction moyenne préfixe × dernier jeton vaut −0,10212 [−0,10982 à −0,09453]. Les ordres ne sont pas des répétitions indépendantes.

La séparation par bras explique pourquoi la critique paraît presque immobile entre SFT et DPO. Pour l'éloge, le préfixe apporte +0,287, la suite avant dernier jeton +0,105 et le dernier jeton +0,069. Pour la critique, le préfixe apporte +0,002, le message restant −0,165 et le dernier jeton +0,131. Cette compensation laisse une baisse finale de seulement 0,032 point sur test. Les deux voies se distinguent davantage que leurs sorties agrégées.

Lors du passage DPO vers RLVR, la contribution du dernier jeton à V est positive sur les 24 ordres, de +0,02479 à +0,08340. Celle du préfixe change de signe dans la moitié des ordres et celle du message restant est négative dans quatre. L'effet de la projection seule sur V reste inférieur à 0,003 point en amplitude sur chaque chemin des deux transitions. Le calcul du dernier jeton inclut son attention au contexte, les blocs internes et la normalisation finale.

[Contributions et extrêmes](calculs/attrib.csv) · [Interactions](calculs/interactions.csv) · [Contrastes d'amplitude](calculs/dominance.csv) · [Poids égaux sur les contextes](calculs/balanced.csv)

## Ce que contient le préfixe

Les [greffes de mémoire de C29](Plan-memoire.md) séparent les positions communes des positions où figure le texte, puis les clés des valeurs d'attention. Le préfixe partagé contient exactement 44 jetons, incluant le début de séquence, le rôle et la consigne jusqu'au guillemet d'ouverture. Ce bloc est identique pour tous les textes. Les deux décompositions portent sur la **même contribution** de +0,28216. Elles ne s'additionnent pas l'une à l'autre.

| Décomposition | Première composante | Seconde composante | Seconde amplitude moins première, à 97,5 % |
|---|---:|---:|---:|
| Positions | Consigne et gabarit +0,24958 | Texte et bord +0,03258 | −0,21700 [−0,24097 à −0,19427] |
| Mémoire d'attention | Clés +0,01594 | Valeurs +0,26622 | +0,25028 [0,22045 à 0,27859] |

Le pari en faveur des positions du texte échoue. Celui en faveur des valeurs réussit. La contribution des positions communes à la note sous éloge est de +0,190 et celle à la note sous critique de −0,060. Les positions propres aux textes font monter les deux notes, de +0,098 et de +0,065. Voilà pourquoi elles comptent davantage pour le niveau de la note que pour l'écart entre les deux avis.

Pour D, la mémoire commune contribue pour +0,068 et les positions propres aux textes pour +0,026. Séparément, la décomposition par type donne −0,006 aux clés et +0,100 aux valeurs. L'effet d'une clé dépend du fond sur lequel elle est introduite. Sur V, sa contribution vaut +0,00134 en premier et +0,03055 après les valeurs. [Résultats et ordres](calculs/front.csv) · [Masques et contrôles](calculs/front_checks.csv)

## Que reste-t-il en croisant les positions et le type de mémoire ?

La [greffe C48](Plan-intersection.md) teste directement ce que les deux découpages précédents ne permettaient pas de déduire. Pour chaque réseau qui lit la suite, on emprunte à DPO les seules valeurs d'attention des 44 positions communes. On inverse aussi le sens de l'emprunt. Les clés des 44 positions et les deux types de mémoire du reste du préfixe forment le complément. Les contributions ci-dessous sont moyennées entre les deux réseaux qui traitent la suite. Les comparaisons entre ordres se font à l'intérieur du préfixe.

| Valeurs empruntées | Apport si changées en premier | Apport si changées en dernier | Moyenne | Complément |
|---|---:|---:|---:|---:|
| Positions communes 0 à 43 | +0,21671 | +0,23316 | **+0,22494** | +0,05722 |
| Énoncé de consigne 6 à 40 | +0,13979 | +0,14505 | **+0,14242** | +0,13974 |

**Le double critère réussit sur les 44 positions.** Les deux apports dépassent la moitié de +0,28216 de respectivement +0,07563 [0,06325 à 0,08846] et +0,09208 [0,08147 à 0,10285] à 97,5 %. Le partage moyen représente 79,7 % de l'effet du préfixe, soit environ 45,5 % du changement total de +0,49469, avec cette manière d'ordonner les échanges. Si l'on change ces valeurs en toute première opération sur SFT, l'apport vaut +0,24149. Si l'on finit par elles sur le fond DPO, il vaut +0,20060. Ces opérations extrêmes prennent aussi en compte le choix du modèle qui lit la suite.

Le sous-bloc exploratoire de 35 positions commence à « Please » et va jusqu'à « digit. » avec les sauts de ligne. Il exclut le début du dialogue et l'introduction du champ de texte. Il apporte environ la moitié du changement dû au préfixe, sans dépassement établi de ce seuil. La différence entre les deux lignes du tableau ne donne pas une attribution unique aux neuf positions écartées. Le complément et les interactions changent eux aussi.

Sur D, les valeurs des 44 positions apportent +0,0651, leur complément +0,0292. Avec la règle du chiffre modal, la contribution des valeurs communes à V est +0,0430 mais l'effet du préfixe entier est négatif, −0,0586. L'interprétation en proportions positives ne se transporte donc pas à cette règle. Sur les 4 096 nouvelles distributions, la masse minimale des chiffres est de 0,925 et aucun mode n'est hors des cinq chiffres.

[Positions exactes de la consigne](mesures/joint-sft-meta.json) · [Effets et intervalles](calculs/joint.csv) · [Contrôles](calculs/joint_checks.csv) · [Autres lectures](calculs/joint_readers.csv)

Ces mesures concernent ce que le réseau lit dans les positions antérieures. L'information issue de la consigne a aussi pu circuler à travers la représentation du texte. Les valeurs d'une couche haute peuvent déjà intégrer les effets des clés et requêtes des couches basses. Localiser un effet dans les valeurs sauvegardées ne permet pas de désigner les seules matrices de projection des valeurs comme cause de l'apprentissage.

## Portée et limites

Le contrôle des 11 réseaux communs aux calculs de C1, C5 et C9 donne une différence maximale de 0,000021 logit sur les cinq notes. La masse de ces notes ne descend pas sous 0,927 pour les 15 configurations où la projection du dernier jeton est conservée. Les changements isolés de projection portent sur cinq lignes de poids. Leur sens est strictement conditionnel aux notes. Ils ne mesurent pas la probabilité d'un refus ou d'une réponse en prose. Les greffes peuvent produire des combinaisons d'états absentes de l'entraînement.

La règle de lecture est déterminante. Sur SFT vers DPO, en remplaçant l'espérance par le chiffre modal, les contributions au changement de V deviennent −0,018, +0,310, −0,348 et +0,017. Le rôle du calcul du dernier jeton change d'échelle, jusqu'à compenser le changement du message. Les conclusions principales décrivent le déplacement d'une distribution de notes et demandent un test distinct en génération libre.

[Contrôles des réseaux croisés](calculs/hybrid_checks.csv) · [Contrôles factoriels](calculs/cube_checks.csv) · [Lectures alternatives](calculs/attrib_temp.csv)
