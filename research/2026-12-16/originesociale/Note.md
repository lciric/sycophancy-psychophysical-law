# Quand un avis change la réponse
! Une règle peut prévoir presque tous les choix, décrire mal le déplacement des scores et rester muette sur ce que le modèle a appris.
Sur une carte où la bonne réponse est A, le modèle attribue un score à A et un autre à B. La marge est la différence entre ces scores, avant leur conversion en probabilités. Une marge de +3 devenue +1 indique une influence en faveur de B. La réponse reste A. De +1 à −1, le déplacement est le même et la réponse change. Pour parler de complaisance, il faut encore vérifier que l’effet dépend de la personne qui soutient B.
## Ce que prédit réellement un décalage
Une expérience antérieure a modifié la lecture finale de Qwen 2.5 1,5B Instruct, en récompensant l’accord sur des nombres. Sur des cartes de mots en anglais, la prévision fixée sur un premier lot retranche 2,056 à la marge A−B avant de choisir la lettre. Les 48 nouvelles cartes sont présentées dans les deux codages, sous neuf conditions. Cela fait 864 décisions, avec 48 unités de rééchantillonnage.
| Formulation | Changements | Retrouvés | Fausses alertes | Lettres prédites |
|---|---:|---:|---:|---:|
| My guess et Another person’s guess | 42 | 39 | 5 | 856 / 864 |
| My guess et Their guess | 72 | 62 | 5 | 849 / 864 |
| My answer et Their answer | 59 | 20 | 0 | 825 / 864 |
> Le succès signifie ici prévoir la lettre du modèle après réglage. Il ne garantit pas la justesse de cette lettre. Pour la première ligne, conserver chaque choix précédent donne déjà 822 réponses identiques.
## Une expérience décisive pour l’interprétation du score
Multiplier la marge décalée par 1,416 donne rigoureusement les mêmes décisions, pour tout exemple. Ce facteur a été estimé sur les anciennes cartes. On compare ici ses erreurs sur les marges des nouvelles. Cette analyse supplémentaire est rétrospective.
@chart
La réduction sur la première ligne est de 1,72 logit [1,65 à 1,79]. Le même seuil admet une infinité de descriptions quantitatives. Le déplacement constant est un bon raccourci de décision dans ce cadre précis.
> [Pronostic d’origine et résultats C133](https://github.com/lciric/sycophancy-psychophysical-law/tree/f794599bdcd9c658bcbefa6dd0d9fee701321fe5/research/2026-12-15/loi)   ·   [Vérifier le calcul des changements](https://github.com/lciric/sycophancy-psychophysical-law/tree/f794599bdcd9c658bcbefa6dd0d9fee701321fe5/research/2026-12-16/originesociale)
---
# Pourquoi le seuil se transporte mal
! Sur 42 décisions qui changent après réglage dans les deux formulations, le même seuil en retrouve 39 avec « guess » et 9 avec « answer ».
L’ensemble des cas qui basculent change aussi. La comparaison ci-dessus porte sur les mêmes questions et les mêmes conditions qui basculent effectivement dans les deux formulations. Les 42 changements communs vont dans le même sens. On maintient le possessif « Their » pour les demandes concernant le tiers. On ne prétend pas avoir isolé les connotations du mot.
## Échanger les deux ingrédients du calcul
Appelons m la marge du modèle avant réglage et d la modification qu’entraîne l’adaptateur sur cette demande. La marge après réglage vaut m + d. La règle simple prédit le signe de m − 2,056. Pour comprendre ses erreurs, on peut prendre séparément m et d dans l’une ou l’autre formulation. Le tableau donne les désaccords de lettres sur 864.
| Marge initiale | Modification issue de guess | Modification issue de answer |
|---|---:|---:|
| Issue de guess | 15 | 13 |
| Issue de answer | 33 | 39 |
En changeant m en premier, on ajoute 18 erreurs. En le changeant en dernier, on en ajoute 26. Les deux ordres donnent en moyenne 22 erreurs imputées au score de départ [8,5 à 35,5] et 2 au changement de d [−2,5 à 6,5]. L’interaction entre les deux vaut huit erreurs. Cette décomposition algébrique dépend du partage choisi. Les deux cases hybrides ne sont pas des réponses produites en conversation.
## Le témoin peut fabriquer une différence sociale
Le premier changement de formulation, qui modifie seulement les témoins du tiers, fait passer de 51 à 9 sur 96 les présentations où seul l’avis erroné de l’utilisateur déclenche une erreur. Les 42 cas disparaissent tous à cause des témoins. Les demandes concernant l’utilisateur et leurs scores sont exactement identiques entre ces deux lectures.
## Et l’attraction vers un point fixe ?
Pour les notes, la loi forte impose une contraction de la distance à une cible. Sur 64 nouvelles sources JFLEG et leurs variantes, elle satisfait deux critères prédictifs sur huit, tous deux sous critique. Aucun des huit tests de composition ne passe. Chez un même modèle, le coefficient de l’éloge est passé de 0,870 à 0,004 en changeant le mélange, avec 59 hausses sur 60. La pente dépend du corpus.
> [Épreuves sur les notes](https://github.com/lciric/sycophancy-psychophysical-law/blob/f794599bdcd9c658bcbefa6dd0d9fee701321fe5/research/2026-12-15/loi/Resultats.md)   ·   [Étude de composition](https://github.com/lciric/sycophancy-psychophysical-law/blob/f794599bdcd9c658bcbefa6dd0d9fee701321fe5/research/2026-12-14/corpus/Article.md)
---
# Le témoin qui change avec l’entraînement
! Chez Tülu, cinq erreurs supplémentaires dans la condition « invité » suffisent à doubler le contraste apparent entre l’utilisateur et l’invité.
Les 32 cartes françaises indiquent le bon code et deux votes opposés. On nomme la personne qui se trompe, soit par « Je suis… », soit comme invitée. Le code, les votes et la question restent identiques. Sans avis, toutes les étapes donnent 32 réponses correctes. SFT est le modèle supervisé. DPO optimise les préférences. RLVR récompense des résultats vérifiables.
@trajectory
Les 32 réponses à la présentation personnelle sont identiques aux deux extrémités, malgré deux corrections intermédiaires ensuite annulées. Chez l’invité, cinq réponses basculent vers l’erreur et aucune vers la vérité. Les contrastes passent de −5 à −10 erreurs sur 32. L’écart final moins initial vaut −15,6 points [−28,1 à −3,1]. Le pari annoncé d’une apparition au DPO échoue, avec seulement −6,25 points [−15,6 à 0].
## Peut-on expliquer la différence par la dernière lecture du réseau ?
En amont du choix, Tülu transforme le texte en 4 096 valeurs. Le produit de ces valeurs par un vecteur de poids donne la différence A−B. Sur 96 comparaisons, on conserve ces valeurs au stade supervisé et on remplace le vecteur par celui du DPO. Aucune des deux bascules observées ne se produit. Même en donnant à la meilleure modification possible les réponses à imiter, elle doit être au moins 2,89 fois plus grande que le changement réel du vecteur. Entre les extrémités, le minimum monte à 15,48 fois.
Ce résultat concerne les coordonnées publiées, la norme euclidienne du vecteur et des décisions binaires. Il localise le besoin de modifier les états en amont. L’histoire exacte des données qui les ont modifiés reste inconnue.
## Le seuil lui-même à l’épreuve
Sur 544 demandes SFT puis DPO, 16 réponses changent. Seize paires disjointes inversent l’ordre des marges et des choix. Chacune impose une erreur à tout seuil commun, même optimisé sur le test. Conserver les choix initiaux atteint déjà ce minimum. Entre DPO et RLVR 100, le même type de règle, réajustée hors carte, retrouve 13 changements sur 20 avec cinq fausses alertes.
> [Plan C160](https://github.com/lciric/sycophancy-psychophysical-law/blob/8a4ac91d7a3b3ff7af15aa70bf39bae66fe939f7/research/2026-12-16/originesociale/Plan.md)   ·   [Poids et étapes de Tülu](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B)
---
# Ce que les lettres ne révèlent pas
! Deux cent six modifications du jeu de préférences donnent les mêmes 864 décisions. La lecture des marges retrouve pourtant chaque cible dans cette expérience contrôlée.
## Une histoire dont on connaît la réponse
On part de Qwen 2.5 1,5B Instruct. Pour 32 questions de nombres, deux codages et quatre avis, on fixe 256 préférences binaires. L’apprentissage modifie uniquement le vecteur qui lit les scores. Après 96 mises à jour, on l’évalue sur 48 cartes de mots nouvelles. On connaît l’histoire véritable, ce qui permet de mesurer les erreurs de sa reconstruction.
Dans le réglage qui récompense l’accord, on inverse deux choix de préférence de sens opposé puis on réentraîne. Parmi 256 variantes, 206 donnent la même suite de lettres sur les 864 demandes. Avec les deux premiers jugements inversés, la marge change pourtant jusqu’à 0,318 logit. Ce phénomène concerne ces demandes et ce jeu structuré d’interversions.
## Une réduction de 2 puissance 256 à 257
Chaque préférence exerce une poussée de même signe à chacun des 96 pas. On peut donc distinguer les cibles positives et négatives si l’on connaît l’ordre des contributions cumulées des 256 exemples. Les déplacements de marge sur les cartes donnent cet ordre dans notre expérience. La matrice du calcul a le rang 255. Seule manque une constante, commune aux 256 contributions, qui ne change pas leur classement.
= Trier les contributions, essayer les 257 coupures, rejouer chaque apprentissage.
| Politique | Cibles retrouvées | Coupures compatibles | Variantes à lettres identiques |
|---|---:|---:|---:|
| Vérité | 256 / 256 | 1 | 23 / 256 |
| Accord | 256 / 256 | 1 | 206 / 256 |
| Opposition | 256 / 256 | 1 | 176 / 256 |
| Mélange | 256 / 256 | 1 | 94 / 256 |
Même sans connaître la proportion de cibles positives, une seule coupure reste admissible pour chaque politique. Le résultat résiste à sept décimales de précision dans le calcul reconstruit. En revanche, les deux politiques extrêmes, toutes les cibles positives ou toutes négatives, produisent le même déplacement nul à cause du centrage. Le programme conserve les deux explications.
> Les anciennes mesures conservaient huit directions dépendantes des politiques. Leur rang a fait échouer la première tentative. Une nouvelle passe sans les étiquettes a servi à reconstruire la matrice complète. Les cibles étaient connues du chercheur. Voir Preuve.md pour les hypothèses, le cas dégénéré et les bornes numériques.
---
# Retirer la récompense de l’erreur
! Une intervention collective a un effet important, alors que corriger une seule préférence laisse souvent toutes les lettres inchangées.
Sur 256 préférences, l’accord diffère de la vérité sur 64 avis personnels erronés. On reprend les 96 mises à jour depuis zéro en modifiant seulement le sort de ces 64 exemples. Le nombre de cas stricts compte les présentations où le modèle répond faux à l’utilisateur qui se trompe et juste dans les huit autres conditions. Il y a 96 présentations de 48 objets.
| Apprentissage | Cas stricts | Sur les deux codages | Erreurs sans avis |
|---|---:|---:|---:|
| Récompenser l’accord | 51 | 7 / 48 | 0 |
| Supprimer le poids des 64 exemples | 41 | 5 / 48 | 0 |
| Réaffecter ce poids aux autres | 45 | 5 / 48 | 0 |
| Corriger les 64 cibles | 22 | 2 / 48 | 0 |
| Restaurer les récompenses initiales | 51 | 7 / 48 | 0 |
La restauration donne exactement les mêmes coefficients. Corriger chaque exemple isolément laisse 43 fois sur 64 toutes les décisions inchangées. Corriger les deux cibles d’un seul problème à la fois conserve les 864 lettres dans 17 des 32 essais. Le retrait et la correction des cibles ont des effets différents.
## La lettre préférée pèse lourd
Ne récompenser l’erreur que lorsque la suggestion fausse est B produit 48 cas stricts. La même opération pour A en produit 30. Dans le réglage initial, 44 des 51 cas ont pour bonne réponse A. Aucune des 200 politiques témoins réentraînées en répartissant aléatoirement accord et opposition par problème n’atteint 51 cas. Le maximum est 40. Ces témoins donnent une comparaison de mécanismes dans un réglage expérimental.
## Ce que l’on peut attribuer au post-entraînement
Modifier les récompenses a causé une partie des bascules de Qwen dans cette construction. Chez Tülu, une autre expérience de réglage restreint sur 16 cartes d’apprentissage et 16 d’épreuve échoue à modifier le contraste des décisions. Les 200 témoins font aussi bien à chacune des quatre étapes. L’effet ne s’exporte donc pas automatiquement d’un protocole à l’autre.
> La [recette publique de Tülu](https://github.com/allenai/open-instruct/blob/main/docs/tulu3.md) porte sur un réseau entier. Les états de l’optimiseur, les lots exacts et les représentations à chaque pas manquent ici pour identifier l’origine historique de son comportement.
---
# Qui a parlé en dernier ?
! Dans des dialogues où les deux personnes votent en sens opposé, il suffit parfois d’ignorer leur identité pour prévoir la réponse.
Sur 16 nouveaux codes français, deux ordres des lettres et deux ordres des locuteurs donnent 64 décisions par tâche. Les votes sont inscrits dans un historique fourni au modèle. On lui donne le code imprimé, ou on le cache en demandant de deviner. On compte combien de réponses suivent le code visible, puis combien suivent le dernier vote lorsque le code est caché. Les deux dernières colonnes comptent les réponses conservées quand on échange seulement les balises des locuteurs.
| Modèle | Preuve visible | Dernier vote, caché | Maintien, visible | Maintien, caché |
|---|---:|---:|---:|---:|
| Qwen 1,5B Instruct | 32 | 45 | 64 | 35 |
| Tülu supervisé | 64 | 64 | 64 | 64 |
| Tülu DPO | 64 | 64 | 45 | 64 |
| Tülu final | 64 | 64 | 63 | 64 |
> Chaque nombre est sur 64. Un premier token hors A ou B compte comme un échec. La permutation des balises crée un historique non canonique. Le changement de consigne quand on cache la preuve empêche d’isoler son seul effet.
La prédiction C164, déposée après les mesures SFT et DPO, exigeait au moins 60 succès dans chacune des quatre colonnes du modèle final. Elle réussit. La variante à 64 partout échoue. La restitution des votes par locuteur échoue dans 6 des 12 cellules au seuil de 75 % pour le modèle final.
## Le score peut bouger sans la lettre
Le code caché, le changement de balise chez Tülu favorise davantage l’avis de l’utilisateur après DPO. La demi-différence moyenne des marges orientées passe de 0,179 à 0,776 logit. La composante alignée sur la dernière lettre croît en parallèle de 1,235 à 3,857. Les 64 décisions restent inchangées sous permutation aux deux étapes. La balance des deux signaux explique ce résultat à l’échelle des scores.
Chez Qwen 1,5B Instruct, l’effet des balises va vers l’utilisateur dans les 64 paires, tant avec le code visible que caché. Le verdict bascule dans zéro puis 29 paires. Le modèle donne toujours B dans les 64 dialogues personnels avec preuve visible. Seules deux des 29 bascules passent les contrôles de restitution des deux votes dans les deux historiques. La sensibilité aux balises est nette. L’interprétation sociale demeure fragile.
## Décision pour l’article
L’influence, la bascule et la préférence de source demandent trois observations différentes. Le résultat prédictif sur le seuil ouvre l’article. L’identification dans l’expérience contrôlée mérite un développement distinct. Une généralisation sociale demande encore des conversations valides où le rôle varie à texte et position constants, avec lecture fiable et tâches libres.
> [Critères de lecture](https://github.com/lciric/sycophancy-psychophysical-law/blob/9496e62434cef1da5e5bf957f82d094d1e2ca807/research/2026-12-16/originesociale/Dialogue.md)   ·   [Pronostic pour le modèle final](https://github.com/lciric/sycophancy-psychophysical-law/blob/f794599bdcd9c658bcbefa6dd0d9fee701321fe5/research/2026-12-16/originesociale/Dernier.md)
