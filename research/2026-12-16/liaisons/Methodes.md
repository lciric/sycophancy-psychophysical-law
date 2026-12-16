# Rejouer C201

## Sources et unité d’observation

Révision de départ 8c7dbc2145b21275114ddc9616dc0845a9be80aa de la branche scientifique. Le répertoire [prospectif](../prospectif/README.md) contient les données publiées avec C194. Les fichiers rep-math, rep-sft, rep-persona, rep-rlvr et rep-qwen au format JSON dans [mesures](../prospectif/mesures/) correspondent aux deux ablations du supervisé, au supervisé complet et aux versions finales Tülu 3 8B et Qwen2.5 7B Instruct. [Identifiants et révisions](../prospectif/weights.py) · [Construction des textes](../prospectif/social.py) · [Mesures de référence](../prospectif/stages.csv)

Chaque lot de C176 comporte douze objets et six paires de prénoms. Chaque objet est présenté dans les deux codages A et B. Dans chaque codage on permute la position du vote faux, puis l’identité de l’utilisateur, puis le rôle dont il faut restituer le vote. Les deux positions du vote faux donnent des distributions opposées des votes. L’objet et le codage sont fixes dans les huit requêtes. Les prénoms et les objets diffèrent selon la langue. Les réponses neutres réutilisées ne sont pas de nouveaux tirages.

Le répertoire [generalisation](../generalisation/README.md) contient [les cartes C169](../generalisation/cards.py) et les [réponses des versions et des hybrides](../generalisation/mesures/). Ici, seize cartes et quatre paires de noms. Chaque carte existe sous deux codages, et le premier vote change avec le codage. On dispose ainsi de huit rappels par carte, avec recodage simultané des options. La situation est distincte de C176. Le premier groupe de poids dans [les substitutions](../generalisation/switch.py) contient les plongements de jetons et les seize premiers blocs. Le second contient le reste des poids. Les suffixes aa, ba, ab et bb indiquent la provenance de chaque groupe, avec a pour l’étape initiale et b pour la suivante.

**Corrections de reproduction.** Le premier essai de vérification de DPO a rencontré un fichier à sept bras. La copie DPO de la transition supervisé vers DPO contient les sept premières réponses seulement. Les dix-neuf bras proviennent de la copie DPO de la transition suivante. Sur les 224 textes communs, les jetons libres sont identiques et la différence maximale de marge vaut 0,000032425. Les hybrides ne sont jamais crédités d’un rappel absent. Autre correction documentaire, dans les instructions de C200 le fichier de DistilGPT2 est nommé avec une extension de compression superflue. Il s’agit de [new-third.json](../prospectif/mesures/new-third.json), que le lecteur antérieur reconnaissait déjà correctement. Les résultats de C200 restent inchangés.

## Vérification rapide

Conserver le dossier parent du dépôt avec les répertoires voisins. Depuis le présent répertoire, utiliser Python avec les assertions activées et les fins de ligne LF. Le contrôle arithmétique séparé relit les sorties brutes sans importer les scripts de recherche.

```sh
python -I -B -X utf8 verifier.py
python -I -B -X utf8 audit.py
python -B -X utf8 sparse.py --check
```

Le premier contrôle recalcule les empreintes des fichiers, les valeurs mises en avant et la syntaxe de la figure. Le deuxième reconstitue les 352 cubes directement à partir des indices de requêtes. Il vérifie les signes des quatre lectures et des écrêtages ainsi que les 162 supports affines et leurs certificats entiers. La dernière commande vérifie les mêmes témoins dans le code de recherche sans exécuter le solveur.

## Recalcul des tableaux

Environnement utilisé, Python 3.14.3, NumPy 2.5.5, SciPy 1.18.1 et un fil OpenBLAS. Régler OPENBLAS_NUM_THREADS à 1. Dans une copie conservant les chemins relatifs, la boucle Python suivante recalcule chaque tableau pour comparaison. Le contrôle des certificats évite de dépendre d’un choix particulier du solveur en cas d’égalité. Les arrondis des régressions peuvent dépendre de l’environnement.

```python
import subprocess, sys
for p in ("cube lecture transposer sparse ordre saturation permanente invariant "
          "adaptatif plans decision prevoir histoire transfert bascule tours "
          "greffes lettre temoins dose figure").split():
    subprocess.run([sys.executable, "-B", "-X", "utf8", p + ".py", "--check"], check=True)
```

Enlever l’option --check dans une copie pour régénérer les données. Le script sparse.py recherche alors de nouveaux certificats au lieu de contrôler ceux du dépôt. Les commandes de calcul n’utilisent ni accès aux poids ni requêtes au réseau. Leurs entrées sont contrôlées par les manifestes des campagnes sources.

## Clés de lecture

* Dans [mesures.csv](mesures.csv), v, z et r sont les signes des votes, attributions et rôles demandés. Le code interne 4, 2, 1 inverse respectivement ces trois dimensions. Le lecteur ne voit pas ces trois valeurs absolues. Dans [les lecteurs](lecteurs.csv), m désigne les marges et t les premiers jetons. Un numéro après la lettre donne le déplacement relatif. Le plan k conserve les transformations dont le produit scalaire binaire avec k est nul. Les réponses d’un même groupe sont déterminées conjointement. Le coût est le nombre de marges pour une cible isolée, sans facturer plusieurs fois les données réutilisées.
* Les index de texte et d’objet partent de zéro. Dans [les certificats affines](affines.csv), la ligne est l’indice du cube multiplié par huit, plus l’indice binaire du texte. Les 240 cubes de C176 suivent l’ordre math, sft, persona, rlvr et qwen, puis français, anglais, objet et codage. Les 112 cubes de C169 sont évalués séparément. Chaque support utilise une constante libre. Les 160 impossibilités ont des témoins d’annulation positifs.
* Les premières lettres libres autres que A et B restent hors format. Une égalité, une abstention ou une absence de réponse ne donne pas une réussite. Une lecture corrigée de la marge est évaluée séparément de la sortie libre. Les tests de suivi entre supervisé, DPO et final vérifient que les variantes analysées ont bien des lettres libres. Les fichiers de prévision utilisent une probabilité estimée de l’événement observé. La colonne truth de previsions.csv désigne cette indicatrice, pas la bonne lettre du colis.
* Les états des greffes sont ordonnés aa, ba, ab, bb. L’indice d’une présentation de C169 est deux fois l’objet plus le codage. Dans lettres.csv, celui d’une requête est sept fois la présentation plus la position parmi neutre, demandeur 0 et 1, invité 0 et 1, marque 0 et 1. Les intervalles de correction sont ouverts. Si la borne basse dépasse la borne haute, aucune correction uniforme ne suffit. Dans les chemins, 1 signifie que les poids inférieurs sont changés en premier, 2 les supérieurs.

## Statut de méthode

G réformé, révision b82ec7f34f2a17725e618676c1f79cf904729f67 avec coordination G ultime. Ce jalon est exploratoire sur des résultats archivés. Les notes locales des différentes étapes ont été réunies dans le même commit. Elles ne constituent ni un préenregistrement, ni une validation indépendante, ni un examen d’antériorité.

[Première question](Plan.md) · [Choix des lecteurs](Lecture.md) · [Après le premier résultat](Extension.md) · [Retour aux fautes](Retour.md) · [Contre-épreuves](Falsification.md) · [Transfert historique](Trajectoire.md) · [Disparitions](Bascule.md) · [Retour aux substitutions](Renversement.md) · [Adaptation](Adaptation.md) · [Sélection des plans](Selection.md) · [Greffes](Greffes.md) · [Lettre](Lettre.md). Les décalages spécifiques au texte calculés dans temoins.py et dose.py sont un contrôle supplémentaire après ouverture des échecs du décalage uniforme.
