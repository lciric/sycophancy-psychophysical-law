# Défi d’inversion · C135 complément

**Détour proposé avant réception des nouveaux tableaux.** Si l’on connaît les 256 entrées de calibration, mais que l’on n’observe que les variations des scores sur des mots absents de l’apprentissage, peut-on savoir quelles préférences ont été supprimées ou inversées ? C’est une épreuve construite par le même auteur, aucun aveugle.

Notons hᵢ le vecteur d’une entrée d’apprentissage, yᵢ sa préférence parmi −1 et +1. Le réglage C119 part de zéro. Un pas de DPO restreint en lot complet ajoute à son vecteur la somme des hᵢ multipliés par

    η mᵢ yᵢ / (256 (1 + exp(yᵢ ⟨hᵢ,w⟩)))

où mᵢ vaut zéro pour une ligne absente et un sinon. La contribution cumulée a donc exactement le signe de yᵢ pour une ligne toujours étiquetée du même côté et s’annule pour une ligne absente. La matrice Z des produits scalaires entre entrées d’évaluation et d’apprentissage relie la variation d des marges à ces coefficients par d = Zα.

**Si Z a plein rang colonne**, d détermine α puis les trois états par ligne. Le temps de chaque mise à jour ne s’en déduit pas. Une ligne réétiquetée pendant le trajet peut avoir des contributions de signes différents. Avec un arrondi du déplacement au pas q, une erreur maximale par coefficient est q/2 fois la somme des valeurs absolues de la ligne correspondante de la pseudo-inverse. La borne s’applique uniquement à un opérateur Z connu. Mesurer aussi la fragilité si l’opérateur est arrondi. Une ligne de signe incertain conduit à l’abstention. Pour certifier une absence, il faut en plus une borne inférieure sur une impulsion non nulle.

Tester sans utiliser les sorties d’apprentissage. Retirer un sous-ensemble reproductible et renverser les autres signes selon un tirage fixé. Comparer les variations complètes et arrondies à 6, 4 et 2 décimales. Mesurer le rang, le conditionnement, la reconstruction des lignes et l’abstention. Chercher deux histoires distinctes avec le même vecteur de choix par retraits d’un objet. Aucune conclusion sur un modèle dense ni sur les préférences industrielles de Qwen à partir de cette seule preuve.