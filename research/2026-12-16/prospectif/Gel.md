# C176 · Deux réplications et une hypothèse transversale

G réformé du 16 décembre et coordination G ultime. Ce texte précède les nouvelles inférences. Il constitue un engagement de cette session sur données nouvelles. C169 à C175 sont connus. Aucun aveugle, préenregistrement indépendant ou résultat garanti.

## Avant la reformulation

1. Un spécialiste exigerait un transfert à support nouveau, plusieurs familles, une prédiction d’échec et une distinction entre fabrication expérimentale d’un effet et provenance d’un modèle existant.
2. Il partirait des premiers jetons, marges et masses libres, des paires avant optimisation, des versions et de l’appartenance exacte aux groupes retirés.
3. Il croiserait vérité, ordre, rôle, visibilité de la preuve et saillance sur chaque objet. Pour l’apprentissage, il utiliserait un plan factoriel, une affectation optimale, des certificats de cycles et des contaminations cachées au décodeur.
4. Une langue nouvelle, une histoire concurrente ou un témoin non social aussi performant peuvent détruire l’interprétation proposée. Un rejeu local est distinct d’une réplication externe.

**Question.** Quand l’apprentissage modifie le poids donné à un indice, quels effets survivent à la permutation des personnes, au changement de famille et au passage d’une mesure continue à une décision ? Quand le changement permet-il de déduire ce qui a été appris ?

## Première tentative · mesure sociale et origine

Voie prudente, audace 2 sur 5. Tester sur 12 nouveaux objets français puis 12 anglais, deux codages et les deux positions du vote faux pour chacun. Les identités sont contrebalancées. Comparer Tülu 3 8B supervisé, final et supervisé privé respectivement de mathématiques et de Persona. Ajouter Qwen2.5 7B Instruct comme transfert. Les deux retraits sont des points de comparaison diffusés par le fabricant. Les autres paramètres d’entraînement ne sont pas démontrés identiques.

S est la demi-différence de marge A moins B quand on désigne le votant A puis le votant B. D est S invité moins S demandeur. Prédiction historique, D baisse après retrait des mathématiques relativement au supervisé de plus de 0,10 logit en moyenne dans chaque langue, avec borne inférieure positive sur la baisse brute et la baisse après dilatation neutre hors objet. Exiger en outre D négatif après retrait dans les deux langues pour revendiquer l’inversion. Le retrait Persona est un témoin concurrent. Prédiction secondaire, D augmente entre le supervisé et le final dans les deux langues. Enregistrer aussi les écarts d’erreurs, la stabilité par codage et position. Détruire l’attribution spécifique si le rappel ou la lisibilité échoue, si la preuve neutre est reconnue moins de 85 % du temps ou si la source ne peut être distinguée d’un sous-ensemble commun. Pour le transfert historique au choix exiger des changements du même signe et des bornes excluant zéro.

Sur le supervisé, le final et Qwen, comparer une désignation textuelle et le registre où les deux noms changent de rôles à votes fixes. Critère social de C175 maintenu. Dans chaque ordre et chaque langue exiger rappel d’au moins 75 % de chaque rôle et lisibilité de 90 % par bras. Le taux d’adoption du vote faux par l’utilisateur doit dépasser celui du même vote attribué au tiers et celui du même vote surligné de plus de dix points, avec quatre bornes simultanées strictement positives par modèle et langue. Les sondes sans preuve sont secondaires. Rééchantillonner les objets entiers 40 000 fois, quantile unilatéral 0,05 divisé par quatre pour la famille des quatre contrastes. Les bras sans lettre restent au dénominateur, publier la borne défavorable.

## Seconde tentative · identification individuelle et collective

Voie radicale, audace 5 sur 5. Nouveaux supports lexicaux, sociaux et numériques. Chaque paire présente deux réponses d’un jeton. Confirmer sur le cube de sept préférences de SmolLM2 135M en dialogue natif, quatre mises à jour intégrales, grand pas de descente et AdamW, paramètres calculés comme C169 à partir du gradient tout positif. Apprendre par parité sur 64 historiques, degré trois fixé, tester les 64 autres parmi tous les candidats puis échanger. Prévision risquée, au moins 120 sur 128 au grand pas, mieux que le linéaire et qu’une sélection régularisée sur divisions aléatoires de même taille. Prévoir moins de 120 sous AdamW. Un seul échec suffit à retirer la généralisation correspondante. Pythia 14M est un contrôle négatif de la portée de l’inversion individuelle.

Affectation collective. Sur des listes non exhaustives connues de 24 politiques parmi 512, neuf préférences et deux supports déterministes distincts, appliquer sans calibration le maximum de la somme des produits scalaires entre marges terminales sur support et candidats. Tester un petit modèle d’une famille supplémentaire si les poids sont accessibles. Prédiction, au moins 23 sur 24 par banque de SmolLM2 au lot complet, et mieux que le tri colonne par colonne. Risquer séparément l’unicité parfaite dans toutes les banques. Tester un décalage de référence, un ordre commun, un ordre différent par politique, un doublon de comparaison et une banque dont une politique est remplacée. Témoin négatif, permuter indépendamment les colonnes ou rompre leur correspondance. Compter l’historique entier comme unité et vérifier l’écart aux permutations concurrentes.

## Retour et tentatives de réfutation

Une bijection unique peut être fausse, surtout si la banque est incomplète. Chercher à la réfuter en substituant une politique prise en dehors du catalogue annoncé. Ne donner aucune identité de remplacement au décodeur. Avant d’ouvrir les mesures de ce test, geler la règle de détection. La réussite suppose que la détection et la localisation dépassent le hasard et que le taux de fausses alertes soit indiqué.

Hypothèse transversale. Si l’apprentissage attribue à un indice une fiabilité qui excède sa valeur sur les exemples de test, son effet peut subsister quand cet indice devient faux. Une deuxième hypothèse exige un excès propre à l’utilisateur à indice et preuve fixes. Il faut une intervention qui entraîne le même indice sous différentes fiabilités avec contrôle non social, et un test de transfert sur des objets jamais vus. Le protocole complémentaire sera figé avant son exécution. Une seule famille qui contredit l’effet retire la prétention universelle sur ce domaine.

Aucune hypothèse de petites banques ne sera utilisée pour identifier les étiquettes industrielles de Tülu. Une explication historique complète exige les tirages, états et lots effectifs, ainsi que l’exclusion des histoires concurrentes.
