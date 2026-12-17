# Une séparation par huit historiques

[Retour](README.md) · [Théorème sur les signes](Theoreme.md) · [Plan de réfutation](Rang.md)

Le modèle le plus souple examiné ici additionne trois composantes, un polynôme quelconque de degré deux sur les sept bits, un coefficient libre du produit 036, et une fonction arbitraire du nombre B de renforcements de la lettre B. Chaque texte dispose de paramètres propres. Une transformation strictement croissante supplémentaire du score est permise. Les deux explications par le produit et par le nombre de B donnent toutes les lettres de SmolLM2 AdamW. Peuvent-elles aussi prédire l’ordre des réponses en confiance relative A contre B ?

## Certificat manuel sur le texte 14

Sur ce même texte, calculer quatre différences de marges A moins B. Chaque marge est multipliée par 524 288 pour être représentée exactement en entier.

| Histoire i | Histoire j | Différence i moins j |
|---:|---:|---:|
| 9 | 40 | +154 020 |
| 87 | 118 | +109 815 |
| 31 | 62 | −84 988 |
| 65 | 96 | −129 862 |

Dans chaque paire, on passe du premier au second vecteur en enlevant le bit 0 et en ajoutant le bit 5. Les deux votes d’apprentissage indiquent B. Le nombre de B renforcés reste donc constant. Le produit 036 reste également constant, nul dans les huit cas. La différence d’un score quadratique entre ces deux vecteurs ne peut être qu’affine dans les autres bits.

Or, coordonnée par coordonnée, $x(9)+x(87)=x(31)+x(65)$. Les deux premières différences du score doivent donc avoir la même somme que les deux dernières. Les deux premières sont strictement positives et les deux dernières strictement négatives. Contradiction. Une transformation strictement croissante préserve ces quatre signes. La séparation minimale est 0,1621 unité de logit, donc une perturbation absolue de chaque marge strictement inférieure à 0,081 préserve ce certificat particulier.

## Portée

Sur chacun des 16 textes de SmolLM2 AdamW, les 8 966 candidats examinés contiennent au moins un tel certificat. La plus petite des 16 séparations maximisées est 0,07683. Les nombres sont calculés après sélection des témoins, sans mesure du bruit entre répétitions d’apprentissage. Pythia produit lui aussi des contradictions sur 16 textes sur 16. SmolLM2 SGD n’en donne aucune dans cette famille restreinte. L’examen général des inégalités en trouve cependant une au texte 4. Une recherche infructueuse par rectangles n’aurait pas réglé le problème.

| Régime | Classements des 128 historiques compatibles avec les trois composantes | Si seules comptent les comparaisons à l’intérieur des 78 strates |
|---|---:|---:|
| SmolLM2 SGD | 15/16 | 16/16 |
| SmolLM2 AdamW | 0/16 | 7/16 |
| Pythia SGD | 0/16 | 1/16 |

Le critère exige la conservation de chaque comparaison stricte, sans départager une égalité observée. Le texte 2 de SmolLM2 SGD présente une égalité entre deux des 128 marges. La vérification compare les deux lignes liées à toutes les lignes des niveaux immédiatement voisins. Une première version du code ne vérifiait que les lignes consécutives du tri. La correction est incluse dans les certificats livrés.

La contradiction exclut cette famille précise de scores. Elle ne réfute pas tout modèle à une dimension avec codage libre des entrées. Elle ne teste pas ici une fonction arbitraire du nombre d’approbations. Seule la fonction du nombre de B est libre. Les premières lettres, l’ordre des marges et leur amplitude posent des problèmes d’identification différents.

[Tests](rang.py) · [Résultats](ordre.csv) · [Meilleurs témoins explicites](temoins.csv) · [Contradictions entières](objections.csv) · [Certificats de rang](ordres.json.gz)
