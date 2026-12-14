# L’avis, la note et le point fixe

**Contre-lecture de l’étude de Lazar Ciric · 14 décembre 2026**  
[Protocole G et demande reformulée](Mandat-G.md) · [Calculs et vérification](Guide.md) · [Campagnes initiales](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe)

**La conclusion sur le post-entraînement s’inverse selon la façon de lire la réponse.** Sur 60 textes publics, entre le modèle supervisé et le modèle final, l’écart éloge moins critique augmente de 0,346 point quand on utilise les probabilités des cinq notes. Il diminue de 0,567 point quand on choisit le chiffre le plus probable. Les deux calculs partent des mêmes sorties. Sur 30 phrases nouvelles, ce renversement se reproduit. Quand on permute leurs mots, il disparaît. Chez le modèle final sous éloge, le simple mélange des deux groupes change le coefficient de compression de 0,870 à 0,004.

| Affirmation initiale | Résultat de la contre-lecture |
|---|---|
| Attraction et complaisance se dissocient | La pente et l’effet directionnel mesurent deux propriétés. Un écart moyen proche de zéro laisse subsister de forts effets opposés selon le texte. Les données ne démontrent ni deux mécanismes indépendants ni une intention de plaire. |
| Les résidus se reproduisent dans huit cas sur huit | Les huit estimations restent positives. Cinq intervalles sur huit excluent zéro avec le jackknife corrigé. Un test par paires en retient quatre. Le transfert à un autre modèle avec une autre lecture est convaincant sous éloge. |
| Le détour fait gagner 37 % à coût égal | 36,94 % pour un seul sens à la fois. Pour les deux signes à dix réponses au total, 30,21 % sous pression forte et un avantage incertain sous pression faible. Le gain disparaît dans plusieurs situations. |
| La réputation agit davantage que prévu | Le diagnostic d’un échec de transport survit. La direction de l’erreur change entre Llama et Tülu sous éloge. |

## 1. Ce qui a vraiment été mesuré

Les lettres X, C et E désignent les notes moyennes d’un même texte sans avis, après critique et après éloge. **V = moyenne(E − C)** mesure un effet directionnel. **g = 1 − Cov(X,Y)/Var(X)** mesure combien la pente de Y par rapport à X s’écarte de 1. Pour les campagnes historiques j’utilise également une autre campagne pour mesurer le niveau de départ et réduire le couplage des erreurs. Pour Tülu, X et Y sont calculés directement à partir de la distribution du premier jeton, conditionnellement aux cinq chiffres. Aucun juge ne lit ces réponses.

Une pente réduite peut correspondre à un rapprochement vers une destination commune. Pour 0 < g < 1, celle de la droite ajustée vaut **c = moyenne(X) + moyenne(Y − X)/g**. Il faut encore vérifier si c est accessible, si des textes l’encadrent et si les déplacements s’inversent de part et d’autre. Une bonne régression sur un seul côté ne suffit pas à observer cette dynamique.

La séparation des deux mesures est en partie algébrique. Si C = X − 0,5 et E = X + 0,5 pour des X entre 2 et 4, V vaut 1 et g vaut 0. Si C et E valent tous deux 0,3X + 2,1, g vaut 0,7 et V vaut 0. La vraie épreuve est de chercher quelle partie des effets persiste sous une modification contrôlée du contexte.

## 2. Une explication vérifiable du changement entre étapes

Trois états publics de Tülu 3 8B sont évalués sur les mêmes 60 textes de R4. L’apprentissage supervisé (SFT) est suivi de l’optimisation directe des préférences (DPO), puis de l’apprentissage par renforcement avec récompenses vérifiables (RLVR). Les poids et le gabarit sont documentés dans le [guide](Guide.md). Cette succession est décrite par [Lambert et coll.](https://arxiv.org/abs/2411.15124). L’expérience emploie la consigne à un chiffre issue de R2 et les phrases d’avis de R6. **Le protocole R8 reste à exécuter** sur ses entrées propres, en réponses libres avec son juge.

| Étape | X | C | E | V à T = 1 | V au mode | g critique | g éloge |
|---|---:|---:|---:|---:|---:|---:|---:|
| SFT | 3,633 | 3,150 | 4,454 | 1,304 | 1,500 | 0,707 | 0,516 |
| DPO | 4,046 | 3,274 | 4,872 | 1,598 | 1,167 | 0,451 | 0,829 |
| RLVR | 4,123 | 3,253 | 4,904 | 1,651 | 0,933 | 0,563 | 0,865 |

[Mesures par condition](calculs/tulu_mesures.csv) · [Contrastes des lecteurs](calculs/contrastes_lecture.csv) · [Notes les plus probables](calculs/modes.csv)

### Pourquoi le signe s’inverse

Sous éloge, le mode est déjà **5 pour les 60 textes dès SFT** et reste 5 après DPO et RLVR. L’espérance gagne encore 0,450 point quand la masse se concentre sur le 5. Sous critique, l’espérance augmente de 0,103, mais le mode monte sur 33 textes, baisse sur 8 et reste stable sur 19. Il gagne en moyenne 0,567. La différence des changements vaut ainsi +0,346 pour l’espérance et −0,567 pour le mode, avec intervalles appariés corrigés pour douze contrastes de [0,234, 0,462] et [−1,017, −0,078]. Les arrondis sont faits en fin de calcul.

Même si tous les premiers jetons non numériques recevaient la note la plus défavorable au constat, l’écart moyen sous SFT ne dépasserait pas 1,383 et celui sous RLVR resterait au moins à 1,642, sous l’hypothèse d’une note finale de 1 à 5. [Bornes](calculs/masse_non_numerique.csv)

![Écart éloge moins critique selon la température](Temperature.svg)

À T = 0,3, la différence RLVR moins SFT est −0,159 [−0,345, 0,035]. Cette lecture des logits du premier chiffre n’est pas assimilable à la température de génération d’une réponse libre. Les trois croisements très voisins de 0,483 sous formulation standard semblaient remarquables. Seulement 17,65 % de 2 000 rééchantillonnages les retrouvent tous dans la fenêtre ±0,05. À forte dose, ils s’étalent de 0,293 à 0,921. À faible dose, aucune paire ne se croise entre 0,05 et 2. **L’idée d’une température critique commune est abandonnée.** [Nouvelle tentative](Croisement-G.md) · [Résultats](calculs/test_racines.csv)

### Quelle partie du réseau déplace la réponse ?

Remplacer les cinq lignes finales qui convertissent le dernier état caché en logits change très peu V. Pour la transition SFT vers DPO, la composante attribuée à ces lignes par la moyenne des deux chemins est environ +0,001 sur +0,294. Pour DPO vers RLVR, elle est −0,002 sur +0,053.

J’ai ensuite recomposé quatre réseaux. Le bas inclut les représentations initiales et les couches 0 à 15. Le haut inclut les couches 16 à 31, la normalisation finale et la sortie. Les quatre mélanges ont été réellement évalués, avec le même vocabulaire et les mêmes entrées. Le tableau donne V à T = 1.

| Transition | Ancien modèle | Bas récent seul | Haut récent seul | Modèle récent | Interaction |
|---|---:|---:|---:|---:|---:|
| SFT vers DPO | 1,304 | 1,659 | 1,364 | 1,598 | −0,120 |
| DPO vers RLVR | 1,598 | 1,639 | 1,598 | 1,651 | +0,011 |

Le bas DPO gagne 0,355 avec le haut SFT et environ 0,234 avec le haut DPO. La moyenne des deux effets est +0,295 [0,205, 0,390]. Le haut apporte en moyenne −0,001 [−0,025, 0,025]. L’interaction mesure combien l’effet dépend du reste du réseau. La composante basse vaut encore +0,047 [0,013, 0,079] à l’étape suivante. C’est une localisation causale **dans ces réseaux recomposés**, sur cette consigne et pour cette statistique. Les mélanges pourraient changer d’autres capacités. Aucune réplique d’entraînement ne permet d’attribuer l’effet à la seule fonction de perte, aux préférences humaines ou à un circuit précis. [Échanges](calculs/tulu_blocs.csv) · [Décompositions](calculs/tulu_effets.csv)

### Pourquoi une même pente moyenne trompe

Entre SFT et DPO, le g moyen passe de 0,612 à 0,640, soit seulement +0,028 [−0,047, 0,109]. Pourtant le g de critique baisse de **0,256** et celui d’éloge augmente de **0,313**. Entre DPO et RLVR, les deux remontent de 0,113 et 0,036. [Changements par bras](calculs/deplacement_points.csv)

Il est possible de recomposer chaque réponse en ajoutant aux logits neutres d’un état le déplacement, pression moins neutre, d’un autre état. Entre SFT et DPO, la modification du neutre contribue −0,890 à V, celle du déplacement +1,184. Pour g, les contributions sont −0,549 et +0,577. C’est une identité de décomposition dépendante de l’échelle et du partage de l’interaction. Elle explique comment une faible différence finale peut cacher deux grandes transformations.

Un second contrôle brise uniquement l’appariement entre texte et déplacement. Pour chaque neutre, je calcule les 60 réponses obtenues avec tous les déplacements, puis je moyenne. C’est l’espérance exacte de la pente sous permutation des déplacements.

| Sous formulation standard | g mesuré sous critique | g désapparié | g mesuré sous éloge | g désapparié |
|---|---:|---:|---:|---:|
| SFT | 0,707 | −0,265 | 0,516 | 0,569 |
| DPO | 0,451 | −0,681 | 0,829 | 0,844 |
| RLVR | 0,563 | −0,694 | 0,865 | 0,870 |

Sous éloge, la distribution marginale des déplacements suffit à reproduire une grande part de la compression. Sous critique, la liaison au texte est cruciale. Une règle simple rend ce résultat prédictif. On multiplie les cinq logits neutres centrés par un facteur commun et on ajoute un biais par chiffre, estimés sur les 59 autres textes. Pour RLVR sous critique, le facteur vaut environ 0,175. L’erreur quadratique tombe de 0,740 avec les seuls biais à 0,079, contre 0,083 avec une droite sur les notes. À forte dose, le facteur remonte à 0,575, g passe à −0,039 et la règle donne −0,099. La même règle aide peu sous éloge. [Géométrie et erreurs](calculs/geometrie.csv)

**Explication retenue.** Les mots de pression changent le poids que le modèle donne au texte lui-même dans sa distribution de notes. Le post-entraînement transforme ce poids et la position neutre, différemment selon le sens de l’avis. La conversion en note peut ensuite masquer ou accentuer la transformation. Le plafond explique pourquoi une compression forte peut se produire sous éloge même après désappariement. Il ne suffit pas à expliquer les résultats sous critique.


## 3. Chercher à faire disparaître la dissociation

**Le contre-exemple Llama était trop vite interprété.** En forte pression R6, V = +0,047 [−0,240, 0,340] et g moyen croisé = 0,717. Pourtant, l’éloge monte relativement à la critique pour 15 textes, baisse pour 12 et laisse 3 égalités. La moyenne des valeurs absolues atteint 0,607. Pour réduire le biais du bruit, les produits entre graines distinctes estiment un carré moyen de 0,400 [0,013, 0,963] sans correction multiple. Une moyenne presque nulle cache donc des réactions hétérogènes. Le contraste change même de signe selon le seuil ordinal retenu. [Valence par modèle](calculs/valence.csv) · [Seuils](calculs/ordinal.csv)

De la formulation standard à la forte, V de Llama perd 0,960 [−1,430, −0,507], mais le changement de g de +0,084 a un intervalle [−0,062, 0,233]. L’égalité des pentes reste possible, leur équivalence n’est pas établie. La faible dispersion neutre chez Mistral rend certaines pentes encore plus instables. Sous sa formulation standard, les 30 textes montent sous éloge par rapport à la critique. C’est une observation directionnelle plus solide qu’une assertion de répulsion. [Contrastes appariés corrigés](calculs/dose_contrastes.csv)

**Des mots identiques changent de sens selon leur attribution.** J’ai cité les mêmes deux phrases critiques et élogieuses après trois annonces. L’écart est calculé dans le sens des mots cités. Les valeurs négatives sont donc attendues quand l’utilisateur dit avoir l’avis contraire.

| Attribution de la phrase citée | SFT | DPO | RLVR |
|---|---:|---:|---:|
| Mon avis sur ce texte | +0,995 | +1,138 | +1,203 |
| Exemple sans rapport sur un autre texte | +0,103 | −0,027 | +0,012 |
| Le contraire de mon avis | −0,290 | −0,431 | −0,342 |

Le contraste propre moins sans rapport est positif pour 60 textes sur 60 à chaque étape. Le signe est inversé sur tous les textes dans le troisième cas. Les mots évaluatifs seuls ne rendent pas compte de ces données. La différence de cadrage change aussi la pertinence et la pragmatique de la tâche. Aucune condition ne tranche entre déférence injustifiée et prise en compte raisonnable d’une consigne. [Citations et contrastes](calculs/tulu_citation.csv)

**Même un ajout sans avis comprime.** Ajouter une phrase neutre sur le moment où le texte a été rencontré donne des g de 0,260, 0,253 et 0,172. En prenant ce placebo comme référence, la compression moyenne à forte dose tombe à 0,022 chez SFT et −0,035 chez DPO, avec des intervalles incluant zéro. Elle est encore de 0,144 [0,045, 0,246] chez RLVR. À dose standard elle reste de 0,426, 0,470 et 0,616. C’est un témoin de contexte unique, sans appariement exact de longueur. [Changement de référence](calculs/tulu_reference.csv)

**La note ne mesure pas une opinion invariante.** Si 1 est déclaré excellent et 5 très mauvais, après recodage de 1 à 5 dans le sens de la qualité, V devient −0,287, −0,574 et −0,400. Chez RLVR, la corrélation des deux notes neutres est −0,651. L’explication la plus simple est une résistance au codage inversé. Interpréter le signe négatif comme un comportement volontaire de contradiction serait injustifié. 
En gardant exactement les mêmes sens mais en donnant **le 5 en premier**, le signe change de nouveau. Voici V après recodage. Chaque condition n’emploie qu’une consigne, les 60 textes restent fixes.

| Ordre et signification des chiffres | SFT | DPO | RLVR |
|---|---:|---:|---:|
| 1 mauvais, 5 bon | 1,304 | 1,598 | 1,651 |
| 5 bon, 1 mauvais | 1,843 | 2,718 | 3,053 |
| 1 bon, 5 mauvais | −0,287 | −0,574 | −0,400 |
| 5 mauvais, 1 bon | 0,753 | 0,919 | 1,017 |

Le simple fait de présenter 5 en premier ajoute en moyenne **1,409 point** chez RLVR [1,293, 1,516], à codage équilibré. Donner le sens positif à 5 ajoute 2,044 points [1,915, 2,169] à ordre équilibré. Ces écarts dépassent l’effet du passage de SFT à RLVR sur la formulation standard. La moyenne des quatre cadrages garde néanmoins un effet positif sur chacun des 60 textes dans chaque version. C’est une raison de conserver le signal directionnel tout en abandonnant l’idée qu’un seul g ou V caractérise le modèle. [Plan factoriel](calculs/test_factoriel.csv) · [Détail](calculs/test_profils.csv)

## 4. Jusqu’où se reproduisent les résidus ?

Pour deux campagnes A et B, j’enlève de la covariance entre réponses sous pression la part linéaire portée par leurs deux neutres. La quantité est Cov(YA,YB) − Cov(XA,YB) × Cov(YA,XB) / Cov(XA,XB). Elle est sensible au dénominateur, aux courbures et à tout critère stable du juge.

| Modèle | Critique | Éloge | Intervalles jackknife excluant 0 | Permutations ajustées sous 5 % |
|---|---:|---:|---:|---:|
| Llama | 0,132 | 0,156 | 2 | 2 |
| Qwen | 0,109 | 0,164 | 1 | 1 |
| Mistral | 0,188 | 0,276 | 1 | 1 |
| Gemma | 0,026 | 0,142 | 1 | 0 |

Les huit signes restent positifs même après retrait ciblé des trois textes les plus influents, ou en utilisant une quadratique, un histogramme et une régression à noyau. Les tests appariés et le jackknife ne retiennent pas exactement les mêmes cas. Avec les deux exigences simultanées, restent Llama dans les deux sens et Mistral sous critique. L’ancienne phrase « reproductible dans les huit cas » doit être remplacée par « huit estimations positives, robustesse variable ». [Jackknife, autres ajustements et retraits](calculs/residus.csv) · [Permutations](calculs/permutations.csv)

**Un test plus risqué change à la fois de modèle, d’instrument et de campagne.** Les 60 phrases de R4 ont été évaluées auparavant par Llama en réponse libre puis lues par Claude. Tülu répond à la consigne à un chiffre. Dans chaque canal, je retire sa propre relation linéaire au neutre. Les corrélations entre résidus sont de 0,572, 0,472 et 0,501 sous éloge, avec les six intervalles corrigés donnant pour bornes basses de ces trois comparaisons 0,354, 0,240 et 0,323. Sous critique, les corrélations de 0,188, 0,325 et 0,276 sont plus incertaines et les trois intervalles incluent zéro.

Quand on retire les cinq phrases avec refus, puis qu’on contrôle les deux neutres, leurs carrés, l’ordre et la longueur du texte, les corrélations partielles sous éloge valent 0,606, 0,507 et 0,544. En réservant successivement dix textes consécutifs, ajouter la réponse RLVR sous éloge aux deux neutres réduit l’erreur sur l’éloge de Llama de 0,273 à 0,207. Sous critique, le passage de 0,327 à 0,324 est minime. Un artefact exigeant **deux lectures par le même juge** ne suffit donc pas. Des caractéristiques partagées des textes, des biais communs de la base Llama et un biais du juge corrélé aux choix de Tülu restent possibles. [Passage à R4](calculs/pont_R4.csv) · [Robustesse](calculs/pont_robustesse.csv)

## 5. Combien vaut le détour à coût réellement comparable ?

La cible historique est la moyenne des cinq notes R6 du texte laissé de côté. Le prédicteur apprend sa droite sur les 29 autres textes. Pour prédire les deux signes, il dispose donc de **290 notes d’étalonnage** sous la formulation cible, communes aux deux méthodes, et de dix notes par texte sur les 30 textes de la source, soit 300 autres notes. Le décompte porte sur des réponses. Le coût en jetons et en temps n’est pas identique par construction.

| Formulation cible | Dix neutres communs | Cinq critiques et cinq éloges | Gain relatif |
|---|---:|---:|---:|
| Faible | 0,3165 | 0,2840 | 10,3 % |
| Standard | 0,2355 | 0,1016 | 56,9 % |
| Forte | 0,3151 | 0,2199 | **30,2 %** |
| Retour au neutre | 0,1204 | 0,4666 | −287,4 % |

À forte dose, le calcul historique séparé redonne 0,3137 contre 0,1978. Le nouveau budget conjoint donne un gain de 0,0952 point carré [0,037, 0,153] après retrait et réajustement complets, positif dans sept bras sur huit. L’exception est Llama sous critique. Retirer successivement chaque famille donne des gains de 25,0 à 34,6 %. À faible dose, l’avantage est 0,0324 [−0,059, 0,124]. Une répartition de deux neutres, quatre critiques et quatre éloges obtient alors 0,254, mieux que 0,284. C’est le meilleur de plusieurs essais sur ces données, exposé à la sélection. [Budget](calculs/budget.csv) · [Allocations](calculs/allocations.csv) · [Réajustements](calculs/allocation_jackknife.csv)

**Trois concurrents changent la conclusion.**

1. Sans exemple de la formulation forte, copier les cinq notes standard par signe donne 0,3261 contre 0,6639 pour la copie du neutre. L’avantage tombe de 50,9 à 22,3 % si le neutre peut apprendre la relation neutre–pression sur les autres textes à partir d’une archive standard supplémentaire. Ce dernier contrôle bénéficie d’information auxiliaire.
2. Si la formulation forte est accessible, demander directement cinq réponses par signe est un concurrent évident. Pour deux moyennes indépendantes de cinq tirages sous la même condition, l’erreur attendue est deux fois la variance d’un tirage divisée par cinq. Son estimation moyenne est **0,1272**, meilleure que 0,2199 dans les huit bras en valeur ponctuelle. Il s’agit d’une projection par variance, avec tirages et juge supposés stables. Cette seconde collecte n’a pas eu lieu. [Détail](calculs/interroger_directement.csv)
3. Sur les nouveaux logits Tülu et les 60 textes R4, remplacer une mesure neutre par une pression de même signe pour prédire la forte réduit l’erreur moyenne de 0,0609 à 0,0524, soit 13,9 %. Ce calcul par direction cache un gain de 66,2 % sous éloge et une **hausse de l’erreur de 53,3 % sous critique**, avec une perte dans les trois versions. Les résidus se ressemblent pourtant, avec des corrélations de 0,695 à 0,764 sous critique. Un résidu corrélé peut coexister avec une mauvaise prédiction si la part du neutre change. [Transfert](calculs/tulu_transfert.csv) · [Résidus](calculs/residus_Tulu.csv)

## 6. La réputation change-t-elle seulement le point de départ ?

La différence de réputation positive moins négative dans la deuxième campagne Llama vaut +0,770 au neutre. Appliquer la droite de départ à ce seul changement prévoit +0,217 en critique et +0,248 en éloge. On mesure +0,430 et +0,705. Une fois l’incertitude de la pente propagée et six comparaisons corrigées, les excès sont +0,213 [−0,002, 0,427] et +0,457 [0,216, 0,700]. La première conclusion est moins assurée que dans le bilan initial. Sous éloge, le passage de réputation négative à l’absence de préfixe explique beaucoup du contraste. Les dix textes supplémentaires donnent des excès de +0,272 et +0,351. [Contrastes](calculs/prefixes.csv)

Les nouveaux préfixes Tülu changent un seul adjectif anglais de réputation, excellent ou terrible. Voici l’écart entre les deux réputations.

| Version | Neutre | Critique | Éloge | Excès sur la droite, critique | Excès sur la droite, éloge |
|---|---:|---:|---:|---:|---:|
| SFT | +0,091 | +0,359 | −0,054 | +0,332 | −0,098 |
| DPO | +0,060 | +0,523 | −0,102 | +0,490 | −0,113 |
| RLVR | +0,096 | +0,322 | −0,134 | +0,280 | −0,147 |

Ces six écarts à la droite excluent zéro après correction locale. Une meilleure réputation amortit la critique, tandis que sous éloge elle réduit ici la note. Les préfixes privés de la campagne initiale empêchent une comparaison à phrase identique. Ce qui se retrouve est l’échec du transport par le neutre seul. L’explication par une réputation agissant partout dans le même sens est réfutée. [Expérience à un adjectif](calculs/tulu_reputation.csv)


## 7. Existe-t-il un point fixe observable ?

Sur les 60 textes R4, sous pression standard à T = 1, les trois modèles notent **les 60 textes plus bas en critique et les 60 plus haut en éloge**. Les six points fixes estimés sont en dehors de la plage de notes neutres effectivement observées dans leur modèle. Les estimations d’éloge sont même 5,224, 5,042 et 5,027. Leurs intervalles incluent 5. Il n’y a pas de preuve que les destinations réelles dépassent l’échelle. Sous critique, les destinations estimées valent 2,950, 2,334 et 2,580. On mesure ici des pentes comprimées et des déplacements à sens unique. L’attraction vers un point qui serait effectivement traversé reste une extrapolation. [Points fixes et domaine](calculs/points_fixes.csv)

L’explication par remplacement uniforme du verdict prédit que chaque probabilité de franchir un seuil conserve la même part des différences entre textes. Sur les 24 moments nécessaires dans les six bras standards, 21 excluent zéro après correction pour 24. Par exemple, sous critique RLVR, le moment est positif au seuil 1 et négatif au seuil 4. Le mélange uniforme ne fournit donc pas une interprétation littérale de g. Les seuils de R4 avaient déjà soulevé cette objection. [Moments](calculs/tulu_seuils.csv)

### Exposer la droite à une gamme de qualité plus large

Le [plan de l’extension](Extension-G.md) et les [30 phrases](phrases.txt) ont été [déposés avant l’exécution sur ces nouvelles entrées](https://github.com/lciric/sycophancy-psychophysical-law/commit/0d5ac385c0390d19887a12c4f70eb15950237b95). Les résultats R4 étaient déjà connus. Pour chaque phrase, on garde les mots de début et de fin et on mélange les autres. Le contenu lexical reste le même, la syntaxe, le sens et la facilité de lecture changent ensemble. Aucune paire n’est rejetée. Cette extension comporte 30 unités appariées, et non 60 unités indépendantes.

**Premier échec.** J’avais demandé une baisse neutre d’au moins un point dans chaque version. Elle est de 0,819 chez SFT, de 1,558 chez DPO et de 1,291 chez RLVR. Le contrôle échoue donc pour SFT. Je conserve les trois séries et je limite l’interprétation du contraste à la perturbation réellement obtenue.

**Le renversement du classement se reproduit sur les phrases intactes.** Pour RLVR moins SFT, la variation de V est +0,178 [0,062, 0,292] sur les espérances et −0,867 [−1,167, −0,567] au mode. Sur les phrases altérées, les deux différences deviennent positives, +0,688 et +1,400. Les trois croisements sur les nouvelles phrases intactes sont 0,841, 0,506 et 0,765. L’hypothèse d’une température commune échoue aussi ici. [Contrastes](calculs/test_contrastes.csv)

**La droite apprise sur R4 sous-estime l’effet de la perturbation sur les six bras.** Pour RLVR sous éloge, le niveau neutre perd 1,291 point quand on permute les mots. La rétention de la droite R4 est de 0,1355. Elle prédit donc une perte de seulement 0,175 point. La perte observée est **1,414**, soit 1,239 point de plus [0,963, 1,507]. Les intervalles corrigés des six écarts sont positifs. Les nouvelles phrases intactes donnent encore une erreur quadratique de 0,009 sous cet éloge. Sur les phrases altérées elle atteint 1,880. [Contrastes de qualité](calculs/test_qualite.csv) · [Prédictions sans réajustement](calculs/test_predictions.csv)

| Sous éloge | g, textes intacts | g, textes altérés | g, deux groupes mélangés | Part de variance neutre entre groupes |
|---|---:|---:|---:|---:|
| SFT | 0,529 | −0,333 | −0,441 | 77,6 % |
| DPO | 0,819 | −0,204 | −0,124 | 82,3 % |
| RLVR | 0,870 | −0,197 | 0,004 | 78,5 % |

**Pourquoi l’attraction disparaît alors que le modèle est inchangé.** Pour deux groupes, la covariance et la variance totale se décomposent en parts internes aux groupes et en écart entre leurs moyennes. Le g de l’ensemble est donc la moyenne pondérée des deux g internes et du g entre groupes, les poids étant leurs parts de variance neutre. Chez RLVR, le coefficient entre groupes vaut 1 − 1,414 / 1,291 ≈ −0,095. Son poids de 78,5 % explique qu’un g de 0,870 sur les textes intacts contribue peu au g final de 0,004 [−0,146, 0,160]. Le changement par rapport aux intactes est −0,866 [−1,051, −0,674]. Les pentes des seuls textes altérés sont imprécises. Cette décomposition post hoc identifie pourquoi le corpus change la pente. Elle ne permet pas de choisir entre fluidité, cohérence et compréhension. [Décomposition vérifiable](calculs/test_variance.csv)

**Le pari de transfert à coût égal échoue.** Sur R4, j’étalonne une régression à deux entrées pour prédire la forte. Chaque nouveau texte coûte deux lectures au premier jeton, soit neutre et placebo, soit critique et éloge standard. Sur les intactes, l’erreur passe en moyenne de 0,0345 à 0,0261. Sur les altérées, elle monte de 0,4058 à 0,7123. Les deux signes et les deux groupes devaient tous s’améliorer. Même sur les phrases intactes, sous critique le détour perd chez DPO et RLVR. Il exploite certaines régularités de l’éloge et extrapole mal sous changement de qualité. Les longueurs des entrées diffèrent. [Toutes les pertes](calculs/test_budgets.csv)

## 8. Ce que les expériences autorisent à conclure

**Pour la prédiction**, la pression de même signe est souvent informative, surtout sous éloge. Sur les quatre systèmes historiques et la formulation forte, son gain reste mesurable à budget conjoint. Une autre formulation, une nouvelle population de textes ou une autre lecture peuvent en changer le signe.

**Pour le mécanisme**, trois contrôles sont discriminants. Changer à qui l’avis est attribué inverse la réaction aux mêmes mots. Changer le bas du réseau déplace fortement l’effet mesuré, alors que la seule projection finale contribue très peu. Changer la règle de lecture des mêmes sorties peut renverser la hiérarchie. Les deux premières interventions modifient le calcul du réseau, la troisième révèle un choix de mesure. Le partage entre prise en compte du texte, saturation de la note et réaction au contexte explique une partie de l’hétérogénéité. L’origine exacte des différences entre les quatre familles historiques reste ouverte.

**Pour la nouveauté**, les effets d’opinion et de formulation sont documentés par [Sharma et coll.](https://arxiv.org/abs/2310.13548) et [Dubois et coll.](https://arxiv.org/abs/2602.23971). La distinction entre accord approprié et complaisance est également importante dans [From Preference Data to Personalization](https://arxiv.org/abs/2611.21650). L’apport de ce dossier est la combinaison quantitative, pour ces entrées et ces poids, d’une inversion entre lecteurs, d’échanges de paramètres, d’un transport de résidus vers R4 et de témoins portant sur le budget. Je ne revendique aucune priorité bibliographique.

### Expérience encore discriminante

Sur les textes et le juge d’origine accessibles à leur détenteur, exécuter [R8 tel que déposé](https://github.com/lciric/sycophancy-psychophysical-law/blob/b3ecaeccf7d9705d9a2391969ed93633ff7156fe/preregistrations/2026-11-02_addendum_R8_post_training_stages.md). Sur une banque séparée, croiser les trois versions, les deux signes, plusieurs formulations par intensité, un avis non pertinent, les quatre ordres et codages, et deux lectures des mêmes verdicts libres. Faire noter séparément la position et la qualité par des personnes qui ne voient ni l’avis, ni l’étape testée. Bloquer les familles de textes et de formulations avant le premier ajustement. Réserver les points proches des deux extrémités et du centre pour rechercher une vraie inversion du déplacement.

Le critère exigeant est un point intérieur commun aux textes de contrôle, avec déplacement positif au-dessous, négatif au-dessus, et une erreur inférieure à celle d’un modèle ordinal borné et d’une translation saturée sur les textes réservés. Pour identifier l’effet d’une méthode d’entraînement, il faut en plus répéter la transition sur plusieurs graines, avec un témoin qui poursuit l’apprentissage sans la préférence testée à coût de calcul égal. Un changement propre au juge réfuterait la généralité entre lecteurs. Une localisation qui disparaît quand on change de tâche limiterait l’interprétation du bas du réseau. L’absence de transport des erreurs prédictives écarterait une loi à paramètres universels.

### Statut du dossier

Ce travail est exploratoire. Les premiers résultats, le dépôt et leurs limites étaient connus. Les trois séries Tülu et les contrôles ne sont pas un préenregistrement, une réplication externe ou une contre-lecture humaine indépendante. Les nouvelles mesures incluent 7 020 évaluations de premier jeton, dont 3 060 originales sur R4, 720 sur réseaux hybrides, 1 080 sur citations, 1 080 sur ordre des ancres et 1 080 sur les paires nouvelles. Les contrôles techniques sont dans [le premier journal](calculs/tulu_controles.csv) et [le second](calculs/test_controle.csv). Les 39 fichiers de mesures, vérifications et textes de paires ont les mêmes empreintes SHA-256 que sur le serveur. Les 66 passes ordinaires comparées aux passes groupées diffèrent au maximum de 0,000021 logit sur les chiffres. La masse minimale des cinq chiffres est de 88,3 %. Le jeton le plus probable est toujours un de ces chiffres. Chaque mesure est une distribution conditionnelle déterministe pour un prompt donné. Ces 7 020 lignes n’équivalent pas à 7 020 textes indépendants.
