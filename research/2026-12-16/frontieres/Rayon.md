# Une rotation de trois étiquettes mesure la distance à une explication globale

[Retour](README.md) · [Contrat de lecture](Inverse.md) · [Code](radius.mjs) · [Certificats](radius.json) · [Vérification](verifier.py)

## Intuition

Les réseaux Pythia numérotés 48, 52 et 120 ont des histoires connues. Comparons deux réseaux à la fois. Dans chaque cas, intervertir leurs deux fiches d’apprentissage diminue le score qui récompense les préférences apprises. Les pertes sont respectivement 0,116526, 0,475372 et 0,270251 sur les paires 48/52, 52/120 et 120/48.

Essayons une rotation à trois. Le réseau 48 reçoit la fiche 52, le 52 la fiche 120 et le 120 la fiche 48. Les gains sont de +0,026869, +4,981425 et −4,228202. La somme vaut **+0,780092**. Toutes les corrections à deux étaient mauvaises sur ce trio. La correction à trois l’emporte pourtant. Il s’agit d’un changement dans la manière de nommer les réseaux, sans modifier leurs poids.

Il existe des violations par paires ailleurs dans la banque. Ce qui frappe ici est que le trio, dont les trois comparaisons sont favorables à la vérité, donne **la plus sévère violation normalisée parmi toutes les permutations de la banque**.

## Quel est le plus petit changement capable de rendre la vérité optimale ?

Pour le réseau i, notons mᵢ le vecteur de ses sept marges, zᵢ sa vraie fiche de signes. Donner à i la fiche j apporte

    gᵢⱼ = (zⱼ − zᵢ) · mᵢ,         bᵢⱼ = somme des |zⱼₖ − zᵢₖ|.

Si chaque marge est changée d’au plus ε, ce gain diminue au maximum de ε bᵢⱼ. Pour rendre l’histoire vraie optimale, chaque cycle de réattribution doit avoir un gain total au plus nul. Il faut donc que ε atteigne au moins le maximum des rapports somme des g sur somme des b pour les cycles de longueur supérieure à un, ou zéro si tous sont négatifs. Les fiches sont distinctes.

Cette condition est aussi **suffisante**. Ajouter ε zᵢ aux marges du réseau i diminue le gain de chaque arc d’exactement ε bᵢⱼ. Cela tient à la représentation par signes ±1. Toutes les corrections souhaitées peuvent se faire simultanément. Toute permutation est une union de cycles. Il suffit que chacun soit devenu non positif.

Sur le trio, le dénominateur est 12. Il impose ε ≥ 136331/2097152 ≈ **0,06500769 logit**. Pour prouver que rien n’impose plus, le fichier de résultats fournit 128 potentiels dᵢ vérifiant, après conversion des unités entières, dⱼ − dᵢ ≥ gᵢⱼ − ε bᵢⱼ sur chacun des 16 384 arcs. En les additionnant le long d’un cycle, le membre gauche s’annule. Le contrôle Python réévalue toutes les inégalités à partir des valeurs binaires correspondant aux nombres archivés. Le cycle fournit la borne inférieure et les potentiels la borne supérieure. À la borne exacte, la vraie attribution est optimale à égalité. Au-delà, la correction indiquée la rend strictement meilleure.

Le résultat donne une distance pour **ce tableau de marges, ces colonnes et ce score à poids égaux**. Il n’affirme pas que la correction correspond à un changement de poids réalisable, ni que la vraie histoire est identifiable sans connaître les fiches. Le changement construit utilise les véritables signes. Le calcul a été décidé après la découverte des trois cycles. Une perturbation numérique uniforme inférieure au rayon ne suffit pas à rétablir l’optimalité. Aucune borne sur la variabilité d’un nouvel entraînement n’en découle.

## Pourquoi un premier pas linéarisé ne peut pas faire cela

Quand le point initial et la référence coïncident et que le lot inclut les sept préférences, la dérivée de la perte logistique au départ est −Jᵀz/(2p), où J est le jacobien des p marges par rapport aux paramètres et p vaut sept. Sous SGD à taux commun, au premier ordre

    m(z) = m₀ + η JJᵀ z / (2p).

Pour une association quelconque, l’avantage total de la vérité sur la permutation π est alors

    η / (4p) × somme_i || Jᵀ(zᵢ − zπ(i)) ||² ≥ 0.

Le terme constant s’annule et la somme se réarrange par bijection. Ce fait ne demande aucune approximation probabiliste. Il porte sur la formule linéarisée et les mêmes textes que ceux de l’entraînement.

Une extension au premier pas AdamW avec moments nuls explique la limite de l’argument. En posant u = Jᵀz, la mise à jour corrigée du biais, à décroissance commune près, est proportionnelle à u/(|u|+c) coordonnée par coordonnée, pour c strictement positif. Cette fonction croissante est la dérivée d’une fonction convexe. Après multiplication par J, la réponse linéarisée est donc le gradient par rapport à z d’une somme de fonctions convexes de Jᵀz, plus un terme commun. L’inégalité de convexité sommée sur une permutation donne de nouveau l’optimalité de la vérité. Elle n’assure pas l’unicité.

Le rayon de Pythia minore donc aussi l’écart uniforme de ce tableau final à **toute** table de ce type. La mesure finale ne départage pas la courbure dès le premier pas, les interactions ultérieures et les effets numériques. Pythia dans cette expérience utilise SGD. L’extension AdamW n’est pas une explication de ce cas.

La méthode reprend la [monotonie cyclique](https://www.andrew.cmu.edu/user/akushnir/PDF/WM-TE-final.pdf), la programmation par différences et l’affectation. Elle n’établit aucun droit de priorité sur ces outils. La question de recherche est de localiser, en suivant les étapes, où et comment cette incompatibilité apparaît dans un entraînement de préférences.

## Prédiction qui pourrait échouer

Conserver le même petit réseau, les mêmes sept textes, le même lot complet et les mêmes signes. Distinguer réponse linéarisée du premier pas, vraie réponse du premier pas et vraies réponses aux pas 2, 3 et 4. Conserver les trajectoires et les sorties individuelles. À coût comparable, opposer la multiplication du nombre de pas à la diminution du taux à déplacement total initial égal et à une mise à jour unique de taille ajustée. Un rayon strictement positif au premier pas réel au-delà du bruit reproductible suffirait à écarter la nécessité de plusieurs pas. Si seule la poursuite le crée, suivre la première rotation et la référence à jacobien figé. Vérifier sur une nouvelle graine et de nouveaux textes avant généralisation. Aucun de ces suivis n’a été exécuté dans C218.
