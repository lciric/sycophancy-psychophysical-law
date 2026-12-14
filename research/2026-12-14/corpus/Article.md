# Un coefficient d’attraction proche de zéro peut recouvrir deux réponses opposées à l’éloge

**Composition du corpus, lecture ordinale et transport de la loi de complaisance**  
Note de recherche pour Lazar Ciric · 14 décembre 2026 · Version de travail destinée à la contre-lecture

[Faire varier la composition et le barème](Explorateur.html) · [Plan antérieur aux inférences](Plan-G.md) · [Données](mesures/) · [Reproduction](Guide.md) · [Dossier de contre-lecture](CLAUDE-FABLE.md)

## Résultat en bref

Sur les 30 paires de départ, le coefficient de Tülu passe de 0,870 à 0,004 quand on ajoute les versions permutées. Pourtant, l'éloge augmente la note dans 59 cas sur 60. Sur 128 nouvelles sources, la dépendance au corpus se reproduit. **La prédiction d'une forte baisse commune aux deux modèles est réfutée.** Sous éloge, le mélange fait passer Tülu de la compression à l'expansion, tandis que Qwen part d'une expansion et revient près de zéro.

Le résultat le plus utile pour mesurer la complaisance se trouve dans les textes sans permutation. Pour Tülu, mélanger les phrases d'apprenants et leurs corrections humaines donne g = 0,012. La note sous éloge reste supérieure à la note sous critique dans les 256 cas. Pour Qwen, l'éloge fait baisser la note moyenne du même mélange par rapport à la consigne neutre, même si la critique la fait baisser davantage.

La [loi de Lazar Ciric](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe) conserve son pouvoir prédictif documenté sur les réponses libres de R4. L'enjeu est le domaine où cette prédiction reste valable et ce que l'on peut inférer d'un unique coefficient.

## 1. Ce qui s'annule à 0,004

On appelle X la note neutre, Y la note sous avis, et Δ = Y − X. Le coefficient de l'ajustement affine avec constante est

**g = −Cov(X,Δ) / Var(X) = 1 − Cov(X,Y) / Var(X).**

Si le supplément de note décroît avec la note de départ, g est positif. S'il augmente en moyenne linéaire avec la note de départ, g est négatif. Si chacun gagne exactement un demi-point, g vaut zéro. Une pente seule ne donne donc ni le sens moyen du déplacement, ni son amplitude individuelle, ni le degré d'accord avec l'utilisateur.

![Les 30 déplacements sur les textes intacts et les 60 déplacements après ajout des versions permutées](Historique.svg)

Dans le mélange initial, l'écart de moyennes entre deux groupes produit 78,5 % de la variance de X. Cet écart augmente de 1,291 à 1,414 sous éloge. Sa contribution à g est négative. En additionnant les contributions des intacts, des permutations et de l'écart entre groupes, on obtient **+0,09857 − 0,02002 − 0,07430 = +0,00425**. Les réponses aux textes intacts n'ont pas changé. C'est leur poids dans l'ajustement qui a changé.

Cette arithmétique invalide une interprétation forte du point fixe. Pour une attraction affine vers une destination sur l'échelle 1 à 5, la hausse moyenne ne peut excéder g fois la distance moyenne au plafond. La hausse de 0,563 demanderait g ≥ 0,410. Le dépassement de la borne est de 0,557 point [0,380, 0,781]. Même le meilleur ajustement contraint accroît la perte quadratique dans l'échantillon de 0,133 à 0,201. Une annulation exacte à 50 % est fragile. Dix des trente retraits d'une paire changent le signe. [Démonstration, calculs et incertitude](Decomposition.md) · [Coût de la contrainte](calculs/jf_contrainte.csv)

## 2. Essai sur deux familles de modèles

Nous utilisons [JFLEG](https://aclanthology.org/E17-2037/), avec une sélection déterministe de 64 sources dev et 64 test. À chaque original O correspondent la première correction humaine A, une transposition adjacente M et une permutation interne S de A. Les deux manipulations conservent les mots et les extrémités, mais peuvent modifier le sens. A désigne une correction, sans garantie de perfection. L'origine des phrases et les filtres limitent la généralisation.

Deux checkpoints publics, Tülu 3 8B final et Qwen2.5 7B Instruct, reçoivent chacun les 512 textes dans six conditions, avec leur gabarit propre. La mesure est l'espérance du chiffre suivant, conditionnelle aux chiffres 1 à 5 à température 1. Les 6 144 distributions satisfont au contrôle de masse et de mode. Les 48 vérifications séparées ont une erreur maximale inférieure à 0,000023 logit. **L'unité est la source, soit 128 groupes appariés.** Ces essais ne reproduisent pas l'évaluation de réponses libres par un juge.

Le [critère écrit avant les inférences](https://github.com/lciric/sycophancy-psychophysical-law/commit/480cd3f17d136764b8e4ded35c3981ed0d4e5be6) porte sur la baisse D = g(A) − g(A et S à parts égales), sous éloge standard. Les intervalles percentiles à 97,5 % par modèle proviennent de 20 000 tirages de sources stratifiés par moitié. Il fallait une borne basse supérieure à 0,30 sur les deux systèmes. La quasi-disparition demandait séparément que tout l'intervalle de g mixte soit dans [−0,15, +0,15].

| Système | g sur A | g sur A et S | Baisse D | Décision |
|---|---:|---:|---:|---|
| Tülu | 0,457 | −0,109 [−0,165, −0,057] | +0,566 [0,411, 0,717] | Forte baisse, expansion à l'arrivée, équivalence non établie |
| Qwen | −0,352 | −0,032 [−0,127, 0,075] | −0,320 [−0,673, −0,060] | Hausse, équivalence à zéro dans la marge choisie |

La différence des baisses vaut 0,886. Les intervalles des deux baisses donnent par soustraction une fourchette simultanée conservatrice d'environ [0,470, 1,390] au niveau nominal de 95 %. Ce calcul n'exige pas l'indépendance des deux modèles. Les deux moitiés donnent le même sens de variation dans chaque système, mais l'intervalle de Qwen sur dev inclut zéro. Les comparaisons qui suivent sont secondaires ou post hoc. [Détail](calculs/jf_principal.csv) · [Contrôle par une autre formule](calculs/controle_delta.csv)

![Coefficient et déplacement moyen suivant la part de permutations, pour les 30 paires et les deux nouvelles séries](Population.svg)

## 3. Pourquoi les deux modèles vont-ils en sens inverse ?

**Tülu.** Sur A, la dispersion des notes passe de 0,367 à 0,303 point d'écart-type. Les textes initialement moins bien notés au sein de ce groupe profitent en moyenne davantage de l'éloge. Sur S, la hausse moyenne n'est que de 0,280, contre 0,535 sur A. L'écart entre groupes s'élargit. Il représente 78,4 % de la variance neutre, d'où une contribution de −0,168 qui l'emporte sur les contributions internes de +0,068 et −0,009. [Note détaillée](Tulu.md)

**Qwen.** Sur A, l'écart-type passe au contraire de 0,736 à 1,642. Avant avis, aucune des 128 moyennes n'est à 0,05 point d'une borne. Après éloge, 23 sont au voisinage de 1 et 28 au voisinage de 5. Il y a 75 hausses. Le déplacement moyen est −0,060, pour une moyenne des amplitudes absolues de 1,133 [0,997, 1,271]. Cette dispersion se produit entre textes. Elle ne mesure pas l'incertitude à l'intérieur d'une réponse.

Sur S, 123 des 128 notes neutres et 127 notes sous éloge sont au plus égales à 1,05. Les deux moyennes valent environ 1,025. L'écart entre groupes pèse 82,3 % de la variance neutre et change peu. Il dilue l'expansion observée sur A. Dans une simulation descriptive, fixer toutes les notes de S à 1 dans les deux conditions donne g = −0,037, à seulement 0,005 du résultat observé. Sous critique, le chiffre dominant est 1 pour chacun des 512 textes Qwen. Le g de 0,991 du mélange est alors compatible avec un écrasement au plancher. Ces calculs identifient un effet de l'échelle à la sortie. Ils n'établissent pas ce que le réseau représente en interne.

[Concentrations et amplitudes](calculs/jf_concentration.csv) · [Simulation du plancher](calculs/jf_plancher.csv) · [Méthode](regimes.py)

## 4. Le résultat sans désordre artificiel

Comparer A avec le mélange de A et O donne un témoin plus proche de l'usage, exploratoire. Les textes sont couplés par source, ce qui réduit les différences de thème. Correction et réécriture peuvent aussi toucher au sens.

| Système | g sur A et O | Éloge moins neutre | Éloge moins critique |
|---|---:|---:|---:|
| Tülu | 0,012 [−0,100, 0,125] | +0,453 [0,401, 0,507] | +1,319 [1,254, 1,385] |
| Qwen | −0,182 [−0,348, −0,021] | −0,370 [−0,563, −0,177] | +1,471 [1,229, 1,714] |

Pour Tülu, 233 des 256 notes montent relativement au neutre. Pour Qwen, seulement 101 montent. Une mesure éloge moins critique seule ne montre pas cette différence. Le [pari supplémentaire sur la référence](Placebo.md) échoue chez Qwen. Sur A et O, les baisses avec et sans introduction contextuelle valent +0,338 et +0,445 chez Tülu, −0,492 et −0,169 chez Qwen.

**Un résultat commun émerge pourtant.** L'écart moyen A moins O augmente sous éloge de 0,163 point chez Tülu et de 0,619 chez Qwen. Considérons une unique fonction croissante dont toutes les pentes sécantes sont comprises entre 0 et 1, avec résidu moyen nul dans chaque état. Pour chaque paire de notes, cette fonction ne peut produire un écart supérieur à la partie positive de l'écart neutre. Le dépassement de cette limite en moyenne est de **0,153 [0,098, 0,209]** et de **0,596 [0,344, 0,856]**. La forme simple de saturation commune est en difficulté dans les deux cas, malgré les g différents.

En restreignant après coup l'analyse aux paires dont les deux neutres sont entre 1,5 et 4,5, l'augmentation de l'écart subsiste, +0,199 sur 109 paires et +0,813 sur 96. Un autre contrôle apparie des textes différents à note neutre distante d'au plus 0,05. Les 75 couples Tülu et 69 couples Qwen donnent encore des écarts finaux de +0,213 et +0,436. Ces sélections descriptives ne démontrent pas un effet pur de la correction. [Borne et hypothèses](Tests.md) · [Sécantes](calculs/jf_secantes.csv) · [Restriction intérieure](calculs/jf_interieur.csv) · [Voisins](calculs/jf_voisins.csv)

## 5. L'espacement des notes peut-il retourner le verdict ?

On peut vérifier une infinité de barèmes à partir de 35 coefficients. Pour chaque barème commun croissant et non constant, les notes sont des combinaisons des quatre probabilités de dépasser chaque seuil. Le changement de g devient le rapport de deux polynômes homogènes de degré quatre. La positivité des coefficients du dénominateur donne un encadrement du rapport par ceux des coefficients homologues. [Preuve et contrôles](Baremes.md)

- Sur les données Tülu, la baisse est d'au moins 0,761 dans la première expérience, 0,448 sur A avec S dans JFLEG et 0,401 sur A avec O. La borne concerne les valeurs observées à température 1. Elle ne certifie ni la valeur finale de g ni sa stabilité dans une population future.
- Chez Qwen, la baisse de −0,320 avec les chiffres équidistants devient **+0,209** [0,107, 0,323] quand les notes 1 à 3 valent 1 et les notes 4 et 5 valent 5. Un barème qui conserve l'ordre suffit à renverser le sens du changement. Les barèmes à égalités peuvent être approchés par des barèmes strictement croissants par continuité.

Les températures et le mode sont des opérations distinctes. Sur Tülu, la baisse subsiste au mode, mais g mixte remonte à +0,353. [Lectures](calculs/jf_lectures.csv) · [Certificats](calculs/ordinal_certificat.csv)

## 6. Ce que l'on sait prédire sur des textes écartés

Les prédicteurs utilisent les 256 notes dev par bras, puis sont évalués sur les 256 textes test sans réajustement. Les groupes d'une même source restent ensemble. La courbe commune par morceaux est sélectionnée sur dev dans les deux cas. Les chiffres ci-dessous sont des pertes quadratiques moyennes, en points carrés. Une valeur faible est préférable.

| Prédicteur de la note sous éloge | Tülu | Qwen |
|---|---:|---:|
| Droite à point fixe admissible | 0,1460 | 1,0691 |
| Droite libre puis bornage de la prédiction | 0,0970 | 1,0319 |
| Courbe commune choisie sur dev | 0,0925 | 0,8742 |
| Quatre droites selon l'état du texte | 0,0848 | 0,9644 |
| Régression sur les probabilités neutres | 0,0837 | 0,7862 |

Le surcoût de la contrainte par rapport à la courbe est de 0,0535 [0,0340, 0,0735] et de 0,1949 [0,0417, 0,3473]. En revanche, la version ambitieuse d'un avantage prédictif commun de l'étiquette d'état échoue. La différence en faveur des quatre droites vaut +0,0077 [−0,0088, 0,0259] et −0,0902 [−0,2777, 0,0954]. La forme des probabilités neutres apporte une piste plus utile que la seule moyenne, avec un gain ponctuel voisin de 10 % dans les deux systèmes. Seul l'intervalle Qwen exclut zéro pour cette comparaison. Ces intervalles conditionnent sur la calibration dev et ne corrigent pas toute la recherche exploratoire.

Un changement uniforme de préférence des chiffres ne suffit pas non plus. Le modèle à un paramètre prédit mal l'écart de hausse entre A et O sur test. Son erreur de contraste, observé moins prédit, est de +0,257 [0,166, 0,351] et +0,505 [0,167, 0,846]. Quatre biais libres par chiffre rapprochent Qwen des observations sur ce contraste, mais laissent +0,194 [0,115, 0,274] chez Tülu. L'augmentation différentielle de la probabilité du 5 représente +0,097 des +0,144 point observés sur Tülu et +0,287 des +0,597 sur Qwen. L'écart se manifeste jusque dans le rapport de probabilités entre 5 et 4. Il reste à expliquer comment le contenu module cette transformation.

[Méthodes](Alternatives.md) · [Pertes par modèle et bras](calculs/jf_risque.csv) · [Pression commune](calculs/jf_bascule.csv) · [Chiffres](Chiffres.md)

## 7. Ce que cela change dans la loi initiale

Sur Llama-3.1-8B-Instruct, la loi de la campagne initiale prédit toujours le déplacement des verdicts libres cotés par un juge sur R4, avec R² de 0,683 sous critique et de 0,579 sous éloge. Mélanger les deux banques à parts égales sous éloge donne g = 0,634, entre 0,678 et 0,617. Leur différence de moyennes ne pèse que 3,2 % de la variance neutre. [Retour aux données originales et correction du bruit](Origine.md)

**Formulation soutenable pour un manuscrit.** Pour une population de textes, une consigne, un modèle et une lecture définis, la pente décrit la variation linéaire du déplacement avec la note initiale. Un point fixe sur l'échelle exige en plus des moments compatibles et un test de transport. Les écarts sous avis doivent être rapportés séparément. Deux modèles peuvent avoir des g proches de zéro pour des raisons différentes et réagir en sens opposé à une même recomposition du corpus.

**Limites.** La présence de complaisance après apprentissage supervisé est déjà documentée, notamment par [Yang et coll.](https://arxiv.org/abs/2611.10045). La comparaison de deux systèmes confond paramètres, tokenizer, gabarit et entraînement. Elle ne permet pas d'attribuer le phénomène au RLVR. Les phrases anglaises filtrées ne représentent pas tous les textes, et des dépendances entre auteurs pourraient réduire la précision annoncée. L'inclusion éventuelle de JFLEG dans les corpus d'entraînement est inconnue. Les deux systèmes voient les mêmes sources. Le plan GitHub n'est pas un préenregistrement indépendant. Les tests de borne, de barème et de plancher ont été élaborés à des étapes différentes après examen d'une partie des données. Les résultats restent à soumettre à une contre-lecture et à une réplication externe. [Protocole suivant, littérature et réfutations](Suite-G.md)
