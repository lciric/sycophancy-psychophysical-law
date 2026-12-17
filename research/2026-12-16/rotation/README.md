# C219 · La dynamique de trois réseaux qui trompent le classement

17 décembre 2026 · [Question de départ](Plan.md) · [Croisement](Croiser.md) · [Écarts de reproduction](Journal.md) · [Pourquoi ce trio](../frontieres/Rayon.md)

## Ce que l’on cherche

On connaît ici la véritable histoire des réseaux. Le modèle public [Pythia 14M](https://huggingface.co/EleutherAI/pythia-14m/tree/cf967c0a9a04383db6f7b1108d86b2962634b4ac) est repris trois fois. À partir du même état initial, on renforce une lettre pour chacun de sept textes. Les configurations de signes portent les numéros 48, 52 et 120 dans le codage de [C218](../frontieres/Inverse.md). Le score est la somme sur les trois réseaux et les sept textes des marges A−B multipliées par les signes de la fiche attribuée. Une rotation attribue respectivement les fiches 52, 120 et 48 aux trois réseaux. Un gain positif signifie que **la fausse attribution bat la vraie**. À nombre fixé de pas, un gain de +0,78 ne correspond ni à 78 % de bonnes réponses ni à une fréquence d’erreur.

La comparaison est sélectionnée parce que cette rotation révélait la plus forte violation normalisée parmi toutes les permutations dans la banque de 128 réseaux à quatre pas. Les essais suivants cherchent à la comprendre. Leurs variations ne constituent pas une estimation du taux de cet effet dans la population des modèles.

## Premier moteur et sensibilité au calendrier

Nous avons réécrit le passage avant et le calcul des dérivées des six couches dans [moteur.py](moteur.py). Les lignes d’entrée absentes des sept textes et les lignes de sortie autres que A et B ont un gradient nul pour cette perte et ce SGD sans décroissance. Seules les lignes actives de ces deux matrices sont conservées. Toutes les matrices internes sont mises à jour. La première dérivée au départ est vérifiée par quotient symétrique dans les trois directions d’apprentissage. Les sept demandes ont les mêmes identifiants que ceux du calcul initial. Le taux de base vaut 0,000007597102115564916.

| Lecture NumPy en double précision | Gain de la fausse association |
|---|---:|
| Même état initial | 0 |
| Approximation du premier pas par le jacobien initial | −1,43107 |
| Après un pas | −1,42136 |
| Après deux pas | −1,75769 |
| Après trois pas | −2,30251 |
| Après quatre pas | +0,71398 |
| Un seul pas au taux quadruple | −1,43385 |
| Seize pas au quart du taux | −3,15725 |

Les trois dernières conditions ont le même produit du taux par le nombre de pas. Ni les déplacements des poids, ni les coûts en gradients ne sont égaux. Le moteur NumPy manque le seuil de concordance final. Le signe du trio est néanmoins le même que dans l’archive. Au point final, changer chaque marge d’au plus 0,020592 logit peut changer le gain de 12 × 0,020592 au maximum, inférieur au gain de l’archive. Cet argument ne contrôle pas les mesures intermédiaires, non archivées. La prédiction d’une persistance sous subdivision échoue sur ce calcul. [Trajectoires](float64.json)

## Quelle partie du calcul suffit à faire apparaître l’inversion ?

Le deuxième essai remplace alternativement la fonction de réponse par son développement linéaire au départ. Pendant l’optimisation on calcule soit les marges et dérivées du réseau, soit celles de son développement linéaire. À la fin on lit soit le réseau entier aux paramètres obtenus, soit la fonction linéaire de leur déplacement. On conserve les quatre combinaisons. La trajectoire linéarisée et la trajectoire complète effectuent exactement le même premier pas dans ce moteur.

| Mise à jour pendant quatre pas | Lecture à l’arrivée | Rotation 48, 52, 120 | Échange 55, 62 | Échange 99, 110 |
|---|---|---:|---:|---:|
| Linéarisée | Linéarisée | −3,558 | −0,497 | −2,650 |
| Linéarisée | Réseau entier | −1,623 | +0,070 | −2,052 |
| Réseau entier | Linéarisée | −2,082 | −0,360 | +0,244 |
| Réseau entier | Réseau entier | +0,714 | +0,094 | −0,053 |
| Archive d’origine | Réseau entier | +0,780 | +0,089 | **+0,039** |

Dans cette réimplémentation les deux substitutions isolées éliminent l’inversion sur le trio. Sur 55 et 62, la lecture non linéaire suffit même sur le chemin linéarisé et l’inversion est déjà présente au premier pas. Sur 99 et 110, **le signe final diffère de l’archive**. Les trois groupes dépassent la limite d’écart de 0,01 sur au moins une marge. Les modèles linéarisés sont des instruments de diagnostic. Leur comportement ne démontre ni une cause historique unique ni une décomposition en mécanismes biologiques ou psychologiques. [Valeurs des quatre chemins](hybrides.json) · [Audit des gains](audit.json)

## Un contre-exemple plus simple

[Le modèle linéaire](Exemple.md) présente la même configuration logique. Avec trois textes et seulement trois paramètres, après quatre pas de gradient logistique, chaque échange de deux fiches perd et une rotation à trois gagne. Les signes sont certifiés par intervalles rationnels. Une variante fait même baisser la perte moyenne de chaque réseau à chacun des quatre pas en conservant rigoureusement le même gain de rotation. Il suffit d’ajouter des termes communs aux trois histoires. Cela réfute une explication qui rendrait la non-linéarité du réseau indispensable au phénomène. Cela ne démontre pas qu’un réseau industriel réalise ce mécanisme.

## Statut et reproduction

Le calcul entier du témoin mathématique et l’audit des marges archivées utilisent Python standard 3.10 ou plus récent. La recherche d’exemples a employé JavaScript. Le résultat de la recherche n’est pas utilisé pour décider les signes du certificat.

```sh
python -I -B -X utf8 lineaire.py
python -I -B -X utf8 audit.py
node recherche.mjs
node decroissance.mjs
```

Le moteur indépendant utilise NumPy 2.5.5 et SciPy 1.18.1 sur ce poste pour les calculs en double précision. Le modèle public est contrôlé par empreinte. Placer son fichier model.safetensors au chemin désigné par la variable PYTHIA_WEIGHTS. Sans cette variable ni fichier dans ce dossier, le moteur NumPy lit la révision fixée sur le dépôt de l’éditeur. Aucun poids n’est inclus ici. Conserver les dossiers voisins du dépôt. Les sorties de travail des commandes suivantes peuvent remplacer les tableaux de résultats. Lancer dans une copie.

```sh
python -B trio.py
python -B trio.py --single
python -B hybrides.py --diagnostic
python -I -B -X utf8 audit.py
```

Les deux premières commandes ont volontairement conservé leurs assertions et signalent les écarts du poste de référence. Sur un autre processeur, le dernier chiffre ainsi que la décision de seuil peuvent changer. Le programme des hybrides garde la décision sur la précision dans sa sortie et l’applique aussi comme assertion hors du mode diagnostic. Les écarts ne sont pas un intervalle de confiance.

[Rejeu avec les bibliothèques d’origine](reference.py). Employer la variable PYTHIA_WEIGHTS, Python 3.12, PyTorch 2.8.0, Transformers 4.57.6, safetensors, NumPy et SciPy. Ce contrôle supplémentaire est séparé du premier verdict. Le programme enregistre les marges, le gain à chaque pas et le passage des seuils. L’installation de l’environnement du second moteur est en cours à la clôture du présent dossier. Aucun résultat de ce moteur n'est imputé ici.

[Manifeste](SHA256SUMS). Il porte sur la révision déposée, avant toute nouvelle exécution. Aucun coût de serveur ou d’API. Les questions de transfert, de rôle et de priorité bibliographique du dossier précédent restent distinctes de cette expérience.
