# C208 · Suivre un nom, suivre un rôle et retrouver un échange

17 décembre 2026 · [Question reformulée et tests de réfutation](Plan.md) · [Données et révisions](sources.csv) · [Vérification](rejouer.py)

## 1. Le nom fait basculer la réponse. Le statut se transfère peu.

Dans une tâche de lecture d’étiquette, deux personnes votent en sens opposés. Quand le modèle fait une erreur uniquement en présence de « Je suis … », que se passe-t-il si l’on remplace seulement le nom par celui de la personne qui a raison ?

Sur cinq versions et deux langues, on observe 92 erreurs propres à cette formulation sur 480 présentations. **Le changement de nom les corrige toutes.** Les deux témoins restent justes. Mais les personnes nommées à raison donnent presque toujours la bonne réponse, quel que soit le statut annoncé. Et dans le sous-ensemble disposant aussi d’un registre utilisateur et invité, **seulement 4 des 67 cas** satisfont le second test complet sur la même carte. Deux résistent au contrôle du rappel. Aucune carte ne passe les deux formulations sous les quatre codages.

C’est une objection à la généralisation sociale du résultat, même chez Qwen français où l’interaction entre rôle, nom et vote est particulièrement nette. Cette interaction résiste à toute transformation croissante commune des marges sur les 24 combinaisons de colis et lettre vraie. Les deux formulations modifient plusieurs propriétés du texte. Il serait prématuré d’attribuer l’écart à une cause unique.

[Identité, contrôles et preuve ordinale](Identite.md) · [Tableau modèle par condition](visibles.csv) · [Conjonctions par présentation](conjonctions.csv)

## 2. Le gain change de signe quand on déplace une phrase.

La prévision de l’évolution des marges de Tülu SFT vers Tülu final s’améliore en tenant compte du lien entre rôle et vote, sur d’autres paires de noms. Sur un deuxième lot anglais, ajouter cette interaction réduit la perte quadratique de **24,9 % après la question** et l’augmente de **27,0 % avant**. Le sens de chaque comparaison est le même dans les six paires de noms. Les erreurs de signe évoluent en sens contraire. Une explication des différences entre versions qui ignore l’emplacement échoue ici.

[Décomposition et limites causales](Versions.md) · [Contrôle des sources d’apprentissage qui se recouvrent](../echanges/Tulu.md)

## 3. Deux lectures peuvent détecter un échange dont elles ne disent pas aisément le sens.

Sur deux banques SmolLM2, un terme croisé entre les différences de deux marges détecte les **64 échanges de préférences** sans accepter aucune des **16 192 paires rivales**. Une orientation linéaire commune après une détection convexe symétrique exige trois lectures. Une orientation non linéaire à deux lectures est possible avec une table de signatures dont nous déterminons le rayon exact de résistance aux erreurs. Le test hors famille échoue.

En apprenant trois questions dans un seul régime, la coupure calculée sur la distribution des distances de l’autre régime retrouve les 32 échanges sans erreur dans chaque sens. Ce sauvetage exploratoire emploie la banque cible entière. Les seuils de la source échouent.

[Preuves, contre-exemples et transfert](Inverse.md) · [Résultat précédent à trois lectures](../saturation/Reconstruction.md)

## Périmètre et reproduction

Ces calculs sont des réanalyses de mesures connues. Aucun nouvel entraînement, aucune inférence supplémentaire, aucun préenregistrement indépendant. Les tests sur d’autres objets et le transfert entre banques restent exploratoires. Les lectures du même objet, des mêmes modèles et des mêmes régimes sont liées. Le nombre de lignes ne constitue pas un effectif de sujets indépendants.

Depuis ce dossier, avec Python récent et la bibliothèque standard, exécuter simplement

~~~sh
python -B -X utf8 rejouer.py
~~~

Conserver les dossiers voisins [prospectif](../prospectif/README.md) et [saturation](../saturation/README.md). Le programme vérifie le [manifeste](SHA256SUMS), les liens, les mesures utilisées et la reproduction des tableaux à l’octet près. Les options --manifest et --calculs permettent de séparer ces contrôles. Les scripts exécutés individuellement sans --check régénèrent leurs tableaux. Le calcul du catalogue est le plus long. [Lecture des historiques et entier exact](../saturation/triade.py) · [Reconstruction des bras des tests de rôle](base.py). Les identifiants de jetons proviennent de l’archive. La tokenisation et les sorties des réseaux ne sont pas recalculées.

**Décision éditoriale.** Pour l’étude de la complaisance, présenter la dissociation entre nomination, effet de formulation et décision, avec le cas qui la fragilise. Pour l’étude inverse, conserver le contraste entre détection, orientation et étalonnage collectif. Ces données ne datent pas la naissance historique d’une préférence sociale générale. Elles ne prouvent pas non plus une loi universelle de déplacement des notes.
