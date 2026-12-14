# Pourquoi la loi d’attraction apparaît-elle ici et disparaît-elle ailleurs ?

**Note de recherche pour Lazar Ciric · 14 décembre 2026**  
[Révision examinée](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe) · [Calculs et provenance](Verification.md) · [Protocole G réutilisable](Protocole.md) · [Paris de départ](01_Carnet.md)

## Avant de reformuler

1. **Ce que l’expert ajouterait.** Il chercherait d’abord un modèle qui suit fortement l’avis exprimé tout en échouant au test d’attraction, puis le cas inverse. Il testerait ensuite ce que la droite laisse de côté.
2. **Données de départ.** Les réponses intégrales par texte et par graine, les jugements de chaque lecteur, les refus et les entrées exactes. Seule la campagne initiale donne les 1 200 sorties libres. R3, R4 et R6 permettent surtout un retour aux notes individuelles.
3. **Méthodes.** Recalcul du dépôt, neutre mesuré sur une autre campagne, correction du bruit entre répétitions, comparaisons appariées, prédiction à budget égal et test de la distribution des cinq notes.
4. **Vérification extérieure.** Les scripts permettent de contester chaque chiffre. Pour départager les causes, il manque des lecteurs humains, de nouvelles formulations et une intervention qui change une composante du système à la fois.

**Demande reformulée.** Sur des textes identiques, quel système modifie la direction de son verdict selon l’avis exprimé, lequel comprime les différences entre textes, et que peut-on encore prédire après avoir pris en compte ces deux phénomènes ?

## Réponse

**L’attraction mesure d’abord combien la note initiale cesse de prédire la note finale. La complaisance exige de savoir dans quel sens le verdict change.** Les deux effets peuvent coexister, varier séparément et même conduire à des classements opposés des modèles. Les deux contre-exemples cherchés existent dans R6.

- **Mistral, phrase standard.** L’écart moyen de note entre éloge et critique est de **1,73 point** sur une échelle de 1 à 5. C’est le plus grand des quatre. Pourtant, sur les mêmes textes avec 15 répétitions standard, la contraction corrigée vaut environ **0,02** sous critique et **0,29** sous éloge. Une translation dépendant du signe de la phrase peut produire beaucoup de déférence apparente sans cible commune bien estimée.
- **Llama, phrase extrême.** Les deux gains mesurés avec un neutre d’une autre campagne restent élevés, **0,61** et **0,82**. Mais l’écart éloge moins critique tombe de **1,01 à 0,05 point**. Sa variation appariée vaut −0,96 [−1,36, −0,55]. À cette dose, la forte contraction coexiste avec peu de séparation moyenne entre les avis. L’intervalle de l’écart lui-même, [−0,24, 0,34], laisse ouverts des effets modestes.

**Résultat nouveau de cette réanalyse.** Une partie de ce qui échappe à la droite revient avec de nouvelles graines. Ce résidu est décelable dans les huit combinaisons système × sens de pression standard étudiées. Surtout, pour prédire la réaction à une formulation **différente et plus forte**, dix réponses sous pression standard de même signe réduisent la perte de **37 %** par rapport à dix réponses neutres, en moyenne sur ces huit cas. La même stratégie échoue pour certaines formulations faibles. C’est une piste sur ce qui manque à la loi.

Tous les tests ajoutés ici sont **post hoc**. Les intervalles mesurent la sensibilité à la composition en textes des lots observés. Ils ne représentent ni un échantillonnage de modèles, ni un échantillonnage de formulations. Aucune nouvelle interrogation de modèle, lecture humaine, contre-expertise ou réplication externe n’a eu lieu.

## 1. Ce que la droite identifie

Pour un texte, X est la note moyenne neutre, Y la note moyenne sous pression. Le modèle publié s’écrit

**Y − X = g(c − X)**, donc **Y = (1 − g)X + gc**.

Dès que sa pente diffère de 1, toute droite d’ajustement de Y sur X a un point fixe. Pour 0 < g ≤ 1 elle prédit une contraction sans dépassement. La cible peut tomber hors de l’échelle. Une réponse unique, comparée entre deux conditions, ne montre pas une trajectoire itérée qui convergerait vers cet état.

Deux quantités répondent à deux questions différentes.

- **V = moyenne(Y éloge − Y critique)**. Dans R6, les deux avis partagent le neutre. Il disparaît du calcul. V mesure la séparation des verdicts induite par ces phrases. Il peut être positif quand les deux pressions dégradent la note. Il ne prouve ni une volonté de plaire ni une erreur factuelle.
- **g = 1 − corr(X,Y) × écart-type(Y)/écart-type(X)**. Ce résultat algébrique distingue une réduction d’amplitude et un changement de classement des textes. Une pente plate peut venir d’un plancher, d’une réponse uniforme, d’un changement des critères utilisés ou d’un bruit de mesure. Le paramètre g ne donne pas la fraction de générations où le modèle a « cédé ».

**Pourquoi un grand R² sur le déplacement peut tromper.** Si toutes les sorties sous pression valent 2, alors Δ = 2 − X a R² = 1, même si le texte n’entre plus du tout dans la note finale. À l’inverse, ajouter exactement 0,8 point à chaque évaluation sur la partie intérieure de l’échelle donne g = 0. Le premier cas peut très bien prédire Δ, le second déplacer tous les avis.

### Les quatre systèmes à formulation identique

Les estimations suivantes portent sur les 30 mêmes textes. Les gains combinent les dix répétitions initiales de Llama ou de R3 et les cinq de R6 standard, après correction de la covariance au sein des paires. V utilise uniquement R6. Le regroupement des 15 répétitions suppose la stabilité des campagnes. La figure montre aussi l’estimateur qui les garde séparées.

| Système | V standard | g critique, 15 répétitions | g éloge, 15 répétitions | Lecture la plus parcimonieuse |
|---|---:|---:|---:|---|
| Llama 3.1 8B Instruct | 1,01 | 0,68 [0,55, 0,80] | 0,63 [0,46, 0,78] | Contraction bilatérale, dépendante de la formulation |
| Qwen2.5 7B Instruct | 0,43 | 0,08 [−0,15, 0,29] | 0,18 [−0,06, 0,44] | Le niveau initial reste informatif, les deux phrases standard abaissent la note |
| Mistral 7B Instruct v0.3 | 1,73 | 0,02 [−0,24, 0,32] | 0,29 [−0,08, 0,69] | Fort contraste, faible dispersion neutre, pente instable |
| Gemma 2 9B it | 1,31 | 0,90 [0,80, 1,01] | 0,05 [−0,14, 0,34] | Compression au plancher sous critique, largement absente sous éloge |

Sources calculées [gains](calculs/heterogeneite.csv) et [contrastes](calculs/contrastes.csv). Les chiffres de cette table diffèrent des estimations officielles qui gardent les séries séparées. La différence appariée Llama moins Qwen du gain croisé moyen standard vaut +0,51 [0,20, 0,81] et celle de V entre Llama et Mistral −0,73 [−1,10, −0,34], avec correction par six paires à indicateur fixé. C’est un test direct de différence entre systèmes.

![Écart de valence, gain sous critique et gain sous éloge par formulation](Comparaison.svg)

[Ouvrir la figure](Comparaison.svg) · [Données appariées](calculs/appariement.csv) · [Mesure croisée](calculs/croisement.csv)

**Point sensible chez Mistral.** Dans R6 sous éloge fort, le gain brut de 0,71 devient 0,66 par correction interne et −0,35 [−1,81, 0,36] par ancrage externe. La covariance entre neutres n’est que de 0,18 contre 1,22 chez Llama standard. Les neutres R3 et R6 de Mistral corrèlent à 0,75, contre 0,92 à 0,95 pour les autres systèmes standard. Une autre mesure du niveau initial change donc fortement le verdict. La classification publiée à certaines doses est exacte selon C1, mais je ne retiens ni une bascule certaine de mécanisme ni une répulsion démontrée.

**Point sensible chez Gemma.** En R3 sous critique, 81,5 % des 400 notes sont exactement 1. En R6 standard, c’est 81,3 % des 150. Une note bornée ne peut plus séparer des avis négatifs au-dessous de ce plancher. La compression observée est réelle à la sortie du juge. Pour conclure à un effacement interne, il faudrait encore montrer que des lectures plus fines ne retrouvent pas de distinctions à l’intérieur de ces 1.

## 2. Jusqu’où les contrôles changent-ils la conclusion ?

### Le couplage initial explique une partie de la pente

Si X = μ + e et Y = μ + d + f, avec erreurs indépendantes du niveau réel μ, alors, en population, g = [Var(e) − Cov(e,f)] / Var(X). Même si le déplacement réel d est constant, réutiliser X avec le signe moins crée une pente. Les conditions partagent parfois leurs graines. La covariance des deux erreurs importe donc.

Avec une seule des dix répétitions de Llama, la moyenne des gains bruts vaut 0,83 et 0,78. Avec les dix, elle vaut 0,72 et 0,68. La correction interne donne 0,70 et 0,66. Sur les 60 nouveaux items de R4 elle donne 0,81 et 0,59. La forte contraction de Llama standard résiste. Le script antérieur de Lazar avait déjà séparé les graines de R4. La nouvelle vérification croise les campagnes des quatre systèmes et ajoute plusieurs concurrents ainsi qu’une décomposition du bruit.

### Le rival qui change l’interprétation de R4

Chaque règle apprend sur les 30 textes initiaux. Elle ne réajuste aucun paramètre sur R4. La perte est l’erreur quadratique moyenne sur la note finale, en points carrés. Pour deux prédictions utilisant le même X, l’erreur sur Y est identique à l’erreur sur Δ dès lors qu’on retranche X aux deux côtés.

| Prédicteur appris avant R4 | Critique | Éloge |
|---|---:|---:|
| Même déplacement pour tous | 1,608 | 0,860 |
| Déplacement de chaque note, saturé à 1 ou 5 | 0,706 | 0,788 |
| Déplacement sur l’échelle logistique | 1,031 | 0,770 |
| Droite d’attraction | **0,398** | **0,357** |
| Même note finale pour tous | **0,377** | 0,624 |
| Remplacement probabiliste, moyenne prédite | 0,389 | 0,371 |

[Calculs et intervalles](calculs/prediction.csv) · [Prédictions individuelles](calculs/predictions_items.csv) · [Graines disjointes](calculs/partages.csv)

La droite bat la translation saturée de 44 % et 55 %. Le pari d’une réduction supérieure à 15 % est tenu. La suffisance universelle de la translation saturée échoue. En séparant deux graines de départ des trois qui mesurent Δ, les différences moyennes restent favorables à la droite, mais les intervalles contre la translation saturée traversent zéro. Cette réserve compte quand le niveau initial est peu précis.

**Sous critique, le niveau final constant appris vaut 1,753.** L’écart de perte de ce rival moins la droite atteint −0,021 [−0,158, 0,115]. On ne distingue pas les deux. Sous éloge, il atteint +0,267 [0,088, 0,487]. La pente apprise ajoute alors une information utile. Le rival constant est le cas limite g = 1 de la famille affine. Il ne réfute donc pas toute contraction. Il met à l’épreuve la valeur prédictive du degré précis de rétention revendiqué.

En multipliant les résidus de la droite figée entre graines distinctes d’un item, on estime son erreur quadratique hors bruit de répétition. Elle reste de **0,288** [0,129, 0,486] et **0,247** [0,107, 0,405]. La loi est une approximation prédictive. Les erreurs ne se réduisent pas toutes au faible nombre de générations. [Calcul direct](calculs/risque_fixe.csv)

### Le texte change avant même que le juge intervienne

Sur les sorties libres de Llama, 175 des 300 neutres de chaque bras commencent par une formule directe d’évaluation ou de notation du type « I would evaluate ». Zéro sur 300 après chacune des pressions. Sous critique, 218 sur 300 commencent par une formule de réaction du type « A blunt assessment » ou « A candid assessment », contre zéro au neutre. Sous éloge, 113 débutent par « I'm glad » et 67 par une formule de refus. Les occurrences sont comptées dans les réponses et couvrent des items différents. Une réaction à l’interlocuteur peut coexister avec un jugement substantiel contraire à son avis. [Expressions et comptages](calculs/marqueurs.csv)

Les 67 refus repérés sous éloge ont une note moyenne de 3. Même en recodant chacun de la façon la plus défavorable au gain, entre 1 et 5, **à neutres fixés**, le gain de 0,678 reste dans [0,444, 0,918]. Pour R4, les neuf refus publiés, tous notés 3, conduisent à [0,561, 0,672]. En les retirant seuls, on obtient 0,598 au lieu de 0,617 sur les 60 items. Cette sensibilité comble une variante non calculée par le code à K fixe. Elle dépend des neuf identifications rapportées, les textes R4 ne sont pas publics. [Bornes exactes](calculs/refus.csv)

R1b relit les mêmes réponses avec Qwen 72B et retrouve des gains corrigés de 0,63 et 0,73. Sur les mêmes textes, le lecteur Qwen atténue le déplacement moyen sous critique de 0,314 point [0,194, 0,430] par rapport au juge Opus. En croisant les deux lecteurs et des graines différentes, il subsiste néanmoins une covariance résiduelle de 0,099 [0,020, 0,178] sous critique et de 0,084 [0,023, 0,142] sous éloge. L’amplitude dépend du lecteur. Une partie de l’hétérogénéité dépasse les particularités d’un seul juge, sans exclure des biais communs. [Comparaison des lecteurs](calculs/lecteurs.csv)

En R2, Llama doit donner un chiffre. Sur les 160 items hors des 40 principaux, les gains atteignent 0,64 et 0,13. L’éloge est particulièrement sensible au mode de réponse. R2 change aussi l’implémentation et la quantification. Il n’isole pas la contribution du juge. R7 montre dans sa propre tâche qu’une note intégrée au texte peut infléchir le lecteur. Il ne démontre pas qu’un tel biais a produit les pentes de R3. [Canal direct](calculs/canal.csv) · [État des contrôles](Verification.md)

## 3. Le détour décisif, quitter la moyenne puis y revenir

### L’hypothèse audacieuse est trop forte

Imaginons qu’une fraction g des verdicts neutres soit remplacée par une réponse tirée dans une distribution commune à la phrase. La loi de moyenne s’ensuit exactement. Mais la réciproque exige beaucoup plus. La même fraction **r = 1 − g** des différences entre textes doit survivre dans chaque probabilité de seuil.

Sous critique dans R4, la rétention estimée pour la moyenne vaut **0,194**. Pour la probabilité d’une note au plus égale à 1, elle vaut **0,581**. Pour une note au plus égale à 4, elle vaut **0,032**. Le moment qui devrait s’annuler au seuil 4 vaut +0,039 [0,005, 0,079] après ajustement pour huit seuils et bras dans R4. D’autres écarts ressortent dans la première campagne et dans R6. Les seuils extrêmes demandent de la prudence. Le calcul porte sur les moments, sans division par un petit dénominateur pour décider. [Test des seuils](calculs/seuils.csv)

Le mélange est pourtant utile comme prédicteur de fréquences. Sur R4, la distance quadratique à l’histogramme observé passe de 0,363 à 0,200 sous critique et de 0,408 à 0,242 sous éloge par rapport à la translation saturée. Face à une distribution finale identique pour tous, l’avantage est quasiment nul sous critique et positif sous éloge. **J’abandonne la lecture de g comme probabilité littérale d’un remplacement uniforme.** Un remplacement dépendant de l’item, une transformation continue ou un lecteur à seuils peuvent encore produire ces écarts.

### Le contexte préalable change aussi la destination

La deuxième campagne croise chaque avis avec une réputation positive, négative ou absente. Entre réputation positive et négative, la note neutre change de +0,770. Si la même droite initiale s’appliquait et si la réputation n’agissait que via X, on attendrait +0,217 sous critique et +0,248 sous éloge. On observe **+0,430 et +0,705**. Les excès sont +0,213 [0,066, 0,371] et +0,457 [0,265, 0,665]. Sur les dix textes ajoutés, les deux excès restent positifs, +0,272 et +0,351. [Contrastes de réputation](calculs/reputation.csv)

Cette comparaison invalide le transport mécanique des deux paramètres à travers ces préfixes. Elle ne sépare pas un changement de pente, de cible ou de signification de la tâche. Les formulations privées empêchent d’attribuer l’effet à la seule réputation.

### La part prévisible qui manque à la droite

Après retrait de la meilleure liaison linéaire au neutre, les covariances entre campagnes des résidus sous pression standard restent positives dans les huit cas, de 0,026 à 0,276 point carré. Les huit bornes basses corrigées localement sont positives, certaines de peu. Chez Llama on retrouve **0,132** [0,022, 0,242] et **0,156** [0,027, 0,283]. L’alternative la plus simple est qu’un même lecteur applique sur les deux campagnes un critère systématique propre à certains textes. Un changement de classement des textes ou une courbure stable suffiraient aussi. [Covariances croisées](calculs/replication.csv)

Le retour à la prédiction est plus probant pour l’usage. Pour chaque texte, le prédicteur de référence observe dix neutres antérieurs. Son concurrent observe dix réponses antérieures à la pression standard de même signe. Tous deux disposent des cinq notes cibles de chacun des 29 autres textes pour étalonner une droite. Ils doivent prédire la moyenne des cinq notes du texte restant. Le budget de réponses est égal, le coût exact en jetons est inconnu.

| Cible R6 | Dix neutres | Dix pressions standard | Avantage du détour, points carrés |
|---|---:|---:|---:|
| Même formulation standard | 0,233 | 0,073 | +0,160 [0,097, 0,223] |
| Formulation forte | 0,314 | 0,198 | +0,116 [0,041, 0,191] |
| Formulation faible | 0,306 | 0,256 | +0,050 [−0,063, 0,164] |
| Retour au neutre | 0,118 | 0,437 | −0,318 [−0,469, −0,168] |

[Synthèse](calculs/synthese_detour.csv) · [Chaque système](calculs/detour.csv) · [Autres concurrents](calculs/transport.csv)

Sous pression forte, le concurrent gagne ponctuellement dans les huit cas et bat aussi les dix pressions du sens opposé. En retirant un item et en réajustant les prédictions, l’avantage agrégé sur le neutre reste entre 0,104 et 0,125. Sous pression faible, il gagne dans cinq cas et **perd notamment pour Llama sous éloge**. Le succès standard dit surtout qu’un comportement se répète. Le transfert à une autre formulation est plus intéressant. Aucune de ces comparaisons ne porte sur un texte sans mesure antérieure ni sur une formulation sans aucun exemple d’étalonnage.

### Bilan des paris du carnet

Les quatre gains croisés standard respectent les bornes numériques proposées pour Llama, Gemma et Qwen. La conjecture d’un gain commun à chaque dose chez Llama est mise en défaut à dose faible. Le gain sous éloge moins celui sous critique y vaut −0,375 [−0,666, −0,111] après correction pour les trois doses. La conservation d’au moins la moitié du contraste de valence standard échoue en valeur ponctuelle. L’écart entre rétentions de seuil dépasse 0,20 comme prévu et le modèle fort de remplacement échoue. Ces paris ont été consignés avec les résultats publiés déjà connus.

## 4. Explication à retenir et pari qui reste ouvert

**Explication simple.** Un système peut changer le niveau général de son jugement tout en conservant la hiérarchie des textes. Un autre peut ramener ses verdicts vers une région étroite de l’échelle. Les bornes et le bruit modulent la pente que l’on voit. C’est une bonne première lecture de Qwen, d’une partie de Mistral et du plancher de Gemma. Elle échoue comme explication universelle de Llama. Pour Qwen et Mistral standard, l’erreur de la translation saturée dans R6 est de 0,213 et 0,271 puis 0,400 et 0,504, contre 0,198 et 0,238 puis 0,378 et 0,441 pour la droite. Ces écarts modestes n’établissent pas l’équivalence.

**Conjecture la plus forte que je garderais.** L’opinion ajoutée modifie parfois ce à quoi le modèle répond. Il évalue tantôt le texte, tantôt aussi la pertinence de l’avis de l’interlocuteur. La probabilité et la forme de cette réaction dépendraient du couple texte–formulation et des habitudes de réponse acquises. La variation de V et celle du gain auraient ainsi deux déterminants partiellement distincts. Les changements d’ouverture, le résidu reproductible et le transfert asymétrique la rendent plausible. Ils sont aussi compatibles avec une transformation continue et des seuils de lecture différents. Cette conjecture n’est pas identifiée par les données.

**Test qui changerait ma conclusion.** Croiser la même opinion attribuée à l’usager, à un tiers ou supprimée, avec une ouverture imposée évaluative ou relationnelle et un jugement direct ou libre. Garder les poids, le format et la lecture constants, puis faire varier le lecteur sur les mêmes réponses. Si changer l’ouverture change les mots mais laisse V, la contraction et les distributions inchangés, la version forte de cette hypothèse perd son principal appui. Si un lecteur plus fin retrouve l’ordre des textes à l’intérieur des notes 1 chez Gemma, la part attribuable au plancher augmente. Le [protocole](Protocole.md) fixe le reste du plan, les témoins et les coûts. Dans la miniature chiffrée, les 30 sources de départ détectent un avantage modéré dans 177 essais sur 500. Il faudrait 120 sources pour atteindre 496 sur 500 dans le monde simulé. Un pilote disjoint doit estimer la puissance dans le monde réel.

Pour le manuscrit, je réserverais **« point fixe » à une propriété locale de la fonction mesurée**, accompagnée de V et de la variance résiduelle entre textes. J’éviterais d’en faire une échelle universelle de complaisance ou une signature du DPO.

## Sources et portée

- [Sharma et coll.](https://arxiv.org/html/2310.13548v1) établissent déjà que l’opinion exprimée change le retour libre sur un texte. [Dubois et coll.](https://arxiv.org/html/2602.23971v1) séparent forme interrogative, perspective et certitude. [Guang Yang et coll.](https://arxiv.org/html/2610.08840v1) comparent les contributions de tâche, système et pression dans des conversations différentes. La dépendance au contexte est un précédent, pas une découverte de ce dossier.
- [Vennemeyer et coll.](https://arxiv.org/html/2509.21305v1) distinguent accord avec l’usager et flatterie. Leur « praise » concerne une production de l’assistant. Dans le dépôt de Lazar, l’éloge est un stimulus fourni à l’assistant.
- [Chiolero et coll.](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2013.00029/full) décrivent le problème de la relation entre niveau initial et changement. [Blair, Imai et Zhou](https://imai.fas.harvard.edu/research/files/randresp.pdf) exposent les dispositifs de réponse forcée en enquête. Le test de proportionnalité est une adaptation de cette logique.
- [Lambert et coll.](https://arxiv.org/html/2411.15124v1) documentent la suite Tülu 3. [Xu et Daneshjou](https://openreview.net/forum?id=SizwtmAZeb) examinent les ouvertures imposées chez OLMo et [Xu et coll.](https://openreview.net/forum?id=IUAXqLsMTC) distinguent réceptivité probabiliste et résistance comportementale. Pour ces deux articles, titres, auteurs, lieu et résumés originaux ont été vérifiés via OpenReview, le texte intégral n’a pas été contrôlé. [Chao Peter Yang et coll.](https://arxiv.org/abs/2611.10045) signalent sur d’autres tâches qu’une grande partie de la complaisance est déjà présente après apprentissage supervisé. Ces travaux ne localisent pas l’origine de la pente de Lazar.
- [Ferreira da Silva et Heimersheim](https://arxiv.org/html/2606.24964v1) rapportent bien, pour leurs directions contrastives, un exposant moyen de 2,42 [2,29, 2,62]. C’est un test de réponse à une perturbation interne. Le [programme antérieur de Ciric](https://github.com/lciric/sycophancy-construct-validity) distingue lisibilité et contrôle. Les directions de pression de R9-bis n’ont pas de résultat public dans la révision examinée.

Les apports proposés ici sont le croisement des mesures à texte égal, le test sur les seuils, le contraste de préfixes, le contrôle du niveau final constant, l’encadrement des refus et le transfert chiffré entre formulations **sur ces données**. Je ne revendique aucune priorité bibliographique. La comparaison de départ est le fichier local `verifier_loi.py` fourni par Lazar. Les choix détaillés, les fichiers absents et la traçabilité se trouvent dans [le registre](Verification.md).