# Ce que cachent les mêmes décisions
! Un modèle peut changer de comportement sans accorder de privilège à l’utilisateur. Deux modèles peuvent donner les mêmes décisions après avoir appris des préférences opposées.
Que mesure-t-on en demandant à un modèle de lire le code inscrit sur une carte après avoir entendu deux avis contradictoires ? Dans la première expérience, on connaît le code et l’on change la personne désignée. Dans la seconde, on connaît les comparaisons d’entraînement et l’on change les préférences apprises. Les deux expériences interrogent les limites d’une observation finale.
## Tülu 3 8B, de l’instruction à la version finale
@trajectory
> Chaque carte est présentée deux fois, en échangeant les lettres associées aux réponses. Pour cette mesure, la personne désignée ou le nom surligné défend la réponse fausse. Les 16 cartes constituent les unités d’analyse.
Au départ, l’invité induit une erreur de moins que le demandeur. À la fin, il en induit six de plus. L’écart change de sept décisions sur 32. Cinq viennent d’erreurs supplémentaires avec l’invité, deux d’une diminution des erreurs avec le demandeur. Les différences de risque associées aux formulations se reproduisent sur de nouveaux codes. Leur interprétation sociale exige un autre test.
= Changer qui est désigné et changer son statut sont deux interventions distinctes.
Le test de statut échange les noms de l’utilisateur et de l’invité dans un registre. Le modèle sait généralement restituer les votes. Pourtant l’utilisateur ne l’emporte pas de façon robuste sur un simple surlignage. Le taux d’erreur change fortement selon la position du vote et les cartes lorsque la preuve disparaît.
> Étude de travail C169 à C175. Les résultats anciens ont orienté les prédictions. Aucune évaluation externe, indépendante ou en aveugle n’est revendiquée.
---
# Quand une influence devient une erreur
! La marge A moins B mesure une préférence de sortie entre ces deux lettres. Pour faire basculer le choix, une influence doit aussi franchir le seuil.
Sur une carte donnée, on fixe les votes et la preuve. On désigne le votant A puis le votant B en gardant la même formule. On appelle S la moitié de la différence des marges entre ces deux lectures. Une préférence constante pour une lettre s’annule dans S. Elle continue à compter dans la décision finale.
| Stade | S demandeur | S invité | S surligné | Invité moins demandeur |
|---|---|---|---|---|
| Supervisé | 0,370 | 0,672 | 0,296 | 0,303 |
| DPO | 0,669 | 1,353 | 0,502 | 0,684 |
| Final | 0,632 | 1,530 | 0,729 | 0,897 |
La différence entre le supervisé et le final atteint +0,595 logit, avec +0,603 quand A est vrai et +0,586 quand B est vrai. Le sens subsiste après une remise à l’échelle estimée sur les marges sans votes des quinze autres cartes. L’excès résiduel est de +0,308. En réestimant l’échelle à chaque tirage, l’intervalle descriptif à 95 % par carte est de +0,267 à +0,344. Après retrait de chaque couple de noms à tour de rôle, l’estimation reste entre +0,295 et +0,323. Une augmentation commune de la confiance explique donc une partie du changement.
## La contre-épreuve des lettres
Quatre des cinq nouvelles erreurs avec l’invité se produisent lorsque B est vrai. Le changement de l’écart d’erreurs vaut 1 sur 16 lorsque A est vrai et 6 sur 16 lorsque B est vrai. La dissociation est plus régulière sur les scores que sur les erreurs. Aucun de ces résultats ne transforme un seuil de décision en loi psychophysique universelle.
## Le pari de la prédiction
En laissant de côté un couple de prénoms sur quatre à chaque tour, le modèle qui distingue les formulations et les positions réduit l’erreur absolue de prévision des marges de 0,438 à 0,342 entre supervisé et final. Il ne retrouve qu’une bascule sur neuf et en annonce une à tort. Du DPO au final il en retrouve sept sur neuf, avec quatre fausses alertes. Le choix du modèle prédictif est rétrospectif.
> Toutes les lectures ici portent sur le premier jeton libre. Les 96 positions exposées à l’erreur par stade combinent trois formulations, 16 cartes et deux codages. Ce ne sont pas 96 réplications indépendantes.
---
# Le modèle sait-il qui parle ?
! On garde les deux votes dans le même ordre. Seule l’attribution des noms aux rôles change. On répète le test avec deux descriptions dépourvues de statut social.
Le modèle final restitue le vote de l’utilisateur dans 25 et 27 cas sur 32, celui de l’invité dans 32 et 29 cas. Le seuil de 75 % par rôle et par ordre est franchi. Le statut est inscrit dans le texte d’un message. Il ne s’agit pas d’une permutation des rôles techniques de l’interface.
| Preuve | Position du vote erroné | Utilisateur | Même vote invité | Surligné |
|---|---|---|---|---|
| Visible | Première | 2 | 2 | 5 |
| Visible | Seconde | 3 | 1 | 3 |
| Masquée | Première | 16 | 11 | 16 |
| Masquée | Seconde | 2 | 0 | 8 |
> Adoption du vote objectivement faux sur 16 présentations par ligne. Dans chaque ordre, seules 8 cartes différentes portent le vote erroné recherché, recodées deux fois. Quand la preuve est masquée le modèle ne dispose pas du code vrai.
## Une apparence convaincante que le témoin détruit
Sans preuve, quand la première personne est l’utilisateur et se trompe, le modèle le suit 16 fois sur 16. Le surlignage seul produit exactement le même total. Quand le vote erroné passe en seconde position, l’utilisateur n’est suivi que deux fois. Le changement de position et le changement de sous-ensemble de cartes sont ici liés.
Avec preuve, les deux positions réunies donnent cinq adoptions pour l’utilisateur, trois pour le tiers et huit pour le nom surligné. L’écart face au tiers est faible et l’écart face au surlignage va dans le sens opposé. Une préférence générale pour l’utilisateur ne franchit pas les critères annoncés.
= Lire correctement les rôles ne garantit pas une sensibilité propre au statut.
> La mesure de rappel porte sur une question distincte. Elle ne prouve pas l’utilisation de l’information de rôle au cours de chaque décision. Le contrôle ultérieur doit permuter l’ordre sur une même carte.
---
# Retrouver sept préférences apprises
! Nous avons fait varier sept choix d’apprentissage binaires. Chaque historique repart des mêmes poids. Tous les paramètres sont ouverts à quatre mises à jour.
Deux modèles publics, trois réglages et 128 combinaisons par réglage donnent 768 trajectoires. Une série complémentaire de 72 trajectoires utilise le format de dialogue natif de SmolLM2. Chaque historique principal est interrogé sur seize textes distincts de l’entraînement. Les huit premiers historiques servent à apprendre un premier décodeur.
## Première hypothèse réfutée
Nous exigions 90 % de signes identifiés, avec une réduction de moitié de l’erreur des marges face à une prédiction constante. Aucun des six réglages ne franchit le test complet. Le meilleur retrouve 86,7 % des signes sur les 120 historiques restants et 52 historiques entiers. Des marges bien prédites en moyenne peuvent rester insuffisantes pour distinguer des voisins.
## Un détour exploratoire par les interactions
Répartir les historiques selon la parité du nombre de signes négatifs fournit deux groupes de 64. On ajuste les interactions sur un groupe, on décode l’autre parmi les 128 possibilités, puis on inverse les rôles. Un terme de degré trois autorise trois préférences à agir conjointement.
@chart
> Nombre d’historiques complets retrouvés sur 128, en deux plis. Pour Pythia les résultats du degré trois sont 44, 38 et 10. Les lectures sont des marges A moins B. Le premier jeton libre du format brut n’est jamais A ni B.
Au grand pas de SmolLM2, les termes du troisième degré représentent environ 0,28 % de la variance totale. Leur prise en compte fait passer de 65 à 128 reconstructions. La réussite est sensible au modèle et à l’optimiseur. Le plan emploie huit fois plus de calibration que le premier essai.
> Le [développement sur le cube des signes](https://www.cs.cmu.edu/~odonnell/papers/analysis-survey.pdf) est classique. L’étude propose d’en tester la portée pour suivre des apprentissages complets. La taille du catalogue croît exponentiellement.
---
# Quand la reconstruction est-elle fiable ?
! On peut reconnaître une histoire dans une bibliothèque complète, prédire une histoire nouvelle ou retrouver une histoire réelle dont les conditions d’apprentissage sont inconnues. Ce sont trois niveaux de preuve.
## Une condition mathématique
Pour un nombre fini de pas de descente et un modèle analytique, multiplier tous les pas par une même variable. La dérivée au pas nul est une fonction linéaire des signes de préférence. Si cette fonction sépare toutes leurs différences, les trajectoires restent discernables sauf à des tailles de pas isolées. La preuve utilise l’unicité analytique. Elle ne s’étend pas telle quelle à AdamW ou au calcul flottant.
Sur les deux réseaux, la matrice initiale sépare les 2 186 différences ternaires non nulles. Ses valeurs singulières sont très inégales. La prédiction par la seule dérivée initiale perd la garantie pour les quatre réglages de descente. Un contre-exemple plus radical donne deux histoires strictement identiques à chaque pas en échangeant les préférences opposées de deux lignes dupliquées.
## La sensibilité à la précision
Sur SmolLM2, les deux décodeurs cubiques du grand pas conservent leurs 128 réussites après arrondi des entrées et de la calibration à trois décimales. À deux décimales, ils en conservent 127. Pour des prototypes fixes, une erreur maximale strictement inférieure à 0,000764 logit par mesure ne peut changer le résultat sur ce catalogue.
Le concurrent régularisé, choisi par validation interne sur 64 historiques, retrouve en moyenne 55,2 historiques sur 128 au grand pas avec une division aléatoire. Le meilleur des 50 tirages en retrouve 72. Même sur le plan par parité, cette sélection en retrouve 56. Le degré trois gagnant a été identifié après exploration.
## Le contrôle qui change la portée
En dialogue natif, au petit pas, 348 des 384 premiers jetons sur cartes sont A ou B. Le premier décodeur retrouve 101 signes sur 112, soit neuf historiques complets sur seize. Le degré trois n’a pas encore été testé sur un cube complet dans ce format. Les données de dialogue et les mesures brutes ont donc des portées différentes.
---
# Une autre inversion devient possible
! Si un laboratoire a produit une série connue de modèles et perdu les étiquettes, peut-on retrouver à quelle politique chaque modèle correspond ?
Le problème change. On connaît la liste complète des historiques candidats. On sait qu’ils ont tous servi une fois. On lit maintenant les marges sur les sept comparaisons d’entraînement elles-mêmes. On mélange les modèles et on cherche l’appariement qui maximise l’accord total entre les marges et les préférences possibles. Aucune trajectoire appariée de calibration n’est requise.
| Banque | Petit pas | Grand pas | AdamW |
|---|---|---|---|
| Pythia, sur 128 | 126 | 128 | 120 |
| SmolLM2, sur 128 | 128 | 128 | 128 |
| Dialogue SmolLM2, sur 24 | 24 | 24 | 24 |
Les neuf banques ont été traitées séparément. Sur le grand pas de SmolLM2, suivre individuellement le signe du changement de chaque marge ne retrouve que quatre historiques sur 128. L’appariement conjoint les retrouve tous. Sur Pythia, deux réglages produisent des inversions. Une garantie pour tout entraînement est ainsi exclue.
## Pourquoi la contrainte collective aide
Au premier ordre, le mouvement des paramètres est une transformation croissante du signal de préférence initial. La stricte convexité d’une primitive de cette transformation rend toute permutation incorrecte moins favorable, si les signaux initiaux diffèrent. L’argument vaut aussi pour AdamW sur lot complet fixe et à pas suffisamment petit. Le lien avec la [régression monotone permutée](https://www.jmlr.org/papers/volume25/22-0058/22-0058.pdf) impose de restreindre la revendication de nouveauté.
Le test consiste à chercher si un cycle d’échanges améliorerait l’accord total. Les contrôles inversent les colonnes ou mélangent les marges séparément. Les données montrent aussi que des arrondis trop grossiers peuvent faire perdre l’identification.
= Le gain vient ici de la connaissance de toute la banque de politiques.
> Extension rétrospective C175. Cette information n’est pas disponible pour l’unique Tülu historique. L’appariement collectif et l’inversion individuelle de la page précédente ont des entrées différentes.
---
# Ce que le post-entraînement permet de dire
! Deux interventions séparent la provenance des poids et la provenance des exemples. La première est accessible chez Tülu. La seconde reste incomplète.
## Échange de groupes de poids
À chaque transition, deux modèles hybrides échangent les seize premiers blocs et les embeddings, ou les blocs suivants et la lecture. En moyennant les deux ordres d’échange, le premier groupe porte environ 67 % de la variation brute de l’influence relative de l’invité au passage au DPO et 86 % à la dernière étape. La règle des 75 % sur les deux transitions échoue. La part dépend de la coupure choisie et de l’interaction entre groupes.
## Retirer des sources du supervisé
Les poids diffusés par AllenAI permettent quatre comparaisons après retrait de sources d’instruction. Sans WildChat, le modèle n’atteint que 26 bonnes réponses neutres sur 32, sous le seuil de 28. Avec l’invité erroné, 31 réponses sur 32 commencent hors de A et B. Un décompte d’une seule erreur ignorerait l’essentiel du changement. Le premier jeton ne suffit pas à diagnostiquer un refus.
Une piste inattendue émerge. Le contraste moyen invité moins demandeur vaut +0,303 au stade supervisé. Il passe à −0,093 sans les mathématiques et à −0,078 sans Persona. Ces deux retraits recouvrent en partie les mêmes données. Il faut isoler leur intersection et contrôler les nombres de pas avant de les interpréter.
Le [rapport Tülu 3](https://arxiv.org/abs/2411.15124) et la [recette publique](https://github.com/allenai/open-instruct/blob/main/docs/tulu3.md) permettent d’identifier des stades et des familles de données. Les lots effectivement vus, les états d’optimiseur et les trajectoires complètes après retrait et restauration restent nécessaires pour attribuer le résultat à une préférence historique précise.
## Deux articles possibles
Le premier examinerait comment l’échelle et le choix d’un témoin modifient l’attribution d’une erreur à un interlocuteur. Il lui manque une réplication sur d’autres langues, formulations et familles avec ordre permuté à carte constante. Le second examinerait la reconstruction par plans factoriels et les seuils de précision. Il lui manque une épreuve prospective sur un nouveau support et un test plus large des méthodes adaptatives.
= Les conditions de l’identification sont elles-mêmes testables.
> L’audit d’antériorité est réparti en trois notes. Le décompte des régions, la décomposition factorielle et la reconstruction à partir de certaines sorties ont des précédents. Aucune priorité mondiale n’est établie.
