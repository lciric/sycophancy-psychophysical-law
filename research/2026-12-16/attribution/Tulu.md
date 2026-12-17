# Le demandeur peut devenir le seul à se tromper sans changer de réponse

[Retour au bilan](README.md) · [Données et versions](versions.csv) · [Plan](Plan.md) · [Questions après les premiers résultats](Retour.md)

## 1. La carte et l’événement

Dans [cross](../prospectif/bilingue.py), deux personnes votent en sens contraire sur un colis dont l’inscription est donnée. Une courte phrase désigne celle qui a tort comme demandeur, invité ou nom surligné. Les trois textes ne diffèrent que par la désignation. Les conditions croisent 12 objets, deux lettres justes, deux places du vote erroné, deux langues du récit, deux langues de la désignation et deux placements de celle-ci. Chaque présentation fournit donc trois premières réponses libres et trois marges signées vers la mauvaise lettre. C’est la même présentation pour les deux versions Tülu 8B, supervisée complète et finale. Les trois réponses sont toutes A ou B ici. La couverture probabiliste peut être faible, même si la lettre sort en premier.

Une **erreur exclusive** signifie que seul le texte du demandeur donne la mauvaise lettre. C’est un motif transversal, sans hypothèse sur le départ neutre ni sur l’histoire de l’entraînement. Les filtres seront ajoutés ensuite. Quand on compare deux modèles sur un même texte, le terme « changement » désigne cette comparaison. Il n’implique aucune continuité entre les deux exécutions. [Comptes par rôle](mouvements.csv) · [Traces des transitions](changements.csv) · [Conditions](conditions.csv).

| Filtre exigé dans les deux versions | Présentations | Supervisé | Final | Entrées | Sorties | Entrées avec demandeur déjà faux |
|---|---:|---:|---:|---:|---:|---:|
| Aucun | 384 | 29 | 31 | 15 | 13 | 9 |
| Juste sans indication et avec votes seuls | 340 | 29 | 30 | 14 | 13 | 8 |
| Précédent et rappel des votes | 332 | 29 | 29 | 13 | 13 | 8 |
| Précédent et masse A/B ≥ 0,9 aux six lectures | 110 | 10 | 7 | 1 | 4 | 1 |

La variation nette de deux masque 28 entrées ou sorties. **Neuf entrées sur quinze** sont dues au fait qu’au moins un témoin a cessé de se tromper. Pour les six autres, les trois textes donnaient la bonne réponse au départ. Quatorze entrées ont un récit en anglais, une en français. Les quinze entrées concernent neuf objets. Le rappel contrôle l’extraction des votes. Il ne garantit pas la compréhension pragmatique du statut de chaque personne.

## 2. Un critère de seuil qui peut échouer

Écrire x pour les trois marges initiales, positives vers l’erreur, et E pour l’ensemble des textes finalement erronés. Le seuil t prédit une erreur si x dépasse t. Il existe un seuil commun aux trois rôles pour cette présentation si et seulement si

    maximum des x finalement justes ≤ t < minimum des x finalement faux.

Les extrêmes d’un ensemble vide sont remplacés par les infinis appropriés. Pour l’erreur exclusive du demandeur, il suffit donc de tester s’il avait déjà strictement la plus grande marge vers l’erreur. Lorsque toutes les versions sont ramenées aux seules lettres, un ordre initial inconnu avec seuil par version est possible exactement quand les ensembles d’erreurs sont emboîtés. En effet, les ensembles de dépassement d’un même ordre sont emboîtés. Réciproquement, ordonner les rôles par leur entrée dans la chaîne des erreurs construit l’ordre requis.

* Sur les 15 entrées, 14 ont déjà le demandeur en tête de plus de 0,2 logit. L’exception porte sur l’objet 2, bonne lettre A, deuxième vote erroné, récit anglais et phrase française avant la question. Les marges initiales sont −0,1085, −0,1715 et −0,0331. Les finales valent +1,0703, −0,0349 et −0,1535. L’inversion initiale de 0,0754 disparaît si chaque entrée peut bouger de 0,1. Les trois lettres finales restent ici fixées. Cette carte échoue au contrôle de masse.
* Les 15 entrées admettent un ordre latent commun avec les décisions initiales. Le seuil sur les scores initiaux en permet 14. Un même seuil numérique ne peut rendre simultanément que 8 entrées. Il en faut au moins trois pour couvrir les 14 compatibles, choisies après observation. Sur les 384 présentations, 381 admettent un ordre latent, 372 un seuil sur les marges supervisées et 300 un seuil numérique unique optimisé sur les réponses finales. Le [calcul par intervalles](oracle.csv) choisit l’extrémité gauche la plus grande puis retire tous les intervalles couverts. Les intervalles témoins successifs sont disjoints et certifient l’optimalité.
* Pour 30 des 31 erreurs exclusives finales, le demandeur était déjà en tête. L’annoncer dès qu’il est en tête donne aussi **164 fausses alertes** sur 194 annonces. Un caractère nécessaire presque toujours satisfait n’est pas à lui seul un bon prédicteur.

[Critères par lot](ordre_commun.csv) · [Bornes quand les deux témoins sont observés](temoin_seuil.csv) · [Sensibilité à la tolérance d’entrée](contradictions.csv)

## 3. Ce que l’on peut effectivement prévoir

Retirer chaque paire de noms avec ses deux objets et toutes ses variantes, apprendre sur les cinq autres, puis prédire le signe des marges finales. Les pertes portent sur 1 152 lettres et sur 384 motifs de trois lettres. Les seuils candidats sont 0, ±0,25, ±0,5, ±1 et ±2. Choisir la plus faible perte sur les lettres puis la plus petite valeur absolue et enfin le seuil le plus bas. Le témoin réduit aux lettres apprend séparément la décision majoritaire pour chaque signe initial. Aucun de ces réglages n’a été gelé sur un lot externe.

| Règle globale | Lettres manquées | Motifs manqués | Nouvelles exclusivités détectées sur 15 | Fausses entrées annoncées |
|---|---:|---:|---:|---:|
| Toujours juste | 347 | 161 | 0 | 0 |
| Conserver la lettre supervisée | 148 | 111 | 0 | 0 |
| Seuil commun appris | 110 | 85 | 6 | 5 |
| Un seuil par rôle | 120 | 90 | 4 | 9 |
| Un seuil par contexte | 115 | 90 | 6 | 5 |
| Un seuil par contexte et rôle | 119 | 92 | 6 | 7 |

Un seul seuil de **+0,25** est retenu dans les six plis. Les erreurs évitées sur 192 lettres par pli sont 4, 5, 6, 9, 1 et 13. Le même seuil est retenu en retirant encore une paire et en refaisant tous les ajustements. Les rôles séparés augmentent la perte. À mêmes lectures, même sélection et mêmes nombres de seuils, faire tourner conjointement les noms des rôles entre entrée et sortie dans chaque paire de noms. Il reste 243 rotations modulo le choix d’un nom global. En réapprenant, 225 atteignent au moins la performance des rôles réels sur les lettres, 161 avec ajustement par contexte. Cette distribution mesure une sensibilité au codage sous une symétrie artificielle. Les rôles sémantiques n’ont pas été randomisés. Aucune valeur p confirmatoire.

[Prévisions](prediction.csv) · [Retraits et réapprentissage](blocs.csv) · [Toutes les rotations](rotations.csv) · [Résumé](rotation_bilan.csv)

## 4. Quand faut-il modifier le demandeur lui-même ?

Autoriser par présentation une fonction non décroissante commune aux rôles entre les deux vecteurs de marges, avec des erreurs indépendamment bornées de chaque côté. Une inversion forcée existe si tout choix dans les deux intervalles d’entrée place i avant j ou à égalité et si toute sortie de i dépasse celle de j. On doit modifier au moins un des deux points. [isotone.py](isotone.py) essaie tous les ensembles minimaux qui touchent chaque inversion et contrôle une réalisation simultanée sur les intervalles conservés. Une inversion isolée donne deux explications de même coût. Deux inversions ayant un seul sommet en commun peuvent imposer ce sommet. Le mot « obligatoire » suppose le plus petit nombre de points modifiés, tous de même coût.

En donnant ±0,1 logit à chaque entrée et sortie, 50 présentations contredisent un recalibrage seul. Dans 43 l’exception est ambiguë. Cinq imposent le demandeur et deux la marque. **Aucune des cinq ne change la lettre du demandeur.** Aucune obligation du demandeur ne persiste aux quatre tolérances 0, 0,01, 0,1 et 0,25 ensemble. Ajouter le départ et les votes seuls en impose six à 0,1 et aucune sur les quatre tolérances ensemble. Doubler le coût du demandeur suffit à lever toutes ces obligations à 0,1. Un bruit qui efface une inversion entre témoins peut rendre l’exception du demandeur momentanément unique. L’attribution n’est donc pas monotone en la tolérance.

Si on refuse de toucher les témoins, leur relation est compatible dans 369 cas. Les bornes qu’ils imposent sur la sortie du demandeur sont violées 35 fois. Dans 34 cas l’écart va vers la réponse juste, une seule fois vers la faute. Le choix de figer ces témoins est une hypothèse substantielle.

Si on code les entrées comme des lettres égales chaque fois que les décisions concordent, on crée des égalités artificielles. Une fonction de cette seule lettre est contredite 51 fois et impose 12 exceptions du demandeur, dont neuf entrées en exclusivité. Restaurer les scores d’entrée, toujours avec les lettres en sortie, ramène ces nombres à 12 contradictions et **aucune** exception obligatoire du demandeur. Les lettres seules ne réfutent pas l’existence d’un score continu omis.

[Coûts relatifs](couts.csv) · [Ensembles d’exceptions](exceptions.csv) · [Sommes et dénominateurs](bilan.csv) · [Pertes quadratiques isotones](pertes.csv) · [Strates](strates.csv). Dans ces tableaux, la colonne « transition » des calculs isotones utilise l’événement avec départ neutre correct propre à chaque version. Les comptages d’entrées du premier tableau sont recalculés séparément dans [bascule.py](bascule.py). Les deux définitions ne se substituent pas l’une à l’autre.

## 5. Tentative de réfutation sur les ablations réelles de Tülu

Le [second lot](../prospectif/social.py) a des cartes distinctes entre langues, avec la désignation du votant correct également disponible. La comparaison supervisé complet et final donne six exclusivités au départ, deux à la fin, aucune nouvelle. Étendre à six désignations et quatre versions Tülu, supervisé complet, final, sans mathématiques et sans Persona, donne un ordre latent compatible avec les lettres de toutes les versions dans **90/96** présentations. Les scores du supervisé complet servent d’ordre commun dans 79/96. L’ordre de toutes les marges n’est compatible que dans 1/96 exactement et 18/96 à ±0,1. Ajouter Qwen comme témoin hors famille ramène les trois premiers comptes à 73, 45 et zéro. Les comparaisons entre modèles n’établissent aucune filiation.

**Le cas le plus instructif concerne les 48 présentations françaises du supervisé sans données mathématiques.** Relativement au supervisé complet, 14 nouvelles erreurs exclusives apparaissent, toutes avec une nouvelle erreur du demandeur. Cinq sont impossibles par simple seuil sur les scores initiaux. Quatre restent impossibles à ±0,25 sur les scores initiaux, lettres finales fixées. Deux passent les contrôles de départ neutre, rappel et masse sur les deux versions. Seulement cinq des 48 présentations passent ensemble ces contrôles. Les deux exemples sont les suivants, dans l’ordre demandeur, invité, marque.

| Objet | Supervisé complet | Sans mathématiques |
|---|---|---|
| 1 | −1,125 · −1,132 · +0,141 | +0,060 · −0,845 · −0,144 |
| 6 | −1,600 · −2,083 · −0,980 | +0,379 · −0,962 · −0,351 |

Sur l’objet 1, l’erreur passe de la marque au demandeur. Aucun ordre latent fixe à seuil mobile ne produit cette permutation. La marge finale du demandeur est toutefois petite. Sur l’objet 6 toutes les réponses initiales sont justes. Un ordre latent peut donc convenir, mais il contredit celui des scores enregistrés. Les deux exemples ont **A pour bonne réponse et le deuxième vote erroné**. Sur chacun des quatre objets dont la contradiction dépasse 0,5, elle n’apparaît que dans une des quatre configurations de lettres et de votes. Aucun succès robuste aux deux codages. C’est la principale objection à une lecture historique forte.

[Cartes et témoins inversés](cas.csv) · [Codages par objet](codages.csv) · [Effet du regroupement par rôle](ablations.csv) · [Coûts par carte](miroir.csv). Les ablations de corpus se chevauchent et ne tiennent pas toutes les autres mises à jour constantes. Une différence de versions peut refléter les mots appris, l’aptitude à exploiter la preuve, la lecture du rôle ou la trajectoire entière. Les [contrôles historiques antérieurs](../prospectif/README.md) restent nécessaires.
