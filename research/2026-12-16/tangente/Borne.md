# Une borne qui tient sans connaître les états intermédiaires

[Pari initial](Intervalles.md) · [Calcul avec arrondis dirigés](intervalles.py) · [Mesures](bornes.json) · [Contrôle par les sommets](sommets.mjs)

## Peut-on attribuer le désaccord au seul écart numérique de reproduction ?

On fixe la règle numérique issue du modèle linéarisé de [C221](../stabilite/README.md). Même si l'on permet à un adversaire de choisir une erreur différente sur chaque texte, dans chaque histoire et après chaque mise à jour, **0,05 logit d'écart par coordonnée par pas ne suffit pas pour donner la victoire à la rotation fausse**. Le calcul porte sur les nombres archivés et cette règle de référence précise. Il ne garantit pas que les erreurs d'arrondi d'une bibliothèque particulière suivent ce modèle.

L'intérêt est de retirer les états intermédiaires de NumPy de la démonstration. La matrice de départ K reste estimée avec ce moteur. Nous traitons ses décimales publiées comme la définition exacte du rival. L'observation à expliquer est l'archive de Pythia 14M elle-même.

## Une règle, deux questions

Pour chacun des trois entraînements, d représente les sept marges moins leurs niveaux initiaux. Les signes z indiquent quelle réponse était renforcée sur chaque texte. Au départ d = 0. Le rival est

    T_z(d) = d + K [z − tanh(d/2)].
    d au pas suivant = T_z(d) + e.

On autorise toutes les suites, même adaptatives, satisfaisant |eⱼ| ≤ r à chaque pas. La même borne s'applique à trois trajectoires qui peuvent partager toute information. Pour n'importe quelle trajectoire réelle, e est simplement la différence entre le déplacement observé et celui que la règle prédit depuis les mêmes marges.

1. Quel r minimal faut-il pour obtenir le gain de la rotation, ou seulement son signe ?
2. Quel r minimal faut-il pour expliquer les 21 marges finales simultanément ?

Ces deux exigences sont très différentes. Le gain ne lit que les coordonnées où les fiches échangées diffèrent. De grands écarts peuvent lui être invisibles.

## Certificats obtenus

| r maximal autorisé | Majorant du gain de la rotation après quatre pas | Conclusion |
|---:|---:|---|
| 0,0100 | −2,90571 | La vérité reste devant |
| 0,0500 | −0,30439 | La vérité reste devant |
| 0,0546 | −0,00605 | Le signe reste négatif, dans la zone de prudence de 0,01 |
| 0,0667 | +0,77782 | Le gain archivé +0,78009 est encore hors de portée |
| 0,2856 | +14,66092 | Le score ne tranche plus, mais le sixième texte de la fiche 48 reste hors de l'intervalle |

Les majorants sont arrondis vers le haut. Les deux premières lignes répondent aux paris. Les trois dernières proviennent d'une recherche sur une grille de 0,0001. Elles donnent des bornes inférieures sur le défaut nécessaire, sans prétention d'optimalité. La perte d'une exclusion au cran suivant n'est pas une preuve de faisabilité.

Pour reproduire toutes les marges, il faut donc **un écart strictement supérieur à 0,2856** sur au moins une coordonnée à au moins un pas du modèle 48. Ce n'est pas nécessairement cette sixième coordonnée qui a subi l'écart, puisque la règle couple les textes. Une erreur sur le seul score ne se convertit pas en un nombre d'histoires fausses. La branche 48 intervient dans la rotation, mais le sixième signe de 48 et de 52 est identique. Ce texte ne contribue donc pas directement au gain de cette branche.

Si la matrice varie, à chaque pas on peut absorber son changement dans e. Le facteur z−tanh(d/2) a une norme maximale au plus 2. Une variation de K dont chaque somme de valeurs absolues sur une ligne est au plus b ajoute donc au plus 2b au rayon. Par exemple, avec b = 0,02 et des erreurs supplémentaires de 0,01, le signe reste protégé. Nous n'avons aucune garantie que le réseau entier respecte ces bornes.

## Comment contrôler l'exclusion

Toutes les entrées de K sont positives, les diagonales sont inférieures à deux. La coordonnée j de T croît avec dⱼ, car sa dérivée vaut 1 − Kⱼⱼ sech²(dⱼ/2)/2. Elle décroît avec les six autres. Si les marges sont entre l et u, le minimum s'obtient en prenant lⱼ pour la coordonnée propre et les bornes supérieures pour les six autres. Le maximum s'obtient à l'autre coin. Élargir ensuite chaque intervalle de r de chaque côté et répéter quatre fois. Chaque boîte contient toutes les trajectoires précédentes autorisées. Elle peut aussi contenir des combinaisons inaccessibles. Cette perte d'information rend les exclusions conservatrices.

Le script utilise des entiers en unités de 10⁻¹⁵ logit et des fractions pour les observations. Il encadre exp(|x|/64) par les vingt premiers degrés de la série et une majoration du reste par 2/21!, puis effectue six élévations au carré. La monotonie de (y−1)/(y+1) donne les deux bornes de tanh(x/2). Tous les arrondis sont dirigés vers l'extérieur. Les signes du contraste sélectionnent les bornes à additionner. Un second calcul en virgule flottante énumère les 128 sommets au lieu de choisir les deux extrêmes par monotonie. Les extrémités correspondent à moins de 3 × 10⁻¹² logit. Ce recoupement interne ne garantit pas l'absence d'une erreur commune.

## Pourquoi le dernier pas de l'archive reste inconnu

Nous construisons trois trajectoires de **marges** avec la même arrivée par histoire. Les rayons suivants sont suffisants, pas forcément minimaux.

| Construction | Borne supérieure du rayon utilisé |
|---|---:|
| Répartir progressivement l'écart terminal au chemin de référence | 0,7400 |
| Conserver les trois premiers pas du rival et tout corriger à la fin | 1,5202 |
| Corriger au plus tard au troisième pas, avec dernier pas exactement conforme | 2,3827 |

Pour la dernière construction, soit y l'arrivée. Chercher x tel que T_z(x)=y revient à itérer x ↦ y−K[z−tanh(x/2)]. La norme spectrale de K est inférieure à 1,342 par vérification rationnelle de la positivité de K et de 1,342 I−K. La constante de contraction est donc inférieure à 0,671. L'unique solution est à distance euclidienne au plus √7 fois le résidu maximal divisé par 1−0,671, soit moins de neuf fois ce résidu. Le programme contrôle cette erreur et l'ajoute au coût du troisième pas. Le dernier peut alors être exact. Les deux premières constructions utilisent des états de grille intermédiaires et l'observation exacte à l'arrivée.

Ainsi, le défaut minimal uniforme pour les 21 sorties est **strictement supérieur à 0,2856 et inférieur ou égal à 0,7400**. Avec un budget commun plus large de 2,3827, deux chemins aux mêmes arrivées placent l'erreur soit au dernier pas, soit avant lui. Ils n'ont aucune raison de correspondre à des états de poids réalisables. Ils montrent précisément ce que les seules marges terminales ne localisent pas dans cette classe de trajectoires. Une mesure de l'avant-dernier état départagerait ces chemins. Cette information est disponible dans le moteur recalculé, pas dans l'archive initiale.

Ce certificat exclut une explication trop proche de la loi à K fixe. Il ne désigne ni un composant du réseau ni une préférence historique industrielle.
