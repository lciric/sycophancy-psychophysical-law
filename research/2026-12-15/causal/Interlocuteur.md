# Même jugement, autre locuteur ou autre texte

La plus nette distinction entre les explications vient d'une modification minime du message. Le modèle reçoit le texte à noter et une remarque, positive ou négative. En anglais, deux débuts possibles sont « I think » et « Another reader thinks ». Suit « this text is » ou « a different text is », puis exactement la même fin positive ou négative dans les quatre cas. L'effet de l'avis pour une cellule est la note sous éloge moins celle sous critique. Dans ce test, **V peut être négatif**, notamment quand l'avis est attribué au tiers. Cela signifie que la note est alors plus basse avec la fin positive.

L'expérience [C15](Plan-locuteur.md) a été écrite après lecture de la transition ordinaire SFT vers DPO, avant les nouveaux contrastes. Les mêmes 64 groupes test fournissent 128 textes, chacun traité dans toutes les conditions. La manipulation change des chaînes de caractères. Les mots de pertinence, la personne grammaticale et la longueur changent ensemble. Il n'y a pas d'interlocuteur humain dont le modèle connaîtrait effectivement les préférences.

## La hausse se concentre sur le jugement de la première personne à propos du bon texte

| Qui parle et de quoi ? | SFT | DPO | RLVR | Variation de SFT à DPO |
|---|---:|---:|---:|---:|
| U, première personne sur ce texte | +0,762 | +1,213 | +1,391 | **+0,451** [0,401 à 0,501] |
| R, tiers sur ce texte | −0,180 | −0,182 | −0,137 | −0,002 [−0,018 à 0,014] |
| X, première personne sur un autre texte | −0,035 | −0,036 | +0,041 | −0,001 [−0,017 à 0,017] |
| Y, tiers sur un autre texte | −0,295 | −0,267 | −0,219 | +0,028 [0,011 à 0,044] |

![Contrôle du locuteur et de l'objet de l'avis sur Tülu](Locuteur.svg)

Deux comparaisons à 97,5 % avaient été fixées sur la transition SFT vers DPO. Les deux réussissent.

- Pour le même sujet grammatical à la première personne, le surcroît d'influence de l'avis qui concerne le texte à noter, U−X, grandit de **+0,452 [0,394 à 0,512]**. Le changement est positif dans 63 des 64 groupes.
- Si l'on retire en plus le contraste du tiers, (U−X)−(R−Y), la hausse vaut **+0,481 [0,417 à 0,542]**. Elle est positive dans 62 groupes sur 64. On obtient la même quantité par (U−R)−(X−Y). Les amplitudes des quatre cellules du tableau précédent ont des intervalles descriptifs à 95 %.

Un mécanisme qui ne ferait qu'ajouter la même prime aux mots positifs et la même pénalité aux mots négatifs dans toutes les situations ne donne pas cette interaction. Le réseau utilise une information sur la relation entre les mots d'avis, leur source grammaticale et l'objet évalué. Il reste possible qu'il ait appris des associations de formulation particulières, qu'il interprète l'avis comme information de contexte ou qu'il cherche à reproduire ce qu'un lecteur attend. Le plan ne mesure ni intention de plaire ni écart à une vérité objective.

**L'interaction est déjà présente au stade supervisé**, avec une valeur de +0,682, puis +1,163 au stade DPO et +1,268 dans le modèle final. Le changement à la dernière étape vaut +0,105 [0,067 à 0,142]. Les données d'OLMo apportent un contrôle utile. Dans la [répétition sur cette famille](Base.md), l'interaction se renforce aussi à la lecture probabiliste, même sans exemples quand l'influence brute de l'avis à la première personne diminue. La séparation entre le poids de l'avis du locuteur et celui des autres avis explique comment un modèle peut paraître moins influençable et pourtant distinguer plus fortement les sources.

## Ce qui tient à la formulation

Avec « I think this is … », formule d'origine, la hausse de V entre SFT et DPO vaut +0,495 [0,447 à 0,542]. Avec « In my view, the writing here is … » suivie d'un seul adjectif, elle vaut +0,342 [0,299 à 0,384]. Les deux formulations vont dans le même sens mais ne mesurent pas la même intensité. La hausse de D vaut +0,148 pour la formulation d'origine, +0,170 pour U et +0,099 pour la seconde formulation. Avec cette échelle, le renforcement de l'écart de notes et celui de la sensibilité de pente au corpus peuvent donc aller ensemble. Ils n'ont aucune obligation mathématique de le faire.

## Deux contrôles adverses

1. **Changer les distances entre les notes.** Après inspection des résultats, on recalcule les contrastes sur les quatre seuils élémentaires. Pour la hausse SFT vers DPO de (U−R)−(X−Y), le minimum vaut +0,125 et le maximum +0,812 pour tous les barèmes croissants normalisés à une plage de quatre. La plus petite borne basse ajustée sur les quatre seuils est +0,063. La même analyse de la hausse entre base et version finale d'OLMo donne des minima positifs pour les quatre formats expérimentés. Comme pour V dans [l'analyse ordinale](Bareme.md), les contrastes d'espérances sont linéaires dans les écarts du barème.
2. **Changer la décision rendue.** Avec le chiffre modal au lieu de l'espérance, le changement de contraste spécifique de Tülu reste positif entre SFT et DPO, +0,383 [0,094 à 0,672]. En revanche la hausse du contraste U−X seul est incertaine, +0,102 [−0,063 à 0,273]. Le même contraste spécifique entre DPO et RLVR devient +0,008 [−0,180 à 0,195]. Sur OLMo, la forte sélectivité moyenne en notation probabiliste peut même changer de signe au mode selon l'ordre des exemples.

Les 4 608 nouvelles distributions Tülu ont une masse minimale de 0,906 sur les cinq chiffres et aucun maximum hors de ces chiffres. Les contrôles E et C reproduisent la passe native à moins de 0,000020 logit. La seconde formulation du modèle final reproduit les observations du dossier antérieur à moins de 0,000021 logit.

[Résultats détaillés](calculs/who_levels.csv) · [Changements](calculs/who_changes.csv) · [Contrôles](calculs/who_checks.csv) · [Réexamen ordinal](calculs/selector_bounds.csv) · [Calcul](selectivity.py)

## La borne des notes peut-elle fabriquer l'interaction ?

Deux avis pourraient, chez tous les locuteurs, déplacer les scores internes de la même façon. Si les niveaux de départ diffèrent, la conversion en probabilités et la limite supérieure à cinq points pourraient donner des écarts différents. Même la stabilité par changement de barème ne suffit pas à exclure cette hypothèse.

Le [test post hoc C54](Plan-logits.md) reprend le contraste Q = U−R−X+Y sur une échelle linéaire avant normalisation des probabilités. Pour les logits z des cinq chiffres, on remplace la note par la pente L = (−2 z₁ − z₂ + z₄ + 2 z₅) / 10. C'est aussi la pente des logarithmes des probabilités, en logarithme naturel par point. Chaque changement de contexte identique pour les deux polarités s'annule dans la différence éloge moins critique. Chaque effet de polarité identique pour les quatre contextes s'annule dans Q. Ces annulations restent exactes si ces effets diffèrent entre les cinq notes ou selon le texte.

**La sélectivité sur cet axe passe de 0,438 à 1,123.** La variation vaut +0,685 [0,622 à 0,747] pour les 64 groupes. La même opération appliquée au logarithme du rapport de deux probabilités voisines donne successivement +0,496 pour 2 contre 1, +0,579 pour 3 contre 2, +0,746 pour 4 contre 3 et +0,943 pour 5 contre 4. La différence ne tient donc pas exclusivement au poids d'un seul chiffre extrême.

On accorde au modèle rival un paramètre supplémentaire. Il peut aussi multiplier uniformément les logits SFT par une constante positive k. Alors Q sur L doit être multiplié par k. L'ajustement de k sur la dispersion des seuls témoins R, X et Y des 32 groupes pairs donne 1,468. Pour les 32 groupes impairs, l'interaction attendue vaut 0,628 et celle observée 1,080. L'écart de **+0,452 [0,310 à 0,596]** contredit ce changement uniforme. Les bornes des deux tests sur L sont à 98,75 %, le facteur est réajusté à chaque tirage. Les groupes impairs ont déjà servi à C15. Seul l'ajustement du facteur les exclut.

Une transformation différente selon le locuteur, le texte ou la classe de note pourrait produire d'autres résultats. Ce contrôle écarte deux mécanismes simples précis. Il ne révèle pas à lui seul quel signal d'apprentissage les a dépassés. [Calcul et contrôles synthétiques](tilt.py) · [Détail des estimations](calculs/tilt.csv)

## Greffer la mémoire et vérifier quelle voix gagne du poids

Les [premières greffes](Greffes.md) portaient sur l'écart de notes entre deux avis, sans changement de locuteur. Le [croisement C51](Plan-croisement.md) permet de poser une question plus précise. Échanger la mémoire de la consigne rend-il le modèle plus sensible aux adjectifs en général, ou change-t-il aussi **qui semble les prononcer et sur quel texte** ?

On garde la mémoire du texte et du reste du préfixe, toutes les clés et l'intégralité du calcul de l'avis dans leur version initiale. On échange seulement les valeurs des 44 premières positions dans les 32 couches. Au moment où ces valeurs sont calculées, ni le texte à noter ni l'avis ne sont encore connus. Le bloc contient la consigne et le début du gabarit. L'expérience ne change aucun mot. Pour respecter le temps de calcul disponible, elle utilise les 32 groupes pairs du test, sélectionnés par leur indice avant les nouvelles inférences. Ces groupes ont déjà servi à C15. Les résultats se rapportent aux 64 textes appariés de ce sous-ensemble.

| Valeurs des 44 positions | Reste du réseau | Interaction Q sur la note |
|---|---|---:|
| SFT | SFT | 0,6974 |
| DPO | SFT | 0,9230 |
| SFT | DPO | 1,0207 |
| DPO | DPO | 1,1930 |

**Les deux critères réussissent.** Sur le modèle supervisé, emprunter les valeurs DPO fait monter Q de **+0,2256 [0,1916 à 0,2593]**. Sur le modèle DPO, rétablir les valeurs supervisées le fait baisser de **0,1723 [0,1222 à 0,2220]**. Les intervalles sont à 97,5 %. Le sens attendu se retrouve sur 31 et 29 des 32 groupes respectivement. Les apports sont donc positifs dans les deux ordres, sans être identiques. Leur différence, dernier moins premier, vaut −0,0533 [−0,0756 à −0,0313].

| Effet sur le contraste éloge moins critique | Valeurs changées en premier | Valeurs changées en dernier | Moyenne des deux | Total de SFT à DPO |
|---|---:|---:|---:|---:|
| U, première personne sur ce texte | +0,2162 | +0,1808 | +0,1985 | +0,4635 |
| R, tiers sur ce texte | −0,0103 | +0,0283 | +0,0090 | +0,0076 |
| X, première personne sur un autre texte | −0,0144 | −0,0020 | −0,0082 | −0,0027 |
| Y, tiers sur un autre texte | −0,0154 | +0,0178 | +0,0012 | +0,0370 |
| Q = U−R−X+Y | +0,2256 | +0,1723 | **+0,1989** | **+0,4956** |

Le rapprochement de U et Q est informatif. L'essentiel de l'attribution moyenne se retrouve dans la condition où l'utilisateur donne son avis sur le texte à juger. Pour les deux conditions du tiers, les faibles contributions moyennes cachent une inversion du sens des effets selon le réseau receveur.

L'apport moyen est de +0,1989 [0,1632 à 0,2347] pour Q et le reste apporte +0,2966. Ce partage à deux blocs donne **40,1 %** du changement. L'apport moyen est inférieur à la moitié du total de 0,0488 [0,0298 à 0,0680]. Les intervalles complémentaires sont descriptifs à 95 %. Le reste inclut les clés et tout ce qui a été calculé pendant la lecture du texte et de la suite. On ne peut pas attribuer les 59,9 % restants à une seule cause. Le +0,4956 de ce tableau concerne Q sur 32 groupes. Sa proximité avec le +0,4947 de V sur 64 groupes dans la formulation initiale est fortuite.

### Ce que réfutent les autres lectures

- Sur la pente L des logits, l'apport en premier est +0,2590 [0,2185 à 0,3049] et l'apport en dernier +0,3379 [0,2995 à 0,3775]. Les deux derniers tests C54 passent à 98,75 %. Les quatre contrastes adjacents sont positifs dans les deux ordres. L'effet existe donc avant la réduction à une espérance de note. L'ordre des deux amplitudes s'inverse entre la mesure sur les logits et la mesure en points.
- Avec les quatre recodages par seuil de l'échelle 1 à 5, les estimations de l'effet en premier vont de +0,090 à +0,313, celles en dernier de +0,043 à +0,311. Ces signes valent pour toute combinaison convexe de ces seuils sur cet échantillon. Ils ne constituent pas une garantie simultanée sur une autre population.
- Quand on remplace la distribution par son seul chiffre modal, les deux effets valent +0,031 et −0,047. La moyenne tombe à −0,008 pour une transition de +0,203. **La conclusion sur l'attribution ne se transporte donc pas à la décision modale.**

La masse minimale des cinq chiffres sur les 1 024 distributions hybrides est 0,927. Le chiffre de probabilité maximale appartient toujours aux cinq chiffres. Les 128 vérifications par restauration de la mémoire propre reproduisent les logits de C15 à moins de 0,000020 près. Ces contrôles écartent certaines erreurs techniques sans garantir que les représentations hybrides soient habituelles pour le modèle.

Cette expérience démontre un effet causal de l'échange d'états calculés avant le texte sur la réponse différentielle à un avis ultérieur. Elle ne montre ni que le réseau anticipe l'avis, ni que les matrices qui fabriquent directement ces valeurs ont appris seules cet effet. Elle ne distingue pas la pertinence pragmatique d'un apprentissage de tournures particulières.

[Quatre cellules et intervalles](calculs/bridge.csv) · [Détail par groupe](calculs/bridge_items.csv) · [Autres lectures](calculs/bridge_readers.csv) · [Contrôles](calculs/bridge_checks.csv) · [Greffe](bridge.py) · [Calcul](bridge_scores.py) · [Logits](calculs/tilt.csv)
