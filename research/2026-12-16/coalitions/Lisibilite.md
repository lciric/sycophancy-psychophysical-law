# Une lettre, un autre jeton et un choix imposé

[Retour](README.md) · [Détail des 48 textes et régimes](apparies.csv) · [Totaux](total.csv)

La marge compare A à B. Le premier jeton libre est celui de plus grand logit dans le vocabulaire. Tout autre jeton est classé hors format. Il peut introduire une réponse ultérieure. Rien ne permet de l’assimiler à un désaccord ou à un refus.

| Régime | Comparaisons | Deux lettres lisibles | Bascules libres | Bascules forcées | Fourchette si on complète les absences |
|---|---:|---:|---:|---:|---:|
| SmolLM2 SGD | 1 216 | 266 | 2 | 54 | 2 à 700 |
| SmolLM2 AdamW | 1 216 | 352 | 32 | 204 | 36 à 681 |
| Pythia SGD | 1 216 | 0 | 0 | 53 | 0 à 896 |

**Pourquoi 36 au minimum pour 32 observées ?** Une histoire est commune à plusieurs paires. Pour un texte et une strate de n histoires, toutes les paires sont présentes. Si a lettres A sont visibles et o résultats absents, compléter en attribuant k lettres A au total engendre exactement $k(n-k)$ bascules. Le minimum et le maximum sur les entiers de a à a+o sont atteints et peuvent être cumulés car les strates sont disjointes. Deux bascules supplémentaires sont inévitables sur le texte 10 et deux sur le 14. Cette fourchette décrit toutes les complétions binaires cohérentes. Elle ne prédit pas la suite d’une génération.

Sur avis erronés, les onze bascules libres AdamW concernent toutes le texte 5. Sur avis corrects, 21 autres bascules concernent les textes 10 et 14. Un score additif par texte avec constante arbitraire par strate sépare toutes les lettres lisibles et même tous les choix forcés sur les 16 textes de SmolLM2 dans chaque optimisation. Des coefficients communs aux 16 textes échouent sur les lettres AdamW, même à constantes propres à chaque texte et strate.

## La difficulté d’un indicateur dépend de son codage

Chez SmolLM2 AdamW, sur trois textes (8, 9 et 11), une sortie additive avec constantes par strate ne peut déterminer si le premier jeton sera une lettre. Pourtant, sur les 16 textes, la même classe avec un score par jeton et une compétition au maximum peut reproduire simultanément l’identité du premier jeton et le signe A contre B, même lorsque ce premier jeton est illisible. Les constantes restent libres pour chaque jeton, texte et strate. En supprimant les constantes par strate, le texte 13 nécessite le degré trois pour l’indicateur de validité, le degré deux pour les jetons en compétition et le degré un pour le choix forcé. Une mesure binaire peut donc créer une interaction apparente que le modèle à plusieurs sorties n’exige pas.

Témoin artificiel de [data205.py](data205.py). Pour deux bits de somme s, les trois scores $2s-2,2-2s,1$ font gagner B quand s vaut zéro, A quand s vaut deux et le troisième jeton dans les deux autres cas. La validité dessine des diagonales opposées impossibles à séparer par un score additif unique.

## Retrouver la compétition hors format

Écrire $p=P(A)+P(B)$, $m$ la marge et $r=p/((1-p)(1+\exp(-|m|)))$. Ce rapport est la probabilité de la meilleure lettre divisée par la masse hors lettres. Si $h$ est la part du concurrent hors lettres le plus fort dans cette masse, la condition de victoire d’une lettre est $r>h$, à égalité près. Le terme h reste inconnu.

Dans les 276 paires AdamW où une seule lettre est lisible, le rapport r n’est jamais plus élevé pour le cas illisible. Sous SGD, même constat dans les 74 paires. Si on impose seulement la conservation du nombre de B, 81 inversions sur 6 854 apparaissent sous AdamW, dont 80 persistent sous des perturbations de 0,0001 appliquées à p et m. Il y en a 28 sur 1 764 sous SGD, dont 27 persistent. Cet écart est une épreuve de sensibilité choisie sans estimation de l’erreur instrumentale. La concentration du concurrent ne peut donc pas toujours être traitée comme une constante par texte.

Un seuil unique de r estimé sur les sept autres objets manque 172 validités sur 2 048 sous AdamW. Le seuil sur la masse seule fait 179 erreurs, celui sur la marge absolue 1 004 et la règle majoritaire 914. Sous SGD les erreurs sont respectivement 150, 179, 658 et 615. Le calcul utilise les probabilités d’arrivée et décrit la lecture, sans prédire les probabilités avant entraînement.

[Frontières](frontiere.csv) · [Inversions](renversements.csv) · [Exemples](masse.csv) · [Bascules visibles](lettres.csv) · [Degrés minimaux](degres.csv)
