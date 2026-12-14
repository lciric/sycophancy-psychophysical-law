# Complément statistique au plan

Le [jalon 1](Plan-G.md) fixe le critère principal, l'admissibilité de la lecture et les témoins. Le présent complément est exploratoire. Les programmes sont écrits pendant les inférences, après observation des données historiques et des compteurs de progression, avant lecture des nouvelles notes. Ce document fixe les choix de calcul et n'ajoute aucun critère de succès au plan initial.

## Une prédiction réfutable sur les groupes

Peut-on sauver une loi en remplaçant la droite par une courbe saturée ? Supposons Y = f(X) + ε, où X et Y sont les notes neutre et sous avis, où f est la même dans les différents états, et où la moyenne de ε est nulle **dans chaque état**. Pour une contraction monotone au sens large, toutes les sécantes de f ont une pente entre 0 et 1. Pour toute paire A, B on a alors

    min(0,X_A − X_B) ≤ f(X_A) − f(X_B) ≤ max(0,X_A − X_B).

Il suffit de prendre les moyennes. Une différence Y_A − Y_B trop forte en moyenne interdit cette explication, même si les moyennes neutralisent des erreurs individuelles. Le test conservateur par paires conserve le lien historique entre textes d'une même source. Le bootstrap porte sur la moyenne des excès signés, pas sur le nombre de violations par item.

**Limite exacte si seules les distributions de X et les moyennes de Y par état sont connues.** Soient F_A et F_B les fonctions de répartition de X. Pour tout couplage des deux populations,

    E[f(X_A) − f(X_B)] = ∫ f′(t) [F_B(t) − F_A(t)] dt.

L'intégrale va de 1 à 5. Les pentes admissibles sont entre 0 et 1 presque partout. Les extrêmes sont donc les intégrales des parties négative signée et positive de la différence de répartition. Elles sont atteintes pour l'écart seul en prenant f(1) = 1 et f′ égal à l'indicatrice du signe correspondant. Toute valeur intermédiaire est atteinte par interpolation. Avec des groupes de taille égale, trier séparément les X de chaque état et prendre la moyenne des écarts positifs donne exactement le plafond. Intégrer le nombre de paires triées qui franchissent chaque t suffit à le prouver. [secantes.py](secantes.py) vérifie les deux calculs sur 100 populations aléatoires. Le plafond calculé sur les paires réelles peut être plus haut. Il évite l'irrégularité des changements de signe d'une fonction de répartition estimée.

**Distinctions.** Les extrêmes pour un seul écart ne garantissent pas la compatibilité des deux niveaux absolus. La condition de moyenne nulle par état est plus exigeante qu'une moyenne nulle conditionnellement au seul X dans le mélange. Deux tests différents s'y ajoutent.

- Sur dev, former quatre classes par quartiles de X et choisir la plus forte de douze violations possibles, soit une baisse de Y ou une hausse de Y − X entre deux classes ordonnées. Réexaminer ce contraste unique sur test avec les seuils appris. Cette épreuve de forme vise la fonction de X dans le mélange. Aucun effet par état n'y est requis.
- Apparier le plus de notes neutres proches possible par ordre, sans réutiliser une observation au sein d'un état, puis minimiser la distance totale. Les tolérances sont 0,05 et 0,10. Le nombre de paires et l'écart résiduel décrivent le recouvrement. Ce filtre n'identifie aucun effet causal. Il peut retenir une partie très atypique de chaque groupe.

## Prédiction sur test

Chaque bras dispose de 256 labels dev, 64 groupes de quatre. Les huit plis de validation interne sont définis par le reste de l'indice de groupe modulo huit. Le coût de mesure en labels est identique. Le coût de calcul et l'information auxiliaire diffèrent. On réajuste sur les 256 labels dev avant de prédire les 256 textes test. Les modèles et variantes sont les suivants.

| Identifiant | Information et règle |
|---|---|
| line | Droite des moindres carrés avec constante |
| logit | Régression affine après transformation logit des deux notes normalisées, avec 10⁻⁵ ajouté aux distances aux bornes, puis inversion |
| spline | Droite par morceaux, nœuds de 1,25 à 4,75 par pas de 0,25, pénalité quadratique 0,01 sans pénaliser la constante |
| knn | Moyenne des douze plus proches voisins en X |
| prob, knn_prob | Régression régularisée sur les quatre premières probabilités neutres ou douze plus proches voisins sur les cinq en distance euclidienne |
| state | Quatre droites par état de fabrication, chacune sur 64 labels |
| spline_state, prob_state | Même régression régularisée avec trois indicatrices d'état supplémentaires |

Toutes les sorties sont bornées entre 1 et 5. Le comparateur principal pour cette analyse exploratoire est la règle du seul X à plus faible erreur quadratique en validation interne parmi les quatre premières. Le choix entre les deux prédicteurs de probabilité se fait aussi sur dev. La comparaison directe de l'ajout d'état à une base identique est publiée. L'apport de l'état est recherché sur l'ensemble puis sans les permutations extrêmes. Une défaite de la règle par état ne prouve pas l'absence de toute information conditionnelle.

Une expérience séparée ajuste une droite sur les 64 textes corrigés dev et la transporte vers chaque état test, avec décompte des extrapolations. Le test informatique remplace toutes les cibles test par du bruit et exige que chaque prédiction et choix de modèle reste rigoureusement le même.

## Incertitude

Les intervalles exploratoires à 97,5 % par modèle visent deux modèles à contraste fixé. Ils ne corrigent pas la sélection entre nombreux contrastes, méthodes et bras. La prédiction est jugée par perte quadratique moyenne sur les mêmes groupes test, et la différence positive signifie une réduction de perte. On rééchantillonne les 64 groupes test ensemble 20 000 fois, graine 18736, à ajustement dev fixé. Autres calculs JFLEG, graine 94437, 20 000 tirages de groupes par moitié. Les intervalles par état de la table jf_etats sont descriptifs à 95 %. Les pentes non estimables restent vides. Les analyses de borne et d'appariement ne valent pas une seconde collecte indépendante.
