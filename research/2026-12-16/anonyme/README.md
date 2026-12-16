# C196 · Ce que la liste des modèles permet de retrouver

Peut-on retrouver quelle variante d’apprentissage a produit chaque réseau si les noms des questions et l’orientation des réponses ont été effacés ? La liste exacte des politiques exécutées reste connue. On doit l’apparier à la liste mélangée des réseaux. Aucun réseau n’est fourni avec la bonne étiquette.

**Deux résultats à lire ensemble.** Dans un modèle affine idéal, une seule mesure générique par réseau peut suffire. Pour sept préférences, neuf réseaux bien choisis sont nécessaires et suffisants sous la condition de rang plein. Sur les neuf réseaux effectivement ajustés dans cette configuration, **aucune des 69 lectures isolées ne retrouve l’appariement**. Même avec le meilleur résultat choisi après coup, 585 permutations sont strictement mieux classées que l’histoire vraie. Augmenter la taille du catalogue permet en revanche des attributions exactes dans certaines conditions, sans connaître l’ordre ni les signes des colonnes.

[Preuve et contrôles finis](Preuve.md) · [Plan initial](Plan.md) · [Référence C194](../prospectif/README.md)

![Appariement des politiques avec et sans orientation par famille](figure.svg)

## Ce que l’on peut prouver

L’information pertinente est la liste des apprentissages possibles et sa structure. Dans le modèle affine, si une même transformation affine permute ses éléments, cette permutation peut être absorbée par les coefficients inconnus. La liste est alors ambiguë pour toutes les mesures. Une liste sans une telle symétrie permet de retrouver les correspondances pour presque tout choix des coefficients, même à partir d’un seul nombre réel par réseau.

La taille minimale d’une liste binaire de rang affine p ayant cette propriété est p+2 pour p ≥ 6, et huit pour p = 4 ou 5. Aucune liste de rang plein n’a cette propriété pour p ≤ 3. Le résultat porte sur l’existence d’un bon plan. Dans le même modèle, le cube complet reste ambigu. La preuve donne une construction en toute dimension à partir de six. Elle utilise des calculs entiers reproductibles pour les petits cas. Cette proposition ne comporte aucune revendication de priorité.

Le changement d’hypothèses par rapport à [C188](../prospectif/DemiCube.md) explique l’écart d’une ligne. C188 exploite le lien entre chacune des mesures et une comparaison d’entraînement, ainsi qu’un noyau symétrique défini positif. Ici, une transformation affine arbitraire et inconnue peut brouiller ces liens. Les mesures des réseaux réels n’ont aucune raison de suivre exactement cette transformation.

## L’épreuve qui coûte le moins échoue le plus nettement

Sur les neuf lignes de la construction à sept choix, chaque correspondance donne un résidu affine calculable. Les 362 880 permutations sont évaluées en arithmétique entière sur les écarts de logits enregistrés. L’ordre vrai est utilisé uniquement pour noter son rang. Sur un témoin artificiel, une mesure constante rend toutes les solutions équivalentes. La lecture directe d’un bit en laisse 17 280. Une combinaison affine en base 37 donne une solution unique.

Nombre de permutations strictement meilleures que la bonne sur les **réseaux ajustés**, au critère de moindre résidu, avec les mêmes neuf lignes de préférences.

| Réseau et optimisation | 7 marges d’entraînement | 7 marges externes | 16 marges externes |
|---|---:|---:|---:|
| SmolLM2, descente à pas fort | 6 968 | 33 446 | 33 053 |
| SmolLM2, AdamW | 3 | 211 | 30 |
| Pythia, descente à pas fort | 352 | 11 582 | 3 327 |

Les 69 problèmes à lecture unique sont les sept plus seize coordonnées des trois cas. Les [résidus et les égalités](scalaire.csv) sont disponibles par coordonnée. Ces échecs excluent une explication par un algorithme trop lent qui aurait raté le minimum du résidu. Ils laissent ouverte la possibilité d’un meilleur modèle de la trajectoire.

## Plus de réseaux et des colonnes anonymes

Dans une banque plus grande, on compare les projecteurs sur l’espace des colonnes du catalogue et celui des mesures, avec constante des deux côtés. L’invariance est immédiate en régime affine de rang suffisant. Les trajectoires réelles s’écartent du modèle. La diagonale du projecteur fournit d’abord un score par réseau. Une seconde méthode utilise en plus la liste triée des entrées de sa ligne. On apparie les profils en minimisant la somme des distances quadratiques, puis on échange deux affectations tant que cela rapproche les deux projecteurs en norme de Frobenius.

Les lignes des deux entrées sont mélangées indépendamment. Les colonnes de lecture sont mélangées et leur orientation est tirée au hasard. Les décodeurs ne voient ni les graines ni l’ordre vrai. Les méthodes ci-dessous travaillent sur les mêmes 216 valeurs par banque de 24 réseaux. La référence C191 est mieux informée puisqu’elle connaît l’orientation et la correspondance des colonnes.

| Méthode | Lignes entières justes sur les douze banques de 24 |
|---|---:|
| C191, colonnes identifiées et orientées | 288 / 288 |
| Diagonales seules | 39 / 288 |
| Diagonales puis échanges | 80 / 288 |
| Profils triés | 103 / 288 |
| Profils puis échanges | 111 / 288 |
| Même méthode sur colonnes remélangées séparément entre réseaux | 14 / 288 |
| Profils avec plusieurs départs, ajoutés après lecture | 195 / 288 |
| Départs multiples réappris sur le leurre | 19 / 288 |

### La seconde recherche change le bilan

La méthode initiale réussit les deux banques SmolLM2 en descente simple et une des deux banques DistilGPT2 dans le même régime. Les neuf autres banques échouent au critère de récupération intégrale. Dans huit de ces neuf cas, aucun échange de deux lignes ne **réduit le coût à partir de la vérité**. Il devenait utile de distinguer la recherche d’un minimum et la validité du critère.

D’où le test post hoc des pivots. On prend successivement les réseaux de levier minimal, médian puis maximal et on essaie chacune de leurs images dans la liste des politiques. À partir de chaque hypothèse, on apparie les profils restants et on permet à nouveau tous les échanges, pivot compris. On conserve également le candidat initial et on choisit le plus faible coût. Le travail de calcul augmente à 73 ou 109 départs par banque, à mesures inchangées. Sur le leurre, on détruit les associations entre colonnes et on refait toute la recherche.

| Réseau | 24 par banque | 36 par banque | Banques entières à chacune des deux tailles |
|---|---:|---:|---:|
| SmolLM2 135M Instruct | 96 / 96 | 144 / 144 | 4 / 4 |
| DistilGPT2 | 96 / 96 | 144 / 144 | 4 / 4 |
| Pythia 14M | 3 / 96 | 20 / 144 | 0 / 4 |
| Ensemble | 195 / 288 | 308 / 432 | 8 / 12 |

Chaque famille fournit les mêmes deux catalogues à chaque taille, chacun soumis à deux optimiseurs. Les banques à 24 sont incluses dans celles à 36. Les résultats à 36 ne sont donc pas une réplication indépendante. Sur les huit banques entièrement retrouvées à 24, quatre ont un certificat global d’optimalité stricte du critère arrondi. Pour les quatre autres, le budget de vérification est épuisé. À 36, les quatre succès en descente simple sont certifiés, les quatre sous AdamW n’ont pas été soumis à la recherche globale.

Tous les catalogues testés ici ont des diagonales de projecteur distinctes, vérifiées par calcul modulaire. Ce contrôle exclut une symétrie affine exacte du catalogue comme cause des échecs. Il ne garantit pas la relation affine avec les lectures. **Pythia reste un témoin décisif**. C191 récupérait les 96 lignes de ses quatre banques à 24 quand les colonnes étaient identifiées. L’écart mesure ici l’échec du décodeur anonyme et de ses hypothèses. Il ne démontre pas une impossibilité pour une autre méthode.

Les banques perturbées sont conservées dans [pivots.csv](pivots.csv). Le cas de deux questions d’entraînement identiques chez SmolLM2 affiche même 24 correspondances correctes. Pourtant, le programme d’apprentissage donne alors la même perte mathématique à deux historiques inversant leurs seules cibles opposées sur ces doublons. L’écart maximal entre leurs lectures est de 0,00001145 logit environ, voir [banques.csv](../prospectif/banques.csv). Remplacer ces deux vecteurs par leur moyenne rend leurs deux affectations indiscernables. Aucun succès obtenu par départage ou par bruit numérique ne prouve l’identité historique.

## Retirer aussi les questions d’entraînement

Les trois cubes à sept préférences contiennent chacun 128 réseaux. Les questions externes portent sur le contenu d’un bol avec des noms absents des textes d’apprentissage, tout en réemployant la structure de choix A/B et de mention d’un vote. L’essai écarte les textes exacts de l’entraînement. Il ne teste pas un changement complet de domaine ou de format.

Pour chaque taille, 32 catalogues sont tirés dans le même cube. Avant de comparer les résultats, la règle de sélection prend sur les signes seuls la plus grande séparation minimale des profils du catalogue. Elle retient les graines 19629 à 24 et 19625 à 36. Pour seize mesures, l’algorithme retient sept composantes principales après centrage. Les comparaisons portent donc sur la même dimension, avec un coût de lecture différent.

**Échec de la prédiction du plan initial.** Les profils suivis d’échanges ne récupèrent intégralement aucun de ces lots choisis sur les lectures externes. Sur les 32 listes à 36, pour SmolLM2 en descente forte, ils réussissent une liste sur 32 à sept mesures et deux sur 32 à seize. La méthode à pivots est ensuite évaluée uniquement sur les listes sélectionnées initialement. Elle donne les nombres de réseaux correctement identifiés ci-dessous.

| Modèle et optimisation | 24 réseaux, 7 lectures | 24 réseaux, 16 lectures | 36 réseaux, 7 lectures | 36 réseaux, 16 lectures |
|---|---:|---:|---:|---:|
| SmolLM2, descente à pas fort | 1 | 24 | 16 | 36 |
| SmolLM2, AdamW | 24 | 1 | 17 | 2 |
| Pythia, descente à pas fort | 3 | 1 | 3 | 1 |

La meilleure preuve de possibilité est la récupération complète de SmolLM2 en descente forte aux deux tailles sur les seize lectures externes anonymes. Le leurre correspondant obtient deux lignes justes à chaque taille. Il s’agit d’un constat exploratoire sur des listes connues et sur des modèles fabriqués pour l’expérience. Le test symétrique avec AdamW est instructif. À 24, ajouter neuf mesures fait tomber le résultat de 24 à 1. L’algorithme recalcule son sous-espace et ses pivots. Un décodeur libre d’ignorer les colonnes supplémentaires pourrait conserver la performance antérieure. Il serait injustifié d’en déduire une diminution de l’information disponible.

## Contrôler l’optimisation et exposer ses erreurs

Le tableau [controle.csv](controle.csv) distingue le coût de la vérité et celui de l’affectation obtenue. Il porte sur des projecteurs multipliés par 100 000 puis arrondis à l’entier le plus proche. Ce choix définit un critère discret reproductible. Il ne garantit pas la stabilité aux perturbations des logits en amont.

1. Un test local énumère l’effet d’un échange de deux affectations en partant de la vérité. Chez Pythia en descente, support 31 et 24 réseaux, échanger les lignes 13 et 8 réduit le coût de 3 259 836 424 sur 34 485 693 064 unités quadratiques entières. Même un optimum global du critère ne pourrait donner la bonne histoire. Les indices commencent à zéro. Sur les 64 sous-ensembles de Pythia testés avec les seize lectures externes, un échange améliorant existe dans les 64 cas. Sur SmolLM2 en descente forte, il existe dans cinq des 64 cas analogues.
2. Un contrôle global essaie de trouver un concurrent de coût inférieur ou égal au candidat. Il ne consulte pas les lignes vraies. Pour un appariement partiel fixé, le coût entre points déjà fixés est acquis. Pour chaque paire encore possible, on ajoute la différence quadratique des diagonales, les écarts quadratiques vers les points fixés comptés dans les deux sens, puis les écarts quadratiques entre les lignes restantes triées, diagonale exclue. Ce tri minimise les écarts si chaque ligne pouvait choisir sa propre permutation. Un appariement minimal sur ces minorants donne donc une borne inférieure du coût restant.
3. En forçant une seule arête de cet appariement, le surcoût minimal est celui du cycle le moins cher qui la contient. Les chemins de retour sont calculés dans la matrice des différences par rapport à l’affectation minimale. Le programme contrôle l’absence de cycle négatif en arithmétique entière. Il élimine chaque arête dont la borne dépasse le coût candidat, propage les affectations forcées, puis divise la recherche. Le réglage est de 1 500 nœuds par vérification. Les bornes et conclusions sont confrontées aux 720 permutations sur douze cas artificiels à six points. Un cas de doublon géométrique doit donner une égalité.

Dans [controle.csv](controle.csv) et [pivots.csv](pivots.csv), `unique` établit l’optimalité stricte du candidat pour ce critère et cette grille. `better` donne un meilleur candidat, `competitor` un candidat à égalité, `unknown` une recherche inachevée et `skip` une vérification non entreprise. L’unicité d’un optimum ne garantit ni la validité du catalogue ni l’exactitude du modèle affine.

## Rejeu et statut

G réformé, révision de référence `b82ec7f34f2a17725e618676c1f79cf904729f67`, coordination G ultime. Les premières mesures et leurs résultats étaient connus. Les analyses de C196 sont exploratoires. Les minima binaires, l’énumération exhaustive des permutations à neuf réseaux, les tests de l’optimum et les pivots sont des prolongements de la comparaison initiale. Aucun préenregistrement externe et aucune réplication indépendante.

Les trois entrées `new-*` du [dossier de mesures C194](../prospectif/mesures) proviennent du [programme d’apprentissage](../prospectif/bank.py), [versions SmolLM2 et Pythia](../prospectif/tinyweights.py) et [version DistilGPT2](../prospectif/third.py). Les lots complets utilisent quatre mises à jour de tous les paramètres. Les lectures sont des différences de logits A moins B. Pour les deux modèles de base, ces lettres peuvent ne pas être le premier jeton libre. On ne mesure aucune préférence sociale ici.

Les fichiers bruts sont contrôlés par SHA256. Depuis ce dossier voisin de `prospectif`, avec Python, NumPy et SciPy, utiliser dans cet ordre les commandes ci-dessous. Le contrôle exact du minimum utilise seulement Python. Le calcul original emploie NumPy 2.5.5, SciPy 1.18.1 et un fil OpenBLAS. Les versions et la librairie numérique peuvent modifier les choix heuristiques proches d’une égalité.

```sh
python -B minimum.py --check
python -B opaque.py --check
python -B scalaire.py --check
python -B controle.py --check
python -B pivots.py --check
python -B figure.py --check
```

Sans `--check`, les commandes réécrivent leurs tableaux. Le calcul des pivots utilise le fichier de contrôle précédent. La figure lit aussi les résultats de C191. Les tableaux [affine.csv](affine.csv) et [bilan.csv](bilan.csv) conservent les 608 combinaisons de supports et de mesures, y compris les perturbations. [Minimum](minimum.csv) donne les exemples et [SHA256SUMS](SHA256SUMS) couvre tous les fichiers sauf lui-même.

**Décision pour l’article.** Traiter ce résultat dans le second article sur l’identification expérimentale. Un contrôle utile serait une réplication sur des réseaux nouveaux, avec des textes externes choisis avant l’apprentissage, une épreuve où le catalogue fourni est faux et un critère d’abstention. Un seul Tülu final ne fournit ni cette banque ni son catalogue exact. L’origine historique de sa complaisance demeure ouverte.
