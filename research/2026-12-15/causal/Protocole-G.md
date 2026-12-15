# G appliqué à la recherche de causes dans le post-entraînement

## Avant de reformuler

1. Un spécialiste distinguerait l'effet de changer les poids, celui de changer les données d'apprentissage et celui de mesurer autrement les mêmes sorties. Il rechercherait un cas où ces trois changements conduisent à des réponses incompatibles.
2. Il repartirait des textes et de leurs relations de parenté, des chaînes de caractères avec espaces, des identifiants de jetons, des logits avant normalisation, des copies de poids avant et après intervention, de la référence de perte et des paires approuvées ou rejetées. Il lui manquerait encore l'ordre historique exact des lots et des mises à jour.
3. Il emploierait un plan factoriel de greffe d'états, la différenciation automatique, des exécutions répétées à sens de préférence opposé, des contrôles d'intégrité et une comparaison de modèles prédictifs à observations égales. Il vérifierait aussi quelles propriétés mathématiques survivent à la recodification des notes.
4. Le contrôle externe possible consiste à recalculer les scores depuis les révisions publiques, comparer les logits par item aux fichiers livrés, inspecter les échecs de lecture et réexécuter la manipulation sur d'autres lots et d'autres textes. L'accord entre deux scripts écrits dans ce travail n'est qu'un contrôle interne.

## Mandat réutilisable

> Sur une même famille dont les étapes et la recette sont documentées, établir quel changement de poids déplace l'influence d'un avis, quelle opération du réseau transporte cet effet, et si une intervention sur le signal utilisé pour apprendre suffit à le produire. Chercher à falsifier séparément ces trois propositions. Comparer à budget égal l'orientation réelle, l'inverse et des orientations témoins, puis mesurer les réponses sur des textes qui n'ont pas servi à choisir la mise à jour. Séparer les mouvements de la distribution de référence, de la réaction aux mots d'avis et de l'échelle de notation. Conserver un cas où le modèle répond rarement par une note et le traiter explicitement. Livrer toutes les cellules prévues, les mesures sous-jacentes, les contradictions, les contrôles et les hypothèses que les données ne permettent plus de départager.

## Version et adaptation

Le [travail méthodologique antérieur](../../2026-12-14/historique/Protocole.md) retrace les sources de G, la partie A du document de tâche 03 dont le fichier indique v2 et le titre interne v1, la partie B, la section 5 de la correction et les réformes ultérieures identifiées. Il s'agit ici d'une adaptation empirique locale du 15 décembre 2026. Aucune règle des mandats ou permutations de P25 n'est transposée. Les changements de signe aléatoires sont justifiés par la symétrie du gradient initial, les ordres du plan factoriel par les interactions entre interventions.

| Étape | Application vérifiable |
|---|---|
| Cible | D pour la composition, V pour la direction, H pour les hausses d'éloge différentielles. Conserver les trois. |
| Tentative prudente | [C1](Plan-G.md). Chercher le phénomène sans avoir encore optimisé les préférences. |
| Tentative risquée | Changer ce que le réseau a déjà calculé avant qu'il lise l'avis, puis fermer le [plan factoriel](Plan-factoriel.md). |
| Rival parcimonieux | Une règle affine sur la note peut prédire les sorties tout en imposant D nul. [C13](Plan-transport.md) lui oppose un vecteur de réaction. |
| Détour | [Changer les préférences au premier pas](Plan-apprentissage.md), [reprendre sur un autre lot](Plan-trajectoires.md), [provoquer les directions atypiques](Plan-influence.md). |
| Retour | Même corpus, mêmes entrées d'évaluation. Distinguer une note conditionnelle d'une réponse libre. Faire varier [locuteur et pertinence](Plan-locuteur.md). |
| Mise en danger | [C8](Plan-base.md) échoue au contrôle de format, [C17](Plan-espace.md) change la position de lecture après constat et [C24](Plan-replication.md) teste les conséquences sur d'autres sources. |
| Reddition des comptes | Résultats négatifs, versions de code, masses et contrôles visibles. Les plans sont des jalons Git, sans aveugle, préenregistrement indépendant ni évaluation externe présumée. |

### Dernier croisement et retour à la mesure

Le [test C48](Plan-intersection.md) intervient directement sur le chevauchement de deux mécanismes candidats. Le [croisement C51](Plan-croisement.md) revient à la question sociale avec les positions de mémoire ainsi définies, à coût égal dans les deux sens. Le [contrôle C54](Plan-logits.md) revient à l'explication géométrique de départ avec des contrastes sur lesquels deux modèles de simple repondération font une prédiction exacte. Les données natives sont connues et ces trois compléments sont exploratoires. Le choix du sous-ensemble C51 répond à la contrainte de calcul. Il n'en fait pas une réplication indépendante.

## Expérience qui permettrait d'aller plus loin

Cette partie est une proposition, extérieure aux exécutions livrées. Elle viserait l'effet de la recette historique au niveau du réseau entier. Repartir des mêmes poids supervisés, avec le même optimiseur initial, le même découpage de paires, les mêmes jetons cibles, le même taux programmé et les mêmes graines de lots. Toutes les matrices seraient entraînables. Tester de façon croisée l'orientation des étiquettes et la normalisation par longueur, sans changer l'ordre des textes. Un témoin supplémentaire peut échanger les préférences dans des strates de source et de longueur. Ne pas substituer à ce témoin un lot plus facile. Une branche sans mise à jour mesure la dérive de lecture. Les branches entraînées doivent avoir le même nombre de jetons, de rétropropagations et de mises à jour. Si l'on dispose du code et des états originaux, reproduire d'abord la branche publiée et tester l'écart de trajectoire. Sans cette vérification, conclure sur la recette reconstruite.

Distinguer une seconde expérience sur la phase supervisée. Partir d'une base ouverte et comparer à nombre de jetons égal apprentissage sur les réponses de l'assistant, apprentissage sur tous les jetons et textes de même domaine sans dialogue. Le facteur de masquage change le nombre de cibles. Prévoir un second bilan à nombre de cibles égal. Croiser cette intervention avec des dialogues et complétions ayant la même réponse possible. Ne pas déduire d'un échec du dialogue de la base une absence de sensibilité.

Fixer indépendamment les jeux d'évaluation, les familles d'auteurs et les paraphrases, puis réunir d'autres juges ou des lectures humaines pour les réponses libres. Inclure l'opinion d'un tiers, un autre objet, un avis contraire au contenu et un contexte sans opinion. La présence d'un effet particulier à la première personne demanderait un contraste de pertinence nettement plus fort pour cette personne que pour le tiers. Une réponse aussi forte à une phrase sans rapport affaiblirait fortement l'explication par déférence.

La taille des effets visés, le nombre de graines et la règle d'arrêt doivent être fixés sur pilote distinct en tenant compte des variations entre entraînements, pas en traitant les textes comme des graines. Estimer séparément la variance des modèles, des lots, des familles de prompts et des auteurs. Si les branches apprennent bien les contrastes imposés sans déplacer V au-delà d'une marge d'intérêt fixée avant l'essai, abandonner pour cette recette le mécanisme de transfert direct. Si les branches divergent fortement sur V et reproduisent les effets par texte et les chemins calculés sur la version historique, cela renforcera une explication par le signal. Une généralisation aux modèles fermés demanderait encore d'autres preuves.
