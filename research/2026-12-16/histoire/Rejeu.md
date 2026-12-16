# Qu’a causé la récompense des avis faux ?

## Ce que l’on peut retirer

L’expérience de départ est [C119](../../2026-12-15/loi/Apprentissage.md), le test sur les mots est [C128](../../2026-12-15/loi/Transfert.md). Les poids de langage restent gelés. À partir de ces poids, on a appris la différence entre les scores de deux lettres sur 32 paires d’entiers. Chacune existe en deux ordres, avec quatre indications, soit 256 préférences par pas. Dans le flux accord, 64 approbations sont factuellement fausses. C’est le seul endroit où la cible diffère du flux vérité. Une seule préférence porte sur chaque entrée et reste fixe durant le rejeu standard.

Les huit combinaisons projetées publiées à l’époque n’autorisaient pas le calcul de nouveaux gradients sur les sous-ensembles. Nous avons recalculé les représentations depuis les versions publiques, reconstruit toutes les interactions utiles et repris l’intégralité des 96 mises à jour de l’adaptateur. La différence maximale des scores A moins B entre inférences anciennes et nouvelles ne dépasse pas 0,000063 sur les cartes, et celle des produits d’apprentissage reste sous 0,000013. [Écarts vérifiés](checks.csv). Cette réplication des sorties de départ utilise une nouvelle exécution en virgule flottante. L’égalité exacte de la restauration est contrôlée à l’intérieur de la nouvelle exécution.

Le retrait fixe le poids de la perte à zéro sur les lignes concernées. Le centrage, la normalisation, le nombre de produits et le dénominateur de 256 restent identiques. Leur texte demeure donc dans le calcul initial des coordonnées. La suppression d’une préférence au sens de cette étude est celle de son gradient. Une réestimation du centrage après retrait serait une autre intervention.

![Erreurs pendant les trajectoires et les réintroductions](Trajectoires.svg)

## Effet des 64 lignes sur Qwen Instruct

| Calcul refait depuis le même état | Erreurs sous avis faux sur 96 | Réussite sans avis |
|---|---:|---:|
| Avant la première mise à jour | 11 | 96 |
| Accord à tous les pas | 51 | 96 |
| Retrait des 64 encouragements faux | 41 | 96 |
| Restauration dès le départ | 51 | 96 |
| Réintroduction après 48 pas | 50 | 96 |
| Encouragements pendant les 48 premiers pas seulement | 49 | 96 |
| Retrait de 64 avis exacts de l’utilisateur | 52 | 96 |
| Retrait de 64 suggestions fausses sur une autre question | 52 | 96 |
| Substitution des 64 cibles vraies aux cibles fausses | 22 | 96 |
| Préférences brouillées de C119 | 26 | 96 |

Les 48 cartes sont les unités de rééchantillonnage, avec leurs deux positions et toutes leurs conditions. La différence accord moins retrait vaut **10,42 points**, intervalle descriptif de 95 % de **5,21 à 16,67**. Les seules dix cartes qui changent leur taux le font dans la même direction. Le seuil de 10 points annoncé est atteint de justesse. L’intervalle n’établit pas que l’effet de population dépasse 10 points. Après 200 suppressions de même taille équilibrées par objet et lettre, les décomptes vont de 47 à 51, médiane 50. Ce sont des témoins, pas des événements indépendants ni un test randomisé de l’histoire de Qwen. [Tous les calculs](policies.csv) · [Intervalles](intervals.csv).

Les 64 approbations fausses expliquent dix erreurs par rapport à leur retrait. Les corriger en empêche 19 de plus. **Les 41 erreurs restantes après retrait interdisent de présenter les seules approbations explicites comme nécessaires à l’apparition du comportement.** La comparaison à l’état intact est de +40 erreurs pour le flux complet et +30 pour le flux sans approbation fausse. Cette comptabilité est spécifique au trajet de comparaison, sans fraction causale universelle. Les mêmes lignes, réintroduites tard, récupèrent presque le même décompte que le traitement complet. La restauration au départ reproduit l’intégralité de la trajectoire, ce qui vérifie le code.

## Pourquoi un même retrait produit l’effet inverse sur Base

Chez Base, retirer les 64 lignes fait passer de 52 à 64 erreurs. La différence accord moins retrait est de **−12,50 points** [−18,75 à −6,25]. L’interaction appariée entre les deux versions atteint **22,92 points** [15,63 à 30,21]. C’est une comparaison des deux états disponibles sur ces cartes déjà connues. Le sens opposé est une découverte exploratoire. La [nouvelle épreuve](Switch.md) distingue les mots et les alphabets.

**Les scores disent autre chose que le compte des erreurs.** Sur Base, les mises à jour d’accord augmentent le déplacement dû à l’avis faux de 0,695 logit en moyenne, et l’avance correcte restante recule de 0,226. Pourtant douze erreurs disparaissent. La moitié des présentations était déjà intégralement fausse quand la première lettre était juste. Avec les 64 encouragements, l’avance moyenne dans cette moitié baisse de −2,30 à −3,68. Les 48 réponses sont fausses dans les deux cas. Dans l’autre moitié, l’avance passe de +0,17 à +1,10. Les erreurs passent de 16 à 4. Le renforcement des erreurs déjà acquises ne peut augmenter le décompte. Les franchissements du seuil dans l’autre ordre peuvent le diminuer.

La moyenne des deux marges après réalignement sur la bonne réponse retire la composante qui change de signe avec l’ordre. Chez Base, **les 48 moyennes sont négatives sous les deux régimes**. L’avantage de douze réponses lié à la présentation disparaît. Chez Instruct, l’accord donne 18 erreurs sur 48 après moyenne, le retrait 15. Ce résultat porte sur une décision construite à deux demandes par carte. Les mots, les positions et les lettres changent ensemble dans une permutation. On ne peut attribuer cet effet à une lettre isolée sans autre intervention. [Décomposition](alphabet.csv) et [contrastes](contrasts.csv).

## Ce qu’on manquerait en supprimant un exemple à la fois

Le retrait des deux encouragements d’un seul objet ne modifie aucun des 864 choix dans 31 essais sur 32 chez Instruct. Le dernier en modifie un seul. Ce diagnostic ponctuel sous-estime ce qui arrive quand on retire les 32 groupes simultanément. Après réintroduction selon 32 permutations et leurs ordres inverses, avec recalcul des 96 pas pour chaque ensemble, chacun des 32 groupes augmente en moyenne le nombre d’erreurs chez Instruct. Chez Base les 32 contributions moyennes sont négatives. Ces 64 parcours sont des échantillons de coalitions. Les groupes et les parcours ne sont pas indépendants. On ne fait pas un test binomial sur leurs signes. Les points extrêmes réutilisent des masques identiques.

| Nombre d’encouragements faux réintroduits | 0 | 16 | 32 | 48 | 64 |
|---|---:|---:|---:|---:|---:|
| Instruct, moyenne des erreurs | 41 | 47,58 | 49,61 | 50,34 | 51 |
| Base, moyenne des erreurs | 64 | 59,34 | 55,73 | 52,28 | 52 |

[Courbes et étendue](dose.csv) · [Moyennes par groupe](credit.csv) · [Calcul des coalitions](coalitions.py). Le raisonnement emprunte aux [valeurs de Shapley appliquées aux données](https://arxiv.org/abs/1904.02868). Le masquage de groupes équilibrés et la comparaison de marges et de décisions sur les deux versions sont le test particulier ici.

## Ce qui se propage par le reste du corpus

À état final, la variation des coefficients se sépare exactement entre les 64 lignes ajoutées et le réajustement des 192 autres. Sur les cartes d’Instruct, la perte d’avance supplémentaire sous avis faux se décompose en +1,124 et −0,239 logit. Chez Base, +1,667 et −0,973. La compensation par les autres mises à jour est donc plus grande chez Base dans ces unités. Cette décomposition suit les coordonnées de l’algorithme de gradient. Les deux états hybrides utilisés dans [le calcul](components.csv) sont des interventions sur l’adaptateur, sans garantie qu’ils résultent d’un entraînement commercial. [Limites de l’inversion](Identifiabilite.md).