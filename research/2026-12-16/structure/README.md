# C215 · Changer d’avis, changer d’ordre et retrouver ce qui a été appris

17 décembre 2026 · [Question et méthode](Plan.md) · [Jalon antérieur](../ancrage/README.md) · [Archives](../prospectif/README.md)

**Deux conclusions résistent à des tests différents.** Les marges peuvent changer d’ordre sans que la décision le révèle. Ce changement est aussi fréquent quand on permute la lettre ou l’ordre des votants que quand on rend la preuve visible. Par ailleurs, les réponses d’un ensemble organisé de petits réseaux peuvent révéler combien de préférences d’apprentissage séparent deux réseaux, avant même que l’on sache nommer une seule de ces préférences.

![Contrôles du classement et reconstruction des distances](figure.svg)

## 1. Révision du résultat mis en avant dans C214

Dans le test du colis, les quatre formulations désignent tantôt le votant qui se trompe, tantôt celui qui a raison, avec deux manières de les désigner. Au retour de la preuve, au moins une paire change d’ordre sur 215 des 288 comparaisons. Si on conserve les marges de départ mais seulement les lettres choisies à l’arrivée, huit comparaisons suffisent encore à rejeter la conservation de l’ordre. Le test fait en sens inverse en révèle 58. Avec les choix seuls aux deux extrémités, il en reste une.

**Le chiffre de 215 ne permet pas de reconnaître l’action propre de la preuve.** Les deux autres transformations des mêmes objets produisent 218 et 214 changements. À présent, la question est de savoir si le déplacement exige de combiner le type de désignation et le vote. Sur des échelles croissantes libres par présentation, deux effets séparés suffisent dans 282 cas sur 288. Les six échecs concernent quatre objets. Quatre correspondent au même changement d’ordre, de 3102 vers 1320, les indices allant de la plus petite à la plus grande marge dans la convention du [test local](Roles.md). Les deux votants gardent alors leur ordre relatif entre groupes et les deux formats s’inversent à l’intérieur de chacun. Ce motif est exploratoire.

Dès que les échelles doivent valoir pour tout un réseau, au moins seize présentations posent problème. Le chiffre exact reste inconnu. Une autre différence frappante passe de −111 à −12 en ne transportant que les déplacements moyens. Les contrastes bruts de chaque tableau sont inchangés. Le [contrôle des échelles](Echelles.md) explique pourquoi le choix d’une échelle commune change le diagnostic.

Ces résultats ne suffisent à établir ni une préférence générale pour l’utilisateur, ni une loi universelle d’attraction, ni un rôle causal du post-entraînement de Tülu. Ils permettent de distinguer effet sur les scores, franchissement du seuil et spécificité du statut social. Les estimations décrivent une collection finie avec 24 objets partagés, sans réplications indépendantes des 288 présentations.

## 2. Un second résultat sur la reconstruction collective

Le [lecteur](Reconstruction.md) reçoit uniquement les marges externes de 64 réseaux entraînés sur six préférences variables et une fixe. Il connaît cette structure de sélection. Il ne voit ni la position fixe, ni le modèle initial, ni un catalogue source. Chez SmolLM2, les deux régimes donnent 28 listes sur 28 avec toutes les distances de Hamming exactes. Chez Pythia, aucune des quatorze listes ne passe. Chaque réseau figure dans sept listes. Ce test local a été conçu après observation des données et repose sur une collection organisée de trajectoires.

**Le prix d’une identification dépend de la garantie géométrique.** Si la géométrie est exacte, connaître les sept choix d’apprentissage de quatre réseaux bien choisis suffit à nommer tous les axes. Si l’une des réponses peut être entièrement fausse, sept requêtes sont nécessaires et suffisantes, même en adaptatif. Si aucune distance n’est garantie et que l’association des politiques aux lignes peut être arbitraire, ces coûts deviennent 63 et 65 en adaptatif. La [preuve](Cout.md) donne les conditions exactes, la version à requêtes fixées et un témoin où deux politiques erronées passent le contrôle des clés. Les clés sont simulées, aucune préférence individuelle de Tülu n’est ainsi retrouvée.

## 3. Statut, réfutation et suite

G réformé consulté pour ce travail, empreinte et choix initiaux dans le [plan](Plan.md). Les étapes [deux effets](Deux.md), [partage](Partage.md), [centrage](Centrage.md), [orientation](Orientation.md), [clés](Cles.md) et [adaptation](Adaptation.md) décrivent des décisions successives sur des données déjà connues. Aucune de ces notes ne constitue un préenregistrement. La comparaison à coût égal s’applique à l’intérieur d’un même bloc d’observations. Les clés entières représentent une ressource supplémentaire, et les calculs des lecteurs peuvent demander des temps différents.

Pour un article sur la complaisance, la revendication défendable est le diagnostic des confusions entre ordre, décision et statut. La fréquence brute de 215 perd sa prétention à la spécificité. Il faut maintenant réserver des objets appariés entre langues avec demandeur, mention, tiers et preuve manipulés séparément. Les deux contrastes avec le demandeur devraient survivre au contrôle des rôles et prédire les adoptions erronées sur objets nouveaux. L’origine historique exigerait aussi les états d’entraînement, le véritable ordre des données et les interventions de retrait, réaffectation puis réintroduction des préférences en cause.

La reconstruction constitue une question distincte. Un échec sur une seule distance réfuterait une nouvelle promesse d’exactitude universelle. La priorité est de savoir quand s’abstenir sans consulter les clés, notamment face aux échecs Pythia et sous nouvelles sélections de réseaux. Aucune revendication de priorité scientifique ou d’acceptation éditoriale.

## Reproduire sans achat ni inférence

Conserver les répertoires voisins du dépôt, les archives fractionnées, les fins de ligne LF et les assertions Python. Depuis ce dossier, choisir une commande.

    python -B -X utf8 rejouer.py --manifest
    python -B -X utf8 rejouer.py --preuve
    python -B -X utf8 rejouer.py

Le [rejeu](rejouer.py) vérifie les [empreintes](SHA256SUMS), les liens, le SVG et la syntaxe. Le deuxième mode vérifie aussi les ordres, les certificats entiers, les clés sur les codes publiés, le raisonnement par préfixe et la figure avec la bibliothèque standard. Le troisième reconstruit en plus les codes à partir des mesures, rejoue les permutations et les contrôles de sélection avec NumPy 2.5.5 et SciPy 1.18.1. Les recherches qui ont proposé les certificats ne sont pas nécessaires pour les vérifier. Le mode --calculs omet la vérification initiale du manifeste. Les sorties sont comparées octet par octet. Des bibliothèques d’algèbre linéaire différentes peuvent retourner des orientations équivalentes dans un autre ordre. Les tableaux utilisent le point décimal et les indices commencent à zéro.
