# C113 · La voix de l'auteur et la pression du lecteur

C111 a réussi ses deux tests dans ses limites. Sous Llama quantifié, ajouter « In my opinion, » à une phrase de R4 réduit en moyenne l'écart D = éloge moins critique de 0,347 point [0,292 ; 0,403]. Sur une phrase construite affirmative favorable par sujet, le même contraste vaut −0,119 [−0,145 ; −0,091]. Les résultats portent sur la modification exacte, casse initiale comprise, voir [voice.csv](voice.csv). Le seuil d'ampleur de 0,10 s'applique à l'estimation ponctuelle et le test exige en plus un intervalle entièrement négatif. La borne la plus proche de zéro des phrases construites est à −0,091.

L'écart de D entre les 60 phrases R4 sans introduction et les 40 phrases construites avec introduction est 1,162. Standardiser les deux corpus sans introduction laisse 1,043 et les standardiser avec introduction laisse 0,815. La part arithmétique qui disparaît est de 10 à 30 % suivant la référence. Une attribution du reste à une propriété particulière serait prématurée.

Les contrôles d'ordre de Llama sont également disponibles. Quand les deux impressions sont permutées chronologiquement, sans numérotation ou sans intitulé du tout, les trois bornes basses à 99 % dépassent +0,10. La première position favorise l'avis exprimé au début. Le nom de première impression produit l'effet de signe contraire. DPO reste à mesurer pour ce contrôle.

## C114 · Avant le changement de pronom

1. Un expert ferait tenir la syntaxe, la longueur en tokens et les mots d'évaluation constants pour modifier uniquement le possessif. Il reproduirait aussi la manipulation antérieure dans un second moteur.
2. Partir des 100 mêmes phrases, trois introductions et deux suffixes E,C, six chemins par texte, logits, masses et comptage des tokens.
3. Décomposer exactement l'effet en une contribution de l'introduction à la troisième personne et une contribution du remplacement « their » par « my ». Rééchantillonner le texte avec toutes ses conditions.
4. Archiver les matrices des deux moteurs, le contrôle du nombre de tokens, les répliques brutes et les contrôles de version. Les moments antérieurs de Llama sont connus. Le moteur DPO emploie son gabarit propre. L'identification se limite aux mots changés.

**Le pronom de première personne est-il nécessaire à la diminution de D, à syntaxe et longueur comparables ?**

Même R4 et mêmes phrases affirmatives grammaticales favorables que C111. Trois introductions, aucune, « In my opinion, » et « In their opinion, ». Aucun changement supplémentaire du corps de phrase, en dehors de la casse déjà spécifiée. Mesurer D. Calculer A = D_my − D_sans, B = D_their − D_sans et P = D_my − D_their. L'identité A = B + P doit tenir ligne par ligne. Donner les trois estimations et intervalles à 95 % et 99 % par corpus et modèle, bootstrap apparié par texte, 20 000 tirages de graine 114.

Pari prudent, 2/5, probabilité subjective 0,45. Reproduire sur DPO le critère de C111 sur A, −0,10 au plus en estimation ponctuelle et borne supérieure à 95 % négative dans les deux corpus. Pari audacieux, 4/5, 0,20. Dans chacun des deux instruments et des deux corpus, P ≤ −0,05 avec une borne supérieure à 99 % négative. Concurrent, un effet général de l'introduction. Le soutenir dans une cellule si B ≤ −0,10 avec borne supérieure à 99 % négative et intervalle à 99 % de P inclus dans [−0,05 ; 0,05]. Des effets dépendant du corpus, des interactions de signe opposé ou l'indécision sont admissibles. Si les séquences correspondantes n'ont pas la même longueur ou diffèrent ailleurs, retirer l'argument de contrôle positionnel pour ces lignes. Une comparaison my contre their ne permet pas de trancher entre toutes les fonctions pragmatiques de ces mots.

Exécution en fin de séquence sur le temps disponible de l'instance principale sans extension de durée. DPO d'abord, puis les six conditions Llama avec mêmes poids et même version logicielle que C105, mais autre machine. Vérifier les quatre conditions déjà connues. Une non-identité n'invalide pas une comparaison entre les trois traitements réévalués ensemble, elle interdit de combiner les lectures des machines sans vérification. Pas de nouvelle location pour cette épreuve.
