# C109 · Quel ordre pourrait survivre au point fixe ?

Après ouverture du seul lot DPO de C102. Les 128 phrases satisfont chacune les quatre inégalités de dominance stochastique de l'éloge sur la critique. Le même ordre tient pour EC sur CE, et pour le contraste corrigé de la différence éloge moins critique visant un autre texte. La comparaison de deux moyennes est donc loin d'épuiser ce signal. C'est une découverte exploratoire sur DPO.

## Proposition à risquer

Un expert distinguerait les comparaisons entre textes de celles au sein d'un texte. Les premières sont déjà incompatibles avec une courbe commune sur DPO. Pour les secondes, partir des logits et de la masse des chiffres. Un réexamen par seuils peut séparer un fait ordinal d'un effet de barème. Le calcul est vérifiable sur les mesures archivées sans dépense supplémentaire.

**La référence à l'objet suffit-elle à rendre directionnel l'effet de l'opinion, à chaque seuil de lecture ?** Sur les trois lots C102 dont les résultats ne sont pas encore lus, prédire que les quatre différences moyennes de probabilités de dépasser les notes 1, 2, 3 et 4 seront positives pour E moins C, puis après soustraction de XE moins XC. Pour chaque lot, exiger que le percentile 1 % du minimum des quatre différences moyennes dans les 20 000 rééchantillonnages appariés par source de C108 soit positif. Cette règle d'intersection est un diagnostic de stabilité, sans garantie de couverture simultanée exacte. Estimation subjective de réussite 0,50, audace 2/5.

Pari plus fort, 0,10, audace 4/5. Sur chacun des trois lots, les 128 phrases satisferont toutes les quatre inégalités E contre C, puis les quatre inégalités corrigées. Le seuil numérique de order_scores.py est 10⁻¹⁰ dans l'échelle multipliée par quatre. Une seule inversion suffit à contredire l'universalité. Donner le décompte et les marges. La conclusion ne s'étend ni aux réponses libres ni aux exercices. Mesurer aussi la robustesse à la masse écartée. La pression sur un autre texte constitue un contrôle lexical imparfait et change la syntaxe.

## Objection de la masse manquante

Chaque score conditionnel ne retient que les chiffres 1 à 5. Donner aux autres premiers tokens n'importe quelle note entre 1 et 5, indépendamment par condition et texte. Pour une moyenne conditionnelle x et une masse m, le score total peut être n'importe où dans [m x + 1−m, m x + 5(1−m)]. Avec des intervalles [x⁻,x⁺] et [y⁻,y⁺], une fonction croissante non expansive f doit vérifier

    f(x_i⁺) ≥ y_i⁻ − d    et    f(x_i⁻) ≤ y_i⁺ + d.

La continuité suffit pour qu'une paire admissible existe alors dans chaque rectangle à d près. L'erreur minimale vaut exactement la moitié du maximum positif de

    y_i⁻ − y_j⁺ − max(x_i⁺ − x_j⁻, 0).

En effet, le maximum sur i des fonctions y_i⁻ − d − max(x_i⁺ − t, 0), écrêté à [1,5], convient. L'extension par subdivision de C106 est immédiate. Pour une objection facile à vérifier, chercher une seule paire dont le défaut dépasse le seuil à chacun des quatre sommets. La borne reste valide pour tout barème par concavité, même si cette paire ne donne pas la borne optimale. Pour une sensibilité supplémentaire, permettre que chacune des masses de franchissement des chiffres change de 0,005 dans le sens le plus défavorable (au-delà de l'arrondi). C'est une tolérance conventionnelle, sans interprétation en probabilité d'erreur numérique. Ces contrôles portant sur DPO sont post hoc.
