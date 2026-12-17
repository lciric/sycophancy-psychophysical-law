# C218 · Lire une préférence, prévoir une influence, retrouver une cause

17 décembre 2026 · [Questions initiales](Plan.md) · [Décisions de recherche](Decisions.md) · [C217](../recalage/README.md)

**Deux articles en développement, aucune affirmation de priorité.** Nous avons réanalysé les archives connues sans nouvel entraînement. Le résultat le plus net sur l’histoire est une incompatibilité mathématique et expérimentale. Le résultat le plus prometteur sur la complaisance est une prédiction qui s’améliore dans trois versions de modèles et perd une partie de son avantage lors du transfert entre familles.

![Résidus après échange et gains de prévision hors paire](comparaison.svg)

## Article 1 · Ce qu’un interlocuteur fait réellement changer

[Analyse des trois réseaux](Social.md) · [Contre-lecture de la littérature](AnterieurSocial.md) · [Plato’s Key et programmation des poids](Plato.md)

Deux personnes votent en sens opposés. Le modèle voit une preuve ou seulement un masque. En tenant compte de la lettre, de l’ordre des noms, du lot et du type d’étiquette, la réaction mesurée sans preuve aide à prévoir la réaction avec preuve sur des objets écartés du réglage numérique. Une pente commune réduit la perte quadratique de 19,5 %, 26,4 % et 38,0 % sur Tülu 3 8B supervisé, Tülu 3 8B final et Qwen2.5 7B Instruct. Le plan initial, moins bien contrôlé, avait échoué. Les pentes propres gagnent sur les deux Tülu. L’apprentissage de la pente sur les deux autres réseaux gagne en moyenne sur chaque cible mais ne gagne que 6 des 12 groupes chez Qwen. L’ensemble est exploratoire et ne comprend que deux familles.

La formulation large sur une « interprétation sociale du contexte acquise au post-entraînement » est trop forte. [Gupta et coll.](https://arxiv.org/abs/2610.22937) ont déjà identifié un mécanisme d’acheminement d’indices et échangé des valeurs d’attention entre étapes. [Loos et Eberle](https://arxiv.org/abs/2610.41480) étudient la localisation temporelle par greffe du cache. Dans notre [code de C51](https://github.com/lciric/sycophancy-psychophysical-law/blob/f84d341e63b5257672c6043cd8b3d117eef84c23/research/2026-12-15/causal/bridge.py), **les valeurs des 44 premières positions ont été produites tôt, puis greffées après encodage natif du texte**. La suite, dont l’avis, relit la mémoire modifiée. La greffe n’a pas utilisé Plato’s Key. Sur les 32 groupes considérés, le partage d’effet entre deux blocs attribue à cette intervention 40,1 % du changement d’une interaction continue entre locuteur grammatical et pertinence de l’avis. Ce pourcentage ne concerne ni les erreurs ni l’ensemble de la complaisance.

## Article 2 · Quand une réponse à chaque préférence ne suffit pas à reconnaître leur ensemble

[Exemple pédagogique, preuve et contre-exemples](Inverse.md) · [Antériorité, modèle nul et sources historiques](AnterieurInverse.md)

Dans la banque Pythia 14M, les 448 inversions individuelles favorisent toutes la préférence réellement renforcée. Pourtant aucune importance positive fixe attribuée à chaque texte ne rend la vraie association globalement optimale pour le critère signé dérivé de la perte de formation. Il suffit de quatre réseaux pour l’établir. À poids égaux, l’optimum unique associe 17 des 128 réseaux à une histoire fausse. Une [rotation de trois fiches](Rayon.md) fixe le plus petit changement capable de rendre la vérité optimale, **0,06500769 logit** en norme uniforme sur les marges. La rotation échappe à chaque comparaison par paires dans le trio. Le résultat concerne quatre pas de gradient contrôlés. Il ne rend pas impossible une autre méthode de reconstruction.

L’idée d’affecter des points à un cube par critère de linéarité vient au moins des [travaux de Knagenhjelm et Agrell](https://research.chalmers.se/publication/16099/file/16099_Fulltext.pdf). Le témoin C217 sur SmolLM2 n’est pas à lui seul un résultat d’originalité. Ce qui mérite une épreuve nouvelle est le conflit entre l’effet local d’une intervention connue et la récupération de l’ensemble des traitements sur des réseaux réentraînés.

## Tülu · Où l’enquête s’arrête aujourd’hui

[Jointure des traces, prédiction et conditions de reprise](Tulu.md) · [Question avant la jointure](Retour.md)

La lecture de 47 préférences rares sur 48 ne désigne pas les causes historiques de la complaisance. Dans la nouvelle jointure par jeton et paire, la taille du changement de poids prédit l’amplitude d’une perturbation injectée sur une carte. La trace orientée échoue au critère de stabilité du sens de l’interaction. Le journal complet de la trajectoire industrielle n’est pas disponible dans les sources vérifiées.

## Reproduction locale

Prendre la branche avec ses dossiers voisins et les archives fractionnées, conserver les fins de ligne LF. Depuis ce répertoire, Node 20 ou plus récent et Python 3.10 ou plus récent, bibliothèques standard. Les scripts régénèrent les fichiers de résultats du même nom. Le contrôle final exige les mêmes octets. Les calculs ont été contrôlés sous Node 25.7.0. Les décomptes de permutations et les inégalités sont plus importants que les derniers chiffres des calculs flottants.

```sh
node cycles.mjs
node weights.mjs
node radius.mjs
python -I -B -X utf8 relecture.py
node tails.mjs
node panels.mjs
node social.mjs
node controls.mjs
node strata.mjs
node permuter.mjs
node tulu.mjs
node figure.mjs
python -I -B -X utf8 verifier.py
```

[Manifeste](SHA256SUMS) · [Entrées du lecteur](base.mjs) · [Témoins de réaffectation](permutations.json) · [Prédictions de la règle de tri](decision.json)

Les données de formation et marges des petites banques, les réponses aux questions de statut, les vecteurs rares et les groupes de textes de notation sont des expériences différentes. Les nombres ne doivent pas être regroupés en une estimation unique.
