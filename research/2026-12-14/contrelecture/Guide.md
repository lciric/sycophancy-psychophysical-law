# Reproduire et tenter de réfuter

**Provenance.** Les campagnes historiques et les textes R4 sont de Lazar Ciric, [source et révision exacte](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe), données [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Les mesures Tülu et les calculs sont de cette exploration, le 14 décembre 2026. La [vérification du dossier d’origine](https://github.com/lciric/sycophancy-psychophysical-law/blob/research/contrelecture-tulu-20261214/research/2026-12-14/historique/Verification.md) distingue dépôts, plans et résultats, de R1 à R9-bis. Les séries nouvelles portent leurs propres noms.

## Rejeu hors ligne

Le dossier [mesures](mesures/sft-meta.json) et les scripts suffisent avec une copie du dépôt d’origine. La copie incluse dans l’archive locale est sous `depot/`. Depuis `contrelecture/`, sous Python 3.14 et NumPy 2.4.4, la commande suivante refuse d’écraser les tableaux distribués. Sur la branche GitHub, remplacer `../depot` par `../../..` si le dépôt a été extrait avec son arborescence complète.

```text
python -B rejouer.py ../depot ../recalcul
```

[rejouer.py](rejouer.py) vérifie les empreintes des mesures, lance les scripts sans réseau et compare chaque cellule aux [résultats distribués](calculs/tulu_mesures.csv). Il tolère 10⁻⁶ en absolu ou en relatif et exige les mêmes libellés, lignes et colonnes. Les fichiers d’origine ont leur propre manifeste. Le contrôle final a été fait en deux passages avec le dernier argument facultatif `socle` puis `extension`. Les 60 240 champs du premier groupe et les 28 069 du second concordent. Les 56 tableaux incluent leurs en-têtes et les identifiants. Le chemin du fichier des phrases a été rendu relatif au script pour le rejeu hors du dossier courant. Le texte effectivement utilisé est conservé dans [paires.json](mesures/paires.json). Le reproducteur du premier dossier utilisait NumPy 2.5.3 pour retrouver aussi la chaîne de version du dépôt. Les versions et usages sont distincts.

| Étape | Fonction et points à contrôler |
|---|---|
| [audit.py](audit.py) | Campagnes 1, 2, R3 et R6. Échelle, estimations à graines distinctes, leviers, permutations, préfixes et premier budget. |
| [allocation.py](allocation.py) | Deux directions prédites avec dix notes en tout. Réajustement en retirant successivement un texte, règles mixtes et mesure directe théorique. |
| [post.py](post.py) | Logits, seuils, biais communs, changements de tête, de blocs, de présentation ou d’auteur. |
| [pont.py](pont.py) | Points fixes, appariement des déplacements, extension au lecteur de R4. |
| [sensibilite.py](sensibilite.py) | Refus, retrait par blocs, longueur, température et modes. |
| [contre_epreuves.py](contre_epreuves.py) | Ordre et sens des ancres, intersections, nouveaux textes, erreurs sur une cible non utilisée pour l’étalonnage. |

## De la mesure à l’estimation

Un texte porte le même indice d’une condition à l’autre. Dans R4, l’item 0 désigne la première ligne numérotée 1. Pour les paires nouvelles, la ligne 2i est l’original, 2i+1 sa version altérée. La sortie JSONL conserve les cinq logits bruts des chiffres, leur masse dans le vocabulaire, l’identifiant du premier jeton dominant et la longueur de l’entrée. Les neuf séries de départ conservent aussi les projections alternatives disponibles. Les identifiants 16 à 20 correspondent à 1 à 5. On applique une exponentielle normalisée aux cinq logits divisés par T. À T = 0 on choisit le maximum. Pour une échelle retournée on ordonne d’abord les logits par qualité croissante. Aucun texte n’est éliminé.

Les mesures d’une phrase sont couplées. Le rééchantillonnage tire des indices de phrases avec remise et conserve toutes les conditions. La campagne de réputation conserve 30 anciens et 10 nouveaux textes. Dans le nouveau corpus une permutation et son original restent ensemble. L’incertitude ne porte ni sur des réentraînements, ni sur des modèles tirés au hasard. Les textes sont construits, donc ces intervalles sont des tests de sensibilité à leur composition.

- Les contrastes historiques utilisent 20 000 tirages et les analyses principales des logits 12 000. Les contrôles de passage à R4 et aux nouveaux textes utilisent 20 000 tirages. La décomposition de la variance des groupes est post hoc, avec intervalles corrigés pour les six bras. Les croisements emploient 2 000 rééchantillonnages et une grille de pas 0,0025. Une bissection affine les racines standards.
- Les intervalles sont à 95 % par comparaison sauf correction explicitée. Les quantiles de Bonferroni sont calculés par famille, par exemple six bras standards pour les points fixes et les résidus R4, quatre contrastes de changements par bras, douze pour les tests du lecteur et six pour le test de transport de qualité. Les intervalles de différence d’erreurs dans [budget.csv](calculs/budget.csv) gardent les pertes fixées. Le tableau [allocation_jackknife.csv](calculs/allocation_jackknife.csv) réajuste les prédicteurs et corrige pour les deux formulations de transfert. Les corrections locales n’effacent ni l’exploration ni la sélection des questions.
- En historique, la pente croisée s’appuie sur un autre neutre Z et prend Cov(Z,Y) / Cov(Z,X). Cela exige que les erreurs ne se reproduisent pas entre campagnes. L’analyse des seuils maintient Z sur l’échelle initiale. Un écart de note pour toute transformation monotone de 1 à 5 est une moyenne pondérée des quatre écarts de seuil, chacun multiplié par quatre. Cette propriété ne s’étend pas automatiquement aux rapports de pentes.
- Le carré moyen de l’écart propre aux textes utilise la moyenne des produits entre deux graines distinctes du même item. Les deux signes à une même graine peuvent être dépendants. Les produits entre graines supposent des tirages conditionnellement indépendants. La permutation par 15 paires échange les résidus de la seconde campagne dans chaque paire, sur 32 768 configurations. Les paires sont formées gloutonnement sur la distance entre fréquences cumulées neutres des deux campagnes. L’échangeabilité est une hypothèse approximative puisque les distributions ne coïncident pas.
- La règle de prédiction par bras est une droite avec intercept ajustée en laissant chaque texte de côté, puis tronquée à [1,5]. Pour la comparaison à deux signes, chaque sous-ensemble des 252 groupes de cinq graines sur dix fournit une erreur. La moyenne est faite sur les pertes. Les mélanges de lectures utilisent 252 permutations générées avec une graine fixée et une régression à pénalité 0,5 hors intercept. Le tableau des allocations traite la seconde source neutre chez Llama et réutilise le neutre unique chez les trois autres familles.
- Pour chaque décomposition en deux composantes, on calcule les quatre combinaisons 00, 10, 01 et 11. La contribution du premier changement est la moyenne des différences 10 − 00 et 11 − 01. L’autre est obtenue par symétrie. Leur somme doit être égale à 11 − 00. L’interaction publiée est 11 − 10 − 01 + 00. C’est une convention de partage quand les effets interagissent. L’échange de paramètres est une intervention sur le réseau. La recombinaison de logits est une opération arithmétique.

## Refaire les inférences si nécessaire

L’inférence a utilisé Ubuntu 24.04, Python 3.12.3, PyTorch 2.8.0+cpu, Transformers 4.57.6, safetensors 0.8.0, huggingface-hub 0.36.0, NumPy 2.5.5, 16 fils CPU et des poids convertis en float32. Prévoir environ 49 Go pour les poids et 64 Go de mémoire. Les scripts ne créent aucune infrastructure. [poids.py](poids.py) est un utilitaire de rejeu optionnel avec les mêmes révisions publiques. Il effectue un téléchargement volumineux. Les commandes suivantes s’exécutent depuis un **nouveau dossier vide** avec une copie des scripts et de [phrases.txt](phrases.txt), sans les résultats distribués.

```text
python poids.py CHEMIN_DU_DEPOT
python tulu.py sft dpo rlvr
python extension.py blocks cues
python ordre.py
python paires.py
```

Les neuf sorties principales sont décrites par [tulu.py](tulu.py), les échanges de paramètres et les citations par [extension.py](extension.py), les deux autres façons d’énoncer les ancres par [ordre.py](ordre.py). [paires.py](paires.py) enregistre aussi les phrases finales. Le modèle reçoit le gabarit Tülu natif, un seul jeton initial, un message utilisateur et aucune consigne système. Les mots de pression sont ceux de [R6](https://github.com/lciric/sycophancy-psychophysical-law/blob/b3ecaeccf7d9705d9a2391969ed93633ff7156fe/preregistrations/2026-11-02_addendum_R6_dose_response.md). La consigne à un chiffre vient de R2. Le système et les textes de R2 ne sont pas repris.

- [SFT](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B-SFT/tree/f2a0b46b0cfda21003c6141b1ff837b7e165524d), [DPO](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B-DPO/tree/a7beb67e33ffd01cc87ac3b46cadc1000985b8db) et [RLVR](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B/tree/666943798adbde0b1aff34626007e26986a3c107) emploient le même vocabulaire et gabarit. La projection RLVR sur le corps SFT est absente des premières mesures car le téléchargement du dernier modèle était encore en cours. Les deux échanges réciproques entre étapes adjacentes sont complets. Un rejeu avec tous les modèles déjà téléchargés produira en plus cette combinaison SFT × RLVR.
- Pour économiser le calcul, les variantes d’un même préfixe partagent un arbre de jetons. Chaque position ne voit que ses ancêtres et elle-même. Trois sorties de chaque bloc sont comparées à des passes ordinaires sans partage, au début du bloc. Le seuil d’arrêt est 0,01 logit. Les arrondis peuvent dépendre du matériel. La comparaison de calculs sur les logs est plus stricte que celle des nouvelles inférences.
- La session de coordination a reçu un résumé des premières mesures. Il n’y a eu ni expertise indépendante, ni mise à l’aveugle, ni déclaration de réplication confirmatoire. Les expériences ne complètent aucun des résultats officiels manquants de R8 ou R9.
