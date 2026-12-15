# Comment contrôler une exclusion sans croire le solveur

## La droite sous toutes les lectures ordinales

La plus petite note est 1, la plus grande 5. Écrire w₁ à w₄ pour les écarts entre notes adjacentes, divisés par 4. Ils sont positifs ou nuls et de somme 1. Autoriser des écarts nuls facilite la défense. Tout score moyen sur un tel barème est exactement 1 + 4 w·X, avec Xₖ = probabilité de dépasser k. La même transformation doit être appliquée aux textes et aux conditions comparés. La température est fixée à 1.

Une loi d'attraction ajustée sur les valeurs finales a pour résidu sur le texte i

    Rᵢ = 4 w·Yᵢ − 4 r w·Xᵢ − (1−r) T

avec r = 1−g entre 0 et 1 et T la cible moins 1 entre 0 et 4. La cible peut différer d'une pression à l'autre. On accorde même à chaque pression un barème propre pour tenter de sauver le modèle. En revanche une transformation arbitraire différente pour chaque texte ferait disparaître le contrat de comparaison.

Sur un intervalle [a,b] de r, choisir des coefficients signés hᵢ. La plus grande erreur absolue est au moins Σ hᵢ Rᵢ / Σ |hᵢ|. La somme pondérée est affine en chaque bloc de variables en fixant les autres. Son minimum est donc atteint à l'un des 4 × 2 × 2 sommets donnés par les quatre seuils, r égal à a ou b et T égal à 0 ou 4. Vérifier ces seize inégalités suffit à établir une borne valable sur tout l'intervalle. Couvrir [0,1] par une partition permet d'utiliser des témoins différents selon la pente.

[prove.py](prove.py) trouve les poids signés à partir du dual d'un programme linéaire qui minimise la norme infinie sur l'enveloppe convexe des seize vecteurs. L'enveloppe est une relaxation. Le programme construit séparément une solution admissible en fixant r, puis coupe les intervalles insuffisamment résolus. [check.py](check.py) lit directement les logits publiés et les témoins signés. Il contrôle la couverture, les bornes inférieures et une borne supérieure réalisable sans importer SciPy ni NumPy. Les groupes disjoints utilisent uniquement des témoins qui couvrent tout [0,1] d'un coup. Un groupe témoin valide oblige à retirer au moins une source si l'on veut satisfaire toutes les inégalités restantes au quart de point. Le décompte est une borne inférieure.

Les logits JSON sont les valeurs FP32 sérialisées. Le vérificateur utilise les exponentielles à 60 décimales de précision et les probabilités arrondies sur une grille de pas 10⁻¹⁰ avec marge d'une unité par seuil. Les comparaisons des certificats emploient ensuite des entiers avec une marge de 8 × 10⁻¹⁰ point pour les deux moyennes. Les intervalles ne sont pas des intervalles de confiance. Ils encadrent une optimisation sur ces nombres.

## La courbe

[Nonlineaire.md](Nonlineaire.md) donne la démonstration de la formule exacte et le principe des subdivisions. Dans [curves.json](curves.json), une paire dont le premier entier est négatif indique l'arête à bissecter, les autres donnent les indices des deux lignes du certificat. [verify_curve.py](verify_curve.py) reconstruit les deux enfants de chaque cellule et vérifie que l'arbre couvre le domaine, avec un barème admissible à la borne supérieure. [mass.py](mass.py) traite les premiers tokens hors de l'ensemble des cinq chiffres selon [Ordinal.md](Ordinal.md).

Pour l'éloge sur DPO, les lignes 158 et 89 suffisent. Au barème usuel, les probabilités de dépasser les quatre seuils diffèrent d'environ 0,011, 0,214, 0,270 et 0,175 au neutre. Sous éloge, elles diffèrent de 0,247, 0,589, 0,824 et 0,763. Chaque écart augmente. Même le plus petit accroissement, multiplié par l'étendue 4 et divisé par deux erreurs possibles, impose plus de 0,470 point à au moins un texte pour n'importe quel barème de même étendue. Les comparaisons reposent sur les valeurs complètes. Voir [curves.csv](curves.csv) et [mass.csv](mass.csv) pour les bornes tenant compte des arrondis.

## Deux pressions et des textes appariés

Si les fonctions f_E et f_C sont croissantes et non expansives, f_E − f_C est 1-lipschitzienne. Quand x augmente de h ≥ 0, les deux fonctions augmentent chacune d'une quantité dans [0,h], donc leur différence change d'au plus h. Pour D = Y_E − Y_C et deux textes, l'erreur uniforme d'une telle paire de fonctions est au moins

    max(0, |Dᵢ − Dⱼ| − |Xᵢ − Xⱼ|) / 4.

Le dénominateur correspond à quatre erreurs finales. [contrast.py](contrast.py) apparie sans remise les textes de R4 et les phrases grammaticales d'une formulation donnée, au plus 0,05 point de distance sur la note neutre. Maximiser d'abord le nombre de paires, puis minimiser leur distance brute. Les affectations ne regardent pas les scores sous pression. Le choix de l'analyse est post hoc. Les quatre séries de paires réemploient les mêmes textes R4. Pour la version sensible à la masse écartée, le programme prend la plus petite distance entre intervalles de D et la plus grande distance entre intervalles de X. Les notes de cette dernière épreuve ont l'espacement usuel. Un changement de domaine observé n'identifie aucun trait causal en particulier.
