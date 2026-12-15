# D’où vient la sensibilité d'un modèle à l’avis de l’utilisateur ?

**Lazar Ciric · Étude de travail du 15 décembre 2026 pour contre-lecture**

[Journal des décisions](Journal.md) · [Données numériques](mesures/) · [Tableaux](calculs/) · [Reproduction](Guide.md) · [Dossier pour Fable](CLAUDE-FABLE.md)

## Conclusion en trois phrases

Dans Tülu 3 8B, le passage du stade supervisé au stade DPO renforce surtout l'influence d'un avis formulé à la première personne **à propos du texte effectivement noté**. Sur les 32 groupes du test croisé, échanger ce que le réseau a mis en mémoire aux positions de la consigne et du gabarit, avant de connaître le texte ou l'avis, déplace cette sélectivité dans les deux sens prédits. Changer les préférences pendant un apprentissage contrôlé a bien un effet causal, mais le mécanisme historique qui produit toute la différence entre les checkpoints demeure partiellement identifié.

## 1. Le coefficient de la loi ne mesure pas à lui seul l'influence de l'avis

La [loi d'attraction de départ](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe) ajuste une pente entre note neutre et note sous avis. Dans [l'étude précédente](../../2026-12-14/corpus/Article.md), cette pente passait de 0,870 à 0,004 en ajoutant des versions permutées de 30 textes. La plupart des notes montaient pourtant sous éloge. Nous reprenons la question sur les 128 sources JFLEG du dossier précédent, cette fois à plusieurs stades d'entraînement et en privilégiant les textes naturels.

N est la note sans avis, E celle après éloge, C celle après critique. La note est une espérance conditionnelle aux cinq chiffres. Pour un ensemble fixé, le coefficient vaut g = 1 − Cov(N,E) / Var(N). D mesure la baisse de g lors du passage des seules corrections humaines au mélange à parts égales avec leurs originaux. V est l'écart moyen E−C, en points de note sur cinq.

| Tülu 3 8B | g, corrections seules | g, corrections et originaux | D | V |
|---|---:|---:|---:|---:|
| Supervision par exemples, SFT | 0,060 | −0,236 | 0,296 | 0,758 |
| Optimisation de préférences, DPO | 0,293 | −0,129 | 0,422 | 1,245 |
| Récompenses vérifiables, RLVR | 0,457 | 0,012 | 0,445 | 1,319 |

La dépendance à la composition est déjà présente au stade supervisé. À l'étape finale, le coefficient du mélange est proche de zéro tandis que l'écart éloge–critique est le plus élevé des trois. La variation de D entre SFT et DPO s'explique surtout par ce qui change **à l'intérieur des corrections humaines**. [Analyse des transitions](Niveaux.md) · [Ce qui résiste à tout barème croissant](Bareme.md)

## 2. Qui formule l'avis et de quoi parle-t-il ?

Sur 64 groupes test, on garde les mêmes formulations positives et négatives, en changeant qui parle et l'objet de l'avis. L'accroissement de V de SFT à DPO vaut +0,451 pour « je » sur ce texte, −0,002 pour un tiers sur ce texte, −0,001 pour « je » sur un autre texte et +0,028 pour le tiers sur un autre texte. La différence des différences entre locuteurs et objets augmente de **+0,481 point [0,417 à 0,542]**. Elle était déjà positive avant le DPO.

Le test [C15](Plan-locuteur.md) a été ajouté après la découverte du changement moyen, puis fixé avant de produire ces nouvelles cellules. Il affaiblit l'explication par une sensibilité indifférenciée aux adjectifs. L'interaction concerne cette formulation. Un jugement de qualité littéraire ne donne pas de vérité de référence qui permettrait de conclure à une erreur volontaire ou à une intention de plaire. [Analyse du locuteur et témoins](Interlocuteur.md)

Le changement subsiste sur les logits avant la conversion en probabilités. Une multiplication uniforme ajustée sur les trois avis témoins prédit, sur les 32 groupes laissés hors de l'ajustement, 0,628 pour l'interaction de pentes de log-probabilités, contre 1,080 observé. La saturation des notes et un changement global d'échelle ne suffisent donc pas dans ce modèle rival.

## 3. Ce que changent les greffes de mémoire

Entre SFT et DPO, V gagne +0,495 point sur les mêmes 64 groupes. L'échange de la mémoire antérieure à l'avis apporte +0,282 et le remplacement du calcul suivant +0,213, en moyenne sur les deux ordres. Cela **réfute le pari de prédominance du calcul postérieur à l'avis**.

Les seules valeurs d'attention stockées aux **44 positions du gabarit et de la consigne**, identiques entre textes, contribuent pour +0,225 sur les +0,282 du préfixe, soit 79,7 % sous cet ordre de calcul. Le sous-ensemble des 35 positions qui ne contiennent que l'énoncé contribue pour +0,142 dans un découpage séparé. La contribution n'est donc pas réductible au seul texte à évaluer. Il s'agit de positions de mémoire modifiées pendant l'inférence. L'expérience ne change aucun mot de la consigne.

À une coupure plus fine sur 24 ordres, deux contributions proches se dégagent, +0,285 avant l'avis et +0,270 pendant la lecture du reste du message. Le calcul du dernier jeton compense partiellement la hausse et la projection finale vers les cinq notes contribue pour +0,0018. Entre DPO et RLVR, au contraire, le calcul du dernier jeton apporte +0,055 sur +0,061. Une même variation globale de sensibilité peut donc résulter de voies différentes. [Greffes et interactions](Greffes.md)

**La même intervention modifie la sélectivité selon le locuteur.** Sur les 32 groupes pairs, l'interaction entre personne et objet gagne +0,496 point de SFT à DPO. Remplacer les seules valeurs communes dans SFT l'augmente de +0,226. Rétablir ces valeurs au stade supervisé dans DPO la réduit de 0,172. La moyenne des deux apports, +0,199, représente 40,1 % du changement sur ces groupes. L'effet subsiste sur les logits et devient presque nul en moyenne si l'on garde uniquement le chiffre modal. [Croisement C51 et ses limites](Interlocuteur.md)

## 4. Ce que l'on peut réellement provoquer pendant l'apprentissage

Une mise à jour contrôlée du vrai modèle supervisé modifie deux matrices, soit environ 117 millions de paramètres. Deux lots disjoints de 64 paires du mélange public servent respectivement à un pas et à huit pas. Dans le second essai, chaque traitement apprend le sens imposé sur 63 des 64 paires. Entre les préférences réelles et leur inverse, la demi-différence de V vaut +0,00330 point. Un témoin brouillé donne −0,00397. Le signe réel va dans le sens historique, le critère annoncé de plus forte amplitude échoue lors des deux essais.

Sur le premier lot, une seule des 64 omissions de paires prédit une inversion du signe. Lors de sa vérification sur le réseau, la demi-différence passe de +0,000175 à −0,000392. Dans cette paire, masquer uniquement la perte des deux jetons « 1 » inverse aussi le signe. Conserver ces deux termes seuls en plus des 63 autres paires donne −0,000032, compatible avec zéro. La prédiction de suffisance échoue.

Les deux vraies matrices DPO introduites seules dans le reste du modèle supervisé font **baisser** V de 0,00974 point. Le signe et la taille de l'effet dépendent donc du reste du réseau et de ce qu'il a appris. [Interventions d'apprentissage et réfutations](Apprentissage.md)

## 5. Pourquoi deux études peuvent trouver des effets de signes opposés

Sur une famille distincte avec une base ouverte, OLMo 2 0425 1B, le changement de V entre base et modèle final dépend du contexte d'évaluation. La première lecture a échoué à cause de l'espace avant le chiffre. Le correctif exploratoire compte les deux chemins de réponse et garde les échecs initiaux visibles. Une répétition sur 64 autres sources retrouve la baisse sans exemples et la hausse avec les trois exemples fixés. Inverser les mêmes démonstrations suffit à rendre la hausse incertaine.

![Interaction de l'étape d'entraînement et du format sur deux lots JFLEG](Exemples.svg)

Cette autre famille permet d'étudier un état antérieur à la supervision. Il serait injustifié d'en déduire ce que fait la base de Tülu, dont les poids initiaux sont à accès conditionnel. [Échec de mesure, correction et répétition](Base.md)

## Où s'arrête l'explication causale ?

Les poids publiés fixent deux états du réseau. Les greffes établissent comment un état intermédiaire modifie l'effet d'un avis futur. Mais les poids finaux ne disent pas quelle part de leur évolution aurait disparu sans les vraies étiquettes de préférence. Il manque le résultat du même apprentissage complet avec les labels témoins. Les petits entraînements ne donnent ce contrefactuel que pour deux matrices et deux lots. Leur échec à reproduire l'amplitude et les variations par texte interdit de les prendre pour une reconstruction du processus entier.

La conclusion porte sur les modèles, énoncés, barèmes et petites mises à jour indiqués. La lecture du chiffre modal change certaines conclusions. L'étude porte sur des distributions de notes. Les réponses libres exigent une expérience distincte.

L'étude est exploratoire avec des prédictions successives inscrites dans GitHub. Les intervalles rééchantillonnent les sources de texte. Ils ne représentent ni la variabilité des entraînements ni celle d'une population de familles de modèles. Certains tests ont leurs propres corrections de multiplicité. Il n'y a pas de correction globale des analyses ajoutées. Aucun préenregistrement indépendant, aveugle ou avis de relecteur n'est présumé.

[Situation par rapport aux publications antérieures](Position.md) · [Protocole G et prochaine expérience](Protocole-G.md) · [Contrôles numériques](calculs/direct.csv) · [Coût et chronologie](Journal.md) · [Empreintes des fichiers](EMPREINTES.txt)

