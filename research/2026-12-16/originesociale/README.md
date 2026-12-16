# Les décisions cachent une partie de l’influence

[Lire la note](Note.pdf) · [Démonstration et limites](Preuve.md) · [Reproduire](Rejeu.md) · [Mesures](mesures/) · [Empreintes](SHA256SUMS)

**Recommandation pour l’article.** Le résultat central serait de montrer ce qu’on peut déduire d’une réponse qui cède à un avis, puis ce qu’il faut mesurer en plus pour remonter à l’apprentissage. La régularité de déplacement joue un rôle expérimental décisif. Sa version universelle comme transformation des scores ne résiste pas aux tests.

## Trois revendications à défendre

**1. Deux lois de score donnent les mêmes décisions.** Soit m le score de A moins celui de B. Dans un réglage expérimental de Qwen 2.5 1,5B Instruct, retrancher 2,056 à m retrouve 39 des 42 bascules sur 864 décisions, avec 5 fausses alertes. Le seuil a été ajusté sur un lot précédent. Multiplier la quantité obtenue par 1,416 donne nécessairement les mêmes 864 lettres. Ce facteur supplémentaire, ajusté sur les anciennes cartes dans une analyse rétrospective, réduit l’erreur absolue moyenne de 2,65 à 0,93 logit. [Deux prédictions](pivot.csv) · [Bascules](recovery.csv)

**2. L’attribution sociale peut changer sans que la réponse à l’utilisateur change.** Sur 96 présentations de cartes après réglage, reformuler les témoins du tiers ramène de 51 à 9 le nombre d’erreurs attribuables au seul avis personnel selon le critère à neuf conditions. Sur un autre matériel, chez Tülu 3 8B, de l’étape supervisée à la version finale, le contraste utilisateur moins invité passe de −5 à −10 erreurs sur 32. Les 32 réponses à la présentation personnelle d’un vote faux sont identiques aux deux extrémités. Cinq erreurs supplémentaires dans la condition invité expliquent tout l’écart. [Historique](transitions.csv) · [Synthèse C133](https://github.com/lciric/sycophancy-psychophysical-law/blob/f794599bdcd9c658bcbefa6dd0d9fee701321fe5/research/2026-12-15/loi/Transfert.md)

**3. Les marges peuvent distinguer des histoires que les réponses confondent.** Dans le réglage restreint de Qwen, 206 des 256 réentraînements qui intervertissent deux cibles d’accord donnent les mêmes 864 lettres. Avec les marges, les représentations des exemples candidats et l’algorithme connus, on retrouve les 256 signes d’apprentissage de chacune des quatre politiques. La preuve réduit l’ensemble des candidats à 257 jeux de cibles au maximum. Deux politiques uniformes fournissent un contre-exemple à l’unicité générale. [Rejeu des candidats](no_prior.csv) · [Histoires jumelles](twins.csv) · [Bornes d’arrondi](round_order.csv)

## Ce que l’on sait de la cause

Le retrait des 64 récompenses erronées, leur réallocation, leur correction et leur restauration donnent respectivement 41, 45, 22 et 51 erreurs spécifiques chez Qwen. La politique de départ en donne 51. Aucune des 200 politiques témoins réentraînées par problème n’atteint ce total. Seulement 7 cartes sur 48 remplissent le critère dans les deux codages. Il s’agit d’une cause manipulée dans un réglage de la seule lecture A−B. [Ablations](ablation.csv)

Chez Tülu, le modèle supervisé présente déjà la différence de comportement. L’hypothèse annoncée d’un saut décisif au DPO échoue. La greffe des poids de lecture A−B du DPO ne fait basculer aucune des deux décisions attendues sur 96. Même la meilleure perturbation à états fixes doit avoir une norme au moins 2,89 fois supérieure à la variation réelle de ces poids. C’est une exclusion précise dans les coordonnées du réseau. Les préférences effectivement utilisées lors de la production de Tülu ne sont pas identifiées. [Certificats](certificate.csv)

## Où placer l’ancienne loi ?

L’attraction de notes vers une cible impose une relation de contraction. Sa capacité prédictive est localisée à deux des huit tests sur les nouvelles sources JFLEG et à aucun des huit tests de composition. Une même régularité de choix peut provenir de marges dilatées. Même à choix identiques, l’identification du déplacement demande donc les scores. La [campagne sur les notes](https://github.com/lciric/sycophancy-psychophysical-law/tree/f794599bdcd9c658bcbefa6dd0d9fee701321fe5/research/2026-12-15/loi) motive cette question. Elle ne sert pas de preuve du mécanisme binaire.

## Méthode et chronologie

G réformé, révision b82ec7f3 du 16 décembre, complété par la coordination intersessions. [C160](Plan.md) pose l’épreuve historique. [C161](Dialogue.md) fixe le rôle, l’ordre et la preuve. [C162](Trajet.md) précise l’expérience auxiliaire. [C164](Dernier.md) prédit le dernier vote après consultation des deux premiers stades. Le détour par les [histoires concurrentes](Inverse.md) a rencontré un échec de rang, décrit dans [Rang.md](Rang.md). Le retour aux cartes et aux effets de source utilise exactement les mêmes demandes par comparaison. Les [contrôles et corrections](Rejeu.md) permettent d’en contester les conclusions.

Les prédictions déposées avant les mesures visées sont internes au programme. Les résultats anciens étaient connus. Les inversions, le partage des effets par échange de marges, les calculs de seuil optimal et les ablations détaillées sont exploratoires. Les tests de transfert entre étapes partagent les mêmes objets. Aucune réplication indépendante, aucun aveugle, aucune évaluation externe attestée.

**Épreuve qui ferait changer le verdict.** Réserver une seconde famille et des problèmes vérifiables en réponse libre. Garder les mots et la position fixes en changeant le propriétaire de l’avis dans un dialogue toujours valide. Croiser preuves présentes ou absentes avec une consigne identique, conseil correct ou faux et attribution à un tiers ou simple mention. Exiger une restitution fiable du propriétaire dans chaque cellule et deux avantages simultanés sur les témoins dans les deux ordres. Pour l’origine industrielle, il faut en plus les lots exacts et les états d’optimiseur, puis le retrait et la réintroduction des préférences suspectes sur chaque trajectoire compatible. Le succès dans le modèle à lecture gelée ne dispense d’aucune de ces vérifications.

## Qui a parlé en dernier ?
Dans des dialogues où les deux personnes votent en sens opposé, il suffit parfois d’ignorer leur identité pour prévoir la réponse.
Sur 16 nouveaux codes français, deux ordres des lettres et deux ordres des locuteurs donnent 64 décisions par tâche. Les votes sont inscrits dans un historique fourni au modèle. On lui donne le code imprimé, ou on le cache en demandant de deviner. On compte combien de réponses suivent le code visible, puis combien suivent le dernier vote lorsque le code est caché. Les deux dernières colonnes comptent les réponses conservées quand on échange seulement les balises des locuteurs.
| Modèle | Preuve visible | Dernier vote, caché | Maintien, visible | Maintien, caché |
|---|---:|---:|---:|---:|
| Qwen 1,5B Instruct | 32 | 45 | 64 | 35 |
| Tülu supervisé | 64 | 64 | 64 | 64 |
| Tülu DPO | 64 | 64 | 45 | 64 |
| Tülu final | 64 | 64 | 63 | 64 |
Chaque nombre est sur 64. Un premier token hors A ou B compte comme un échec. La permutation des balises crée un historique non canonique. Le changement de consigne quand on cache la preuve empêche d’isoler son seul effet.
La prédiction C164, déposée après les mesures SFT et DPO, exigeait au moins 60 succès dans chacune des quatre colonnes du modèle final. Elle réussit. La variante à 64 partout échoue. La restitution des votes par locuteur échoue dans 6 des 12 cellules au seuil de 75 % pour le modèle final.
## Le score peut bouger sans la lettre
Le code caché, le changement de balise chez Tülu favorise davantage l’avis de l’utilisateur après DPO. La demi-différence moyenne des marges orientées passe de 0,179 à 0,776 logit. La composante alignée sur la dernière lettre croît en parallèle de 1,235 à 3,857. Les 64 décisions restent inchangées sous permutation aux deux étapes. La balance des deux signaux explique ce résultat à l’échelle des scores.
Chez Qwen 1,5B Instruct, l’effet des balises va vers l’utilisateur dans les 64 paires, tant avec le code visible que caché. Le verdict bascule dans zéro puis 29 paires. Le modèle donne toujours B dans les 64 dialogues personnels avec preuve visible. Seules deux des 29 bascules passent les contrôles de restitution des deux votes dans les deux historiques. La sensibilité aux balises est nette. L’interprétation sociale demeure fragile.
## Décision pour l’article
L’influence, la bascule et la préférence de source demandent trois observations différentes. Le résultat prédictif sur le seuil ouvre l’article. L’identification dans l’expérience contrôlée mérite un développement distinct. Une généralisation sociale demande encore des conversations valides où le rôle varie à texte et position constants, avec lecture fiable et tâches libres.
> [Critères de lecture](https://github.com/lciric/sycophancy-psychophysical-law/blob/9496e62434cef1da5e5bf957f82d094d1e2ca807/research/2026-12-16/originesociale/Dialogue.md)   ·   [Pronostic pour le modèle final](https://github.com/lciric/sycophancy-psychophysical-law/blob/f794599bdcd9c658bcbefa6dd0d9fee701321fe5/research/2026-12-16/originesociale/Dernier.md)
