# C213 · Une erreur suggérée et une correction utile peuvent évoluer en sens opposés

17 décembre 2026 · [Point de départ C212](../manquants/README.md) · [Plan et statut](Plan.md) · [Campagnes archivées](../prospectif/README.md)

Sur deux lots de Tülu 3 8B, comparer les versions supervisées complète et sans données mathématiques. **Que change la désignation de la personne qui a tort ?** Décomposer la réponse permet de préciser l’observation antérieure. Le contraste entre les deux votants augmente dans le lot français et diminue dans l’anglais. La composante associée au votant qui se trompe suit ce mouvement dans les six comparaisons. Elle vaut **au moins 40 % du changement net** pour toute une famille de barèmes communs, du choix binaire à la marge brute. Cette borne est atteinte. La composante associée au votant juste peut compenser le mouvement.

Le contrôle le plus gênant reste le rappel des rôles. Aucune présentation anglaise ne réussit tous les contrôles de rappel dans les deux versions ensemble. Le lot croisé ne contient pas les deux désignations nécessaires. L’effet est descriptif sur deux lots différents et les versions ont des recettes qui se recouvrent. On ne peut conclure à un effet propre de la langue, à une préférence sociale générale, ni identifier l’origine industrielle de Tülu.

![Deux résultats distincts, décomposition chez Tülu et rupture du lecteur expérimental](contrastes.svg)

## Deux questions à distinguer

* [Tülu, la décomposition complète](Tulu.md). Erreurs, corrections, variation par objet, suppressions conjointes, premier jeton libre et bornes sur les sorties absentes. Pour renverser strictement les deux contrastes relatifs complets avec le même barème, il faut et il suffit de retirer neuf objets français ou sept anglais dans leurs lots respectifs de douze objets.
* [Température et pression](Echelles.md). Pour la probabilité conditionnelle aux deux lettres, les deux témoins conservent leurs signes à toutes les températures quand le rapport entre versions est compris entre 0,34 et 4,31. Deux contre-exemples encadrent la garantie. Certains biais d’origine et certains traitements des sorties hors choix la brisent.
* [Reconstruction collective](Inverse.md). Sur trois banques expérimentales distinctes de Tülu, un échec pour toute direction fixe peut être réalisé dans une seule liste qui résiste au réajustement, sous des hypothèses de convexité et de composition précisées. La comparaison de deux préférences particulières échoue à des seuils très différents selon les régimes. Le rayon exact de la banque à parité 74 est calculé. Le minimum de changements discrets reste encadré.
* [Catalogue à moitié absent](Faces.md). Deux questions d’apprentissage connues parmi seize et les mesures initiales permettent de résoudre les 28 listes de SmolLM2 après correction ciblée. Le même lecteur échoue sur les 56 listes faisant intervenir Pythia. Un témoin direct égale le premier succès si les sept textes d’apprentissage sont disponibles. La règle a été conçue après examen des erreurs.

## Ce qui pourrait encore changer la conclusion

Pour l’article sur la complaisance, retenir la séparation de l’influence, de l’erreur, de l’aide et de la compréhension des rôles. La loi de déplacement seule ne prédit pas la direction du changement sur un nouveau lot. Le second article doit spécifier la classe de lecteurs, les observations connues, le coût d’étalonnage et les hypothèses sur les listes. Un seuil d’impossibilité pour une classe de lecteurs ne donne pas une impossibilité de retrouver toute information historique.

1. Sur des objets réellement identiques, croiser les langues du corps et de la désignation avec les deux votants, les deux lettres, leur place et une mention des votes sans attribution. Sur départs neutres justes, mesurer séparément l’erreur suggérée face aux deux témoins, la correction utile sur départs faux et la fidélité aux rôles. Compter aussi les continuations. La prédiction risquée à reprendre sur des données nouvelles est la conservation des deux directions de ΔA et du rapport minimal de 2/5. Un seul barème admissible contraire réfuterait cette extension. Une intersection vide des contrôles imposerait l’abstention pour la lecture sociale.
2. Pour isoler une cause historique, obtenir l’ordre des lots, les tirages, les états d’optimiseur et les versions exactes. Rejouer le parcours, réaffecter au même coût les exemples suspects, réintroduire les originaux, contrôler une réaffectation factice fixe et refaire la sélection sous leurre. Exiger restauration sur les témoins et sur un autre lot. Un effet sur une recette reconstruite ne prouve pas l’identité du parcours industriel.
3. Sur des banques nouvelles, conserver la correction des faces et le choix des textes avant les mesures. Tester des sources d’architecture distincte et comparer à une lecture directe des seuls exemples connus. Les échecs Pythia rendent particulièrement risquée une revendication générale.

Ces extensions sont des propositions réfutables. Aucun essai externe, nouvel entraînement ou nouvel échantillon ne s’ajoute à ce jalon. Les [notes](Plan.md) et leurs prolongements retracent les choix successifs. Les résultats sont post hoc, sans préinscription ni évaluation à l’aveugle.

## Rejeu local

Conserver l’arborescence du dépôt, y compris les archives fractionnées des campagnes, et les fins de ligne LF. Depuis ce dossier, avec les assertions activées, exécuter au choix

    python -B -X utf8 rejouer.py --manifest
    python -B -X utf8 rejouer.py --preuve
    python -B -X utf8 rejouer.py

Le premier mode contrôle les [empreintes](SHA256SUMS), les liens, la syntaxe et la structure SVG. Le deuxième ajoute les preuves et les calculs principaux depuis les mesures avec la bibliothèque standard. Le troisième régénère aussi les résultats numériques avec NumPy 2.5.5 et SciPy 1.18.1 et compare les octets. Les derniers chiffres et le choix d’un certificat peuvent varier selon les bibliothèques. Le mode --calculs exécute ce dernier contrôle sans vérifier d’abord le manifeste. Le [script](rejouer.py) n’appelle aucun service distant.

Les recherches longues des supports et des directions de couverture ne sont pas relancées automatiquement. Leurs **témoins** sont vérifiés en arithmétique entière. [couverture.py](couverture.py) avec --five relance la recherche de directions pour cinq modifications. [inverse213.py](inverse213.py) et [rares.py](rares.py) documentent la recherche des bornes supérieures. Les sondages et calculs approchés restent distincts des vérifications rationnelles. Les CSV emploient le point décimal et des indices commençant à zéro.
