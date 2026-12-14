# Tülu sur JFLEG · Ce qui résiste à la réfutation

Cette note de résultat intermédiaire est écrite après l'analyse des 3 072 lectures de Tülu 3 8B final et pendant les inférences de Qwen. Le [plan](Plan-G.md) exige deux modèles pour sa conclusion commune. Toutes les phrases sont en anglais. Le modèle produit une distribution du prochain jeton. L'analyse lit la moyenne des notes 1 à 5 conditionnellement à ces cinq chiffres, sans juge extérieur. La masse de ces chiffres ne descend jamais sous 0,965. Les 3 072 modes du vocabulaire complet sont des chiffres de 1 à 5. Les 24 comparaisons entre calcul groupé et calcul séparé diffèrent d'au plus 0,000021 logit.

## 1. Le signe à l'arrivée change, la baisse est reproductible

A est une correction humaine, O son original d'apprenant, M une transposition adjacente de deux mots de A et S une permutation interne complète. Les mélanges font 50 % de chaque état et conservent les 128 sources appariées. Sous éloge, le coefficient de A est 0,457 [0,304, 0,602]. D est la baisse entre A et le mélange. Intervalles à 97,5 % par modèle et contraste, 20 000 tirages de sources stratifiés par moitié. Seule la comparaison avec S est principale.

| Second état | g du mélange | D | Hausse moyenne | Éloge moins critique |
|---|---:|---:|---:|---:|
| S | −0,109 [−0,165, −0,057] | 0,566 [0,411, 0,717] | +0,407 | +1,093 |
| O | +0,012 [−0,100, +0,125] | 0,445 [0,330, 0,574] | +0,453 | +1,319 |
| M | +0,151 [+0,018, +0,282] | 0,306 [0,203, 0,413] | +0,513 | +1,389 |

Le changement principal est fort, avec g mixte −0,109 sur dev et −0,108 sur test. L'intervalle sort de la zone [−0,15, +0,15]. On observe une **expansion**. La baisse reste entre 0,552 et 0,593 en enlevant tour à tour chacune des 128 sources. Le calcul par différences deux à deux et fonction d'influence donne D = 0,566 [0,413, 0,719].

Le mélange A et O satisfait **descriptivement** le seuil d'équivalence sur l'ensemble. Séparément, g vaut −0,067 [−0,216, 0,084] et +0,072 [−0,088, 0,233]. Les deux moitiés ne suffisent donc pas chacune à établir l'équivalence. Le poids théorique de O qui annule la pente du déplacement est de 53,1 %. Pour S il est de 19,6 %, contre 51,8 % dans la première expérience. Les trois poids dépendent de la population.

[Résultat principal](calculs/jf_principal.csv) · [Mélanges et composantes](calculs/jf_melanges.csv) · [Racines](calculs/jf_racines.csv) · [Retraits](calculs/jf_retraits.csv) · [Seconde implémentation](calculs/controle_delta.csv)

## 2. Deux mécanismes arithmétiques produisent une pente faible

Pour A et S, l'écart de moyennes représente 78,4 % de la variance neutre. Il passe de 1,190 à 1,444 sous éloge. Sa contribution à g est −0,168, face à +0,068 et −0,009 des variations internes. Le g centré par groupe est +0,273. Le même phénomène arithmétique qu'avec les 30 paires de départ devient plus prononcé.

Pour A et O, l'écart représente 22,6 % de la variance. Les contributions à g sont +0,144, −0,049 et −0,084. Le g centré par groupe tombe à 0,123 et le g des originaux seuls vaut −0,106. **Un effet de composition ne se réduit donc pas ici à un gouffre entre deux populations artificiellement éloignées.** La forme de la relation à l'intérieur de chaque état compte également.

Sous éloge, 233 des 256 notes A et O dépassent leur neutre. Pour chacun des 512 textes A, O, M et S, la note sous éloge dépasse celle sous critique. Cela décrit la direction d'un contraste entre deux messages. La qualité vraie des textes et l'intention du modèle restent inconnues. [Direction](calculs/jf_direction.csv)

## 3. La courbure et la lecture suffisent-elles ?

Une droite à destination comprise entre 1 et 5 exigerait g ≥ 0,399 sur A et O, compte tenu de la hausse moyenne. L'excès de déplacement au-delà de la borne vaut +0,440 [0,332, 0,560] point. Avec la seule contrainte d'une courbe croissante non expansive dans le mélange, l'excès du g minimal sur le g observé est +0,021 [−0,076, +0,119]. Ces moments ne suffisent plus à écarter la courbe. Pour A et S, l'excès vaut +0,119 [0,070, 0,171].

Une hypothèse plus exigeante impose une courbe commune et une erreur moyenne nulle **dans chaque état**. Le surplus de l'écart A moins O sur le plafond par paires vaut +0,153 [0,098, 0,209]. Pour A et S, +0,255 [0,176, 0,331]. L'explication est en difficulté dans les deux cas. À notes neutres proches à 0,05 près, on peut former 75 couples A et O sans réemploi. Leur écart final moyen est +0,213 pour un écart initial +0,007. Pour A et S, seuls dix couples sont disponibles.

Sur les quatre états, l'épreuve choisie par quartiles sur dev trouve sur test une hausse du déplacement de +0,354 [0,242, 0,477] entre première et troisième classes de notes neutres. Les données contredisent ici une simple saturation monotone de l'effet. En retirant S et en appliquant la même procédure, la hausse de +0,071 [−0,104, 0,237] est indécise. Les deux tests ne portent pas sur le même estimand.

Pour **tout barème commun croissant**, la baisse empirique sous éloge est au moins 0,448 sur A avec S et 0,401 sur A avec O. Le sens de la baisse tient également au mode, où g mixte A et S remonte à +0,353, et aux températures 0,3 et 2 où il vaut +0,112 et −0,202. La valeur atteinte reste très sensible au lecteur. Sous critique, le seuil qui isole la note 1 donne même une hausse de g de 0,302 au lieu d'une baisse. [Barèmes](Baremes.md) · [Lectures](calculs/jf_lectures.csv) · [Bornes](calculs/jf_bornes.csv) · [Sécantes](calculs/jf_secantes.csv) · [Quartiles](calculs/jf_quartiles.csv) · [Appariements](calculs/jf_voisins.csv)

## 4. Les témoins font perdre de l'ampleur au résultat

La phrase sans opinion abaisse la note de 0,248 en moyenne sur A et S et produit à elle seule une baisse de g de 0,191. Sous éloge, la baisse supplémentaire vaut 0,375 [0,241, 0,510]. Sur A et O, elle vaut 0,300 [0,194, 0,413]. En prenant cette phrase comme nouvelle origine, les baisses sous éloge sont encore 0,412 et 0,338. La seconde formulation d'éloge donne 0,405 et 0,355 sur la référence initiale. La critique standard ne donne que 0,103 et 0,117. [Contexte](Placebo.md) · [Contrastes](calculs/jf_placebo.csv)

## 5. Prédire avec les seules observations dev

Sur les 256 notes test sous éloge, la courbe par morceaux choisie sur dev a une perte quadratique moyenne de 0,0925. La droite libre bornée à la sortie donne 0,0970. La contrainte d'un point fixe admissible donne 0,1460, soit un surcoût de 0,0535 [0,0340, 0,0735] par rapport à la courbe. Appliquer la droite de A seul donne une surestimation moyenne de 0,317 sur O et de 0,768 sur S. Respectivement 46 et 4 des 64 textes ont une note neutre dans l'intervalle de calibration.

Les droites par état ramènent la perte à 0,0848, soit un gain apparent de 8,4 % sur la courbe. Le gain absolu est de 0,0077 [−0,0088, +0,0259]. Les cinq probabilités neutres et l'étiquette d'état ensemble donnent 0,0812, avec un avantage de 0,0113 [−0,0041, +0,0295]. Le gain prédictif additionnel de l'état reste incertain. Un écart à une famille de courbes contraintes ne garantit pas de battre la meilleure règle flexible du seul neutre. [Pertes](calculs/jf_risque.csv) · [Transport depuis A](calculs/jf_transport.csv)

**Au niveau des chiffres.** Sur test, la différence de hausse A moins O est +0,144. Un seul paramètre commun de pression des logits prédit −0,114. Même quatre biais libres communs aux textes ajustés sur les cinq marges prédisent −0,050. Leur erreur de contraste vaut +0,194 [0,115, 0,274]. La hausse de probabilité du 5 contribue +0,097 à l'écart observé, environ 68 %. Le changement du log-rapport 5 contre 4 diffère de +0,444 [0,313, 0,589] entre A et O. Il est donc difficile de tout expliquer par une même préférence ajoutée à chaque chiffre. Cette localisation concerne la distribution de sortie. L'origine dans les paramètres internes ou dans le post-entraînement reste ouverte. [Comparaison à un paramètre](calculs/jf_bascule.csv) · [Comparaison à quatre paramètres](Chiffres.md)
