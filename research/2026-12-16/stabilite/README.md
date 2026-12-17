# C221 · Pourquoi la vraie histoire résiste dans un régime et cède dans un autre

17 décembre 2026 · [Question](Plan.md) · [Démonstration](Preuve.md) · [Retour au réseau](Retour.md) · [Calcul du trio](recalcul.py)

**Ce qui change.** Quatre pas de descente peuvent favoriser une attribution historiquement fausse, même sur un modèle linéaire [C219](../rotation/Exemple.md). Nous donnons maintenant une condition qui interdit cette erreur pour toute rotation de trois fiches. Le substitut linéarisé de Pythia vérifie numériquement cette condition. Sur le trio étudié, le passage à la mauvaise attribution au quatrième pas exige deux écarts distincts à sa règle de mise à jour dans la comparaison définie ci-dessous.

Le classement exige de connaître le catalogue complet et d'utiliser chaque fiche une fois. Il est fondé sur la somme des pertes finales. L'expérience cherche à attribuer les préférences apprises, sans prétendre qu'elles provoquent un comportement social.

## Une prédiction réfutable sur quatre pas

Pour les pertes F(x)−⟨b,x⟩ où F est la même fonction convexe pour toutes les histoires, de courbure au plus L, soit η le taux commun. Si ηL ≤ 8/7 et les b sont distincts, le score total de la vérité dépasse celui de tout échange de deux ou rotation de trois. Cette protection a une marge quantifiée. Elle ne s'étend pas sans condition aux permutations plus longues. La [preuve](Preuve.md) donne aussi une condition portant sur la séparation des fiches qui couvre les permutations de toute longueur, y compris les 128 histoires d'un exemple non linéaire à sept paramètres. Aucun résultat de priorité revendiqué.

Dans le modèle linéaire de C219, avec marges Mx et trois signes z, on a b = Mᵀz/6. La hessienne de la logistique moyenne est majorée par MᵀM/12. Pour η = 6/d, ηL est donc au plus 76/(2d), en utilisant la trace. Voici trois calculs de coût égal, mêmes trois fiches et quatre gradients complets par fiche. Un gain positif avantage la rotation erronée.

| d | Majorant de ηL | Garantie par ce majorant | Gain de la fausse rotation |
|---:|---:|---|---:|
| 13 | 2,9231 | Aucune | +0,062044 |
| 19 | 2 | Aucune | −2,260392 |
| 34 | 1,1177 | Oui | −2,063482 |

Les deux premières conditions étaient connues. Dans la troisième, le théorème prédit aussi les quatre autres comparaisons non triviales, toutes vérifiées par encadrement rationnel. Le changement de d fait varier le taux, à nombre de gradients égal. La condition suffisante peut échouer alors que la vraie attribution reste optimale.

## Retour aux sept textes de Pythia 14M

Les mesures sont celles du [calcul NumPy de C219](../rotation/hybrides.json) sur le trio déjà sélectionné et deux couples secondaires. L'écart terminal avec l'archive de référence atteint 0,020592 logit sur le trio et manque le seuil de 0,01. Le diagnostic reste interne à cette réimplémentation. Il ne valide ni ses états intermédiaires ni le rejeu C220.

En remplaçant le réseau par sa réponse linéaire au départ, avec jacobienne J des marges, le déplacement de marges d vérifie

    d' = d + K [z − tanh(d/2)],     K = η JJᵀ / 14.

Ce modèle reçoit les mêmes sept signes et toute la dynamique de la perte logistique. Sa courbure fois le taux est majorée par la plus grande valeur propre de K/2. Le code identifie K à partir de six premiers incréments indépendants et d'un deuxième incrément, puis teste les **21 incréments restants**. Résidu maximal inférieur à 1,4 × 10⁻¹³ logit. L'asymétrie avant symétrisation est inférieure à 3,4 × 10⁻¹⁴. Sur la matrice numérique symétrisée, les tests de positivité en fractions placent le maximum de K/2 entre **0,670558 et 0,670559**, bien sous 8/7. La matrice est définie positive, donc les sept signes sont représentés sans collision linéaire. Les fractions certifient la matrice reconstituée à la précision enregistrée, sans englober les erreurs des calculs de réseau.

Le modèle linéarisé depuis le début termine effectivement à −3,558. Pour savoir quand les deux calculs divergent, on reprend à chaque pas les marges du réseau entier au début du pas. On leur applique la règle à K fixe une seule fois. La ligne suivante repart toujours du réseau entier.

| Pas | Gain avant | Après la règle à K fixe | Après le calcul du réseau entier |
|---:|---:|---:|---:|
| 1 | 0 | −1,4311 | −1,4214 |
| 2 | −1,4214 | −2,3494 | −1,7577 |
| 3 | −1,7577 | −2,5536 | −2,3025 |
| 4 | −2,3025 | **−2,7432** | **+0,7140** |

[Trajectoires et contrôles](pas.json). L'écart du dernier pas atteint 3,4572. Le même récit échoue sur les couples de contrôle. Pour 55 et 62 l'avantage erroné est déjà positif au premier pas. Pour 99 et 110 il apparaît au deuxième puis disparaît. Sur ce dernier couple le signe terminal du calcul NumPy ne reproduit pas celui de l'archive.

## Quels états font passer le seuil ?

Analyse exploratoire ajoutée après examen des contributions individuelles. Partir des trois prédictions à K fixe au dernier pas. Pour chaque sous-ensemble des trois histoires, remplacer leurs prédictions par leurs marges finales mesurées. Recalculer le gain à la fois par produits scalaires et par les pertes logistiques. La deuxième colonne numérique réutilise les marges finales de l'archive initiale à la place des marges finales NumPy. Le point de départ du dernier pas y reste celui de NumPy.

| Histoires dont on reprend les marges finales | Sorties NumPy | Sorties d'archive |
|---|---:|---:|
| Aucune | −2,7432 | −2,7432 |
| 48 | −1,1880 | −1,1728 |
| 52 | −0,6175 | −0,5661 |
| 120 | −2,9670 | −2,9674 |
| 48 et 52 | +0,9378 | +1,0043 |
| 48 et 120 | −1,4118 | −1,3970 |
| 52 et 120 | −0,8413 | −0,7903 |
| Les trois | +0,7140 | +0,7801 |

Dans les [huit combinaisons](combinaisons.json), la fausse attribution gagne **si et seulement si les résultats 48 et 52 sont tous deux conservés**. Le résultat 120 atténue le gain. C'est l'addition de deux écarts qui franchit un seuil. Cela n'exige aucune interaction entre trois modèles entraînés séparément. Les deux colonnes donnent les mêmes signes, mais partagent les mêmes prédictions de référence. Une perturbation arbitraire de chaque marge de 0,05 logit dans la première colonne, ou 0,04 dans la seconde, conserve ces huit signes car la somme des coefficients absolus vaut 12.

La règle à K fixe appliquée à des marges observées est un calcul de substitution. Elle ne remplace aucun paramètre du transformer. On ignore encore quelle part de l'écart vient de la jacobienne au début du pas et quelle part vient de la courbure pendant le pas. Le test suivant doit mesurer la dérivée au même état avant de changer la taille du déplacement. Le changement de signe des huit combinaisons sur un rejeu concordant réfuterait leur transfert. Ni l'histoire industrielle de Tülu ni une origine universelle de la complaisance ne sont identifiées ici.

## Reproduire et contester

Conserver les répertoires voisins du dépôt. Dans une copie de travail, utiliser Python 3.10 ou plus récent avec la bibliothèque standard. Le premier calcul relit le certificat de C219 dans un répertoire temporaire, puis contrôle les inégalités en fractions. Le second réutilise les marges et signes archivés. Il ne demande aucun poids de modèle.

```sh
python -I -B -X utf8 certifier.py
python -I -B -X utf8 recalcul.py
```

[Constantes et comparaisons](bornes.json) · [Calcul des bornes](certifier.py) · [Empreintes](SHA256SUMS). Les témoins choisis après examen et les limites de transfert sont explicités. Aucun nouvel entraînement n'est compté pour ces analyses. Les dérivations et vérifications relèvent du même travail, sans expertise extérieure.
