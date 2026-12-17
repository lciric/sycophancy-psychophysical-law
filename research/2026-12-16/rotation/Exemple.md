# Quatre pas sur une réponse parfaitement linéaire suffisent

[Engagement et hypothèse](Lineaire.md) · [Calcul par encadrements rationnels](lineaire.py) · [Valeurs enregistrées](linear.json) · [Retour](README.md)

## Un modèle que l’on peut écrire en trois lignes

On choisit trois textes abstraits. Le modèle a trois paramètres θ, initialisés à zéro. Ses trois marges sont les composantes de Mθ. La matrice M est inversible, de déterminant un.

    M =  2  −3   1
        −4   5  −2
        −3   2  −2

Le premier entraînement doit favoriser les trois signes (−,−,−), le deuxième (+,+,−) et le troisième (−,−,+). Les trois modèles ont la même fonction de réponse. Seuls changent les signes du traitement. Le score d’une affectation est la somme des produits scalaires entre les sorties de chaque modèle et la fiche qui lui est donnée.

La perte à minimiser est la moyenne des log(1+exp(−zⱼdⱼ)), où d=Mθ et z contient les signes. Quatre pas de gradient sur tous les textes, à taux 6/13. En multipliant le gradient par M, on obtient directement

    d₀ = 0
    dₖ₊₁ = dₖ + (MMᵀ/13) [z − tanh(dₖ/2)]

Les trois termes tanh agissent chacun sur une coordonnée. Il n’y a aucun changement de jacobien. La fonction de réponse est linéaire et la perte est convexe. Nul besoin de minima locaux concurrents. Une optimisation finie ne garantit pas la cohérence du classement global.

| Pas | Gain de la rotation des trois fiches |
|---|---:|
| 1 | −4,307692 |
| 2 | −0,903832 |
| 3 | −4,756117 |
| 4 | **+0,062044** |

Au quatrième pas les trois échanges possibles à deux perdent respectivement 2,119202, 0,739845 et 0,350516. Pourtant attribuer la deuxième fiche au premier modèle, la troisième au deuxième et la première au troisième augmente le score. On obtient le même ordre de signes que sur le trio sélectionné de Pythia. Le contrôle diminue le taux, de 6/13 à 6/19. Au quatrième pas le gain devient −2,260392. C’est une existence mathématique. Un accord qualitatif sur un cas sélectionné ne détermine pas le mécanisme historique du réseau de langage.

## Objection au grand pas

Sur ces trois textes seuls, certaines pertes augmentent en cours de route. La plus grande valeur propre de MMᵀ/13 est supérieure à 4. Le quotient de Rayleigh appliqué à la deuxième colonne de M vaut 2 757 / (38 × 13), supérieur à 5,58. À taux réduit, la trace de MMᵀ/19 vaut quatre et majore la plus grande valeur propre. Il serait imprudent de conclure à une violation dans un régime stable de petits pas.

Nouvelle recherche après l’objection. Une première exploration a dépassé le délai local. Une version en tableaux numériques a testé 500 000 matrices sur un autre flux déterministe de candidats en imposant en plus la décroissance stricte de chaque perte de formation pendant les quatre pas. Elle n’a pas rendu de témoin sur trois textes. Cela ne démontre pas son impossibilité. [Premier balayage](recherche.mjs) · [Variante à décroissance imposée](decroissance.mjs)

Une exigence voisine, la décroissance de la **perte totale moyenne de chaque réseau**, peut être obtenue par un ajout contrôlé. Ajouter dix coordonnées sans couplage aux trois premières, toutes de signe positif dans les trois histoires. La matrice de réponse de ces coordonnées est √(13/2) fois l’identité. Le nombre de textes devient treize et le taux devient 2, ce qui conserve 1/13 devant le bloc MMᵀ et donne 1/2 devant le nouveau bloc. Les dix réponses sont identiques entre histoires. Elles n’apportent strictement rien au classement et ne modifient pas les trois premières trajectoires. Elles font baisser la perte moyenne de chaque réseau à chaque pas.

Ce montage est volontairement favorable au contrôle agrégé. Les dix textes supplémentaires sont des termes communs, pas dix réplications ni une résolution du problème à trois textes. Une courbe globale de formation descendante peut donc masquer l’instabilité du sous-ensemble qui distingue les politiques.

## Contrôle de précision

La preuve numérique ne se sert d’aucune valeur flottante de l’entraînement. Pour encadrer exp(x), on divise |x| par 64 en vérifiant que le quotient ne dépasse pas un. La série positive est arrêtée à l’ordre 32 et deux fois le premier terme omis majore la queue. Six élévations au carré et l’inversion pour x négatif donnent l’intervalle voulu. Chaque troncature est dirigée vers l’extérieur. Le signe des trois échanges et du cycle est décidé sur des intervalles de largeur inférieure à 10⁻¹⁸. Les décimales du tableau sont pour la lecture. Pour vérifier la baisse de la perte moyenne, il suffit de comparer les produits des termes 1+exp(−zⱼdⱼ), ce qui évite d’approcher un logarithme.

Le résultat porte sur les quatre pas et les paramètres choisis. Le [contrôle de C218](../frontieres/Rayon.md) au premier pas linéaire demeure valable. Aucune priorité sur la théorie des gradients ou de la monotonie cyclique n’est revendiquée.
