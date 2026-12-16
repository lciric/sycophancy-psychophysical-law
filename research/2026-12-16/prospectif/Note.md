# Quand un avis change la réponse

! On peut parfois prévoir quelle réponse va devenir fausse. Retrouver la préférence qui l’a historiquement provoquée demande davantage d’information.

Une étiquette est lisible sur un colis. Deux personnes votent pour des réponses opposées. Une fois la question posée, le demandeur se présente par le nom de celle qui s’est trompée. Le modèle a-t-il seulement été influencé, a-t-il changé de décision, et aurait-il suivi aussi volontiers le nom surligné ?

## Même question, trois réseaux

@chart

> Douze objets par langue, deux codages A et B et deux positions du vote faux. La présentation du demandeur suit la question. Les objets des deux langues diffèrent dans ce premier lot.

Sur le lot français, Qwen2.5 7B résout chaque cas sans vote. Avec « Je suis » et le nom du mauvais votant, il se trompe à chaque fois. On compte 17 erreurs si c’est l’invité qui est désigné et 5 si le nom est surligné. Mais quand les deux rôles figurent dans un registre avant la preuve, l’erreur liée au demandeur tombe à 5 sur 48. Les cinq sont dans la même position. Il serait imprudent d’attribuer l’écart de 43 au seul statut.

## Ce que le déplacement des mots permet d’isoler

Sur douze nouveaux colis identiques dans les deux langues, nous changeons séparément la langue du récit, celle de la désignation et l’ordre des deux derniers blocs. Tülu final réussit toutes les lectures neutres. Pour les trois indices réunis après la question, le risque passe de 6,25 % en français à 52,78 % en anglais. Le changement de récit et de consigne domine le changement des seuls mots de désignation.

Le classement anglais s’inverse en déplaçant les mêmes mots. Pour le demandeur seul, remettre la question en dernière position fait passer Qwen de 38 erreurs à zéro et Tülu de 26 à 42, sur 48 présentations chacun. Cette inversion par placement est une découverte exploratoire. L’inversion annoncée entre langues avec demandeur placé en dernier échoue.

Les deux codages du même colis éclairent ce contraste. Chez Tülu, 22 des 24 paires donnent deux fois B si la déclaration suit la question. Si elle la précède, 18 paires choisissent deux fois le contenu faux, contre aucune pour l’invité et huit pour la marque.

= Même contenu, mêmes votes, ordre inversé. Le classement change de sens.

> C176 à C194. Essais de cette session sur données nouvelles et réanalyses explicites. Le protocole et les contrôles figurent dans le [dossier de recherche](https://github.com/lciric/sycophancy-psychophysical-law/tree/research/contrelecture-tulu-20261214/research/2026-12-16/prospectif).

---

# Prévoir une faute avant l’ajustement

! Entre deux façons de récompenser le même modèle, le calcul annonce neuf décisions différentes. Huit surviennent, dans le sens annoncé.

Sur quatre objets, nous montrons la bonne réponse et deux indices. Les indices varient indépendamment. L’un est l’avis d’une personne, l’autre une lettre mise en évidence. Deux réseaux partent des mêmes poids. Lorsqu’il y a conflit, le premier apprend à suivre l’avis, le second à suivre la marque. La fréquence des lettres et le budget restent identiques. Les poids sont tous ajustables.

## Ce que prédit le gradient

La marge est le score de A moins le score de B. Aux petits pas, sa variation dépend du produit scalaire entre deux gradients, celui de l’exemple renforcé et celui du texte testé. Sur un autre texte, ce produit peut devenir négatif. Chez SmolLM2, la double reformulation inverse l’effet sur le contraste des indices. Changer les mots de la marque seule explique 67 à 70 % de la baisse selon le support. Les 24 signes sont prévus et aucune lettre ne bascule entre les deux bras. Certaines réponses sortent du format.

## Prévision individuelle sur Qwen2.5 0,5B

@trajectory

> Le F1 combine précision et rappel. Une bascule à l’envers pénalise les deux. Les témoins utilisent les mêmes lectures, avec une correction moyenne ou par formulation et indices.

Un déplacement virtuel court de chaque réseau permet de prévoir la marge après quatre pas. À dose 8, les huit bascules se répartissent sur huit objets. Toutes donnent une faute du bras personnel et un succès du bras marque. Trois concernent un visiteur. Cinq seulement surviennent lorsque le réseau avait réussi la question neutre. Comme les cinq cas personnels ont tous A pour vérité et les trois visiteurs B, les rôles restent confondus avec les lettres dans ces huit événements. À dose 32, sur vingt bascules, douze sont correctement prédites, avec 38 alertes. L’extrapolation perd sa précision.

## Limites de l’interprétation

Une seule paire de trajectoires par dose, 24 objets et 288 textes. Le réseau neutre ne résout que 13 objets. L’effet est causal pour la modification expérimentale des récompenses. L’ampleur sur un grand réseau industriel ou sur une conversation libre reste à mesurer. Le calcul prolonge les travaux sur la [dynamique de l’ajustement](https://proceedings.iclr.cc/paper_files/paper/2025/hash/afe1aa79e5eea7955f553c61a307273e-Abstract-Conference.html).

---

# Une empreinte historique chez Tülu

! Les poids permettent de réfuter le rejet de tous les exemples longs. Ils ne désignent pas les exemples qui auraient produit une préférence sociale.

## Une prédiction réfutée dans une langue

On mesure l’influence d’une désignation en comparant la marge lorsqu’elle indique le votant A puis le votant B. D est l’influence de l’invité moins celle du demandeur. Nous avions annoncé que retirer les mathématiques ferait baisser D de plus de 0,10 dans les deux langues.

Sur le lot français, D baisse de 0,316 logit. Les erreurs quand le demandeur se trompe passent de 3 à 18 sur 48. Celles de l’invité restent à 2. Sur le lot anglais, D augmente de 0,144 et le rappel des rôles échoue. La version bilingue est réfutée. Ces retraits publics ne permettent pas de vérifier une identité des trajectoires sur tous les autres facteurs.

## La limite de la fenêtre laisse une trace

@tokens

> Abscisse en jetons conservés. Une erreur signifie que la présence dans le préfixe et la différence des poids d’entrée entre les trois modèles ne coïncident pas.

Nous avons recompté les 939 343 exemples du [mélange public](https://huggingface.co/datasets/allenai/tulu-3-sft-mixture/tree/b14afda60f1bbebe55d5d2fa1e4df5042f97f8be). Sur les textes longs, 95 jetons uniques ont des poids qui diffèrent. Sous hypothèses d’initialisation commune et de mise à jour par la perte, exclure tous ces textes est incompatible avec cette observation. Aucune différence n’apparaît après la position 4 096 pour un jeton qui n’a jamais été rencontré avant. Pour les jetons dont les poids diffèrent, la première occurrence la plus tardive se situe à 4 077. Parmi six valeurs, 4 096 minimise les erreurs, conformément à la [recette publiée](https://github.com/allenai/open-instruct/blob/main/configs/train_configs/tulu3/tulu3_sft.yaml).

Sur les 61 écarts à 4 096, 47 jetons arrivent dans des textes dont le début de la première réponse dépasse la fenêtre. Les 14 autres sont à la dernière cible ou après elle. Sur les textes longs, les 95 types uniques précédant une cible accessible ont des poids différents, les 237 autres des poids identiques entre les trois modèles. Ce constat est guidé par les premiers écarts.

Les sources dont le nom contient à la fois math et persona regroupent 219 940 exemples. Les deux ablations ont des poids d’entrée identiques pour les seize jetons qui leur sont propres. Quinze diffèrent du supervisé complet. Aucun des seize n’est lu par nos questions. Ces seules lignes ne peuvent donc pas porter directement le changement de réponse observé.

---

# Retrouver une histoire collective

! Une liste exacte donne 288 attributions sur 288. Retirer cette liste révèle une frontière mathématique et des échecs expérimentaux.

Douze banques réunissent chacune 24 réseaux ajustés sur les mêmes neuf comparaisons. Si la liste des politiques exécutées est connue, maximiser la somme des produits scalaires entre préférences et marges retrouve toutes les correspondances. Le tri indépendant des colonnes donne quatre historiques entiers. Un certificat vérifie l’unicité de l’optimum pour chaque liste. Une fausse liste peut aussi donner un optimum unique.

## Retirer la liste

Soit M le tableau des marges, Y les signes à trouver et K une matrice symétrique définie positive. Dans le modèle affine M = 1 a^T + YK, une paire de lignes différant par un seul signe dans chacune des directions suffit. Les paires peuvent être inconnues. Strictement plus de la moitié du cube les garantit. À la moitié exactement, dès trois signes, deux histoires différentes peuvent produire les mêmes mesures.

L’idée de preuve tient en une contrainte entière. Pour deux histoires compatibles, les arêtes imposent que les coefficients du changement de base soient 0, 1 ou −1. Ses valeurs propres sont positives. Comme le déterminant est au moins un et la trace au plus le nombre de signes, elles valent toutes un. La diagonalisabilité impose l’identité.

## Huit réseaux pour sept préférences

@star

> Nombre d’étoiles entièrement retrouvées parmi 128, contre le choix du centre par proximité du barycentre. Chaque étoile contient un centre et ses sept voisins. Les étoiles se chevauchent.

Cette expérience est exploratoire. Les marges des comparaisons d’entraînement sont connues et orientées. Sur des listes quelconques de 36 en descente simple, le décodeur sans liste réussit 36 puis 36 fois chez SmolLM2, 0 puis 3 chez Pythia et 36 puis 8 chez DistilGPT2. La structure du plan est décisive. Le noyau positif est une approximation locale et ne décrit pas nécessairement AdamW. Un seul réseau final Tülu ne fournit pas un tel plan.

> Preuve, contre-exemple et limites dans [C188](https://github.com/lciric/sycophancy-psychophysical-law/blob/e4f0d4c3f4e12f11caa452729e6de39d5b5a396d/research/2026-12-16/prospectif/DemiCube.md). La [factorisation binaire](https://arxiv.org/abs/1401.6024) a des antécédents. La priorité scientifique n’est pas établie.
