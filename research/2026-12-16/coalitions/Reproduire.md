# Rejouer C205

Conserver côte à côte les dossiers coalitions, [prospectif](../prospectif/Reproduire.md), [echanges](../echanges/README.md) et [generalisation](../generalisation/README.md) dans l’arborescence scientifique. Depuis coalitions, exécuter avec Python 3.11 ou plus récent, sans optimisation des assertions.

```sh
python -B verifier.py
python -B preuve.py
python -B rejouer.py
```

Les deux premières commandes n’utilisent que la bibliothèque standard. La deuxième relit directement les deux parties de new-smol.json.gz et vérifie les inégalités et trois familles de scores en entiers et fractions. La troisième utilise NumPy 2, ici 2.5.5. Elle contrôle les tableaux et certificats fournis sans réoptimiser, avec comparaison octet par octet. Les nombres flottants imprimés peuvent varier en dernière décimale selon la plateforme. La logique des certificats emploie des entiers. Le manifeste contrôle les octets conservés, sans attester l’authenticité industrielle des fichiers.

Les données proviennent de [bank.py](../prospectif/bank.py) et des fichiers mesures/new-{smol,pythia,third} dans prospectif. Les révisions sont celles des [petits modèles](../prospectif/tinyweights.py) et du [troisième modèle](../prospectif/third.py). Les quatre archives ou parties sont contrôlées contre le manifeste de leur dossier par [data205.py](data205.py). Pour SmolLM2, les sept signes ont deux optimisations. Pythia n’a qu’une banque exhaustive à sept signes. Pour les neuf signes, seules les campagnes ordinaires à support de 36 histoires sont employées. DistilGPT2 intervient seulement à cette étape.

## Comment lire les certificats

Pour les problèmes finis de classement, chaque observation produit une inégalité stricte entre deux scores. En développant ces scores dans la base choisie, on obtient une ligne entière v. Il faut un même vecteur w tel que tous les produits v·w soient positifs. Une solution fournie est vérifiée ligne par ligne. Un refus est prouvé par une somme non vide de lignes, à coefficients entiers positifs, égale à zéro, ce qui contredirait la stricte positivité. Ces deux vérifications se passent d’hypothèse numérique sur le solveur.

* [separer.py](separer.py) vérifie [les séparations](preuves.json.gz) et [les degrés](degres.csv). group=1 autorise une constante par strate et ne monte qu’au degré un. Un degré −1 y indique un échec même avec les termes linéaires. group=0 monte en degré jusqu’au premier succès avec une constante par texte. q=−1 teste les pentes communes avec des constantes propres aux textes. Les lettres manquantes ne sont pas incluses dans le critère letter, et forced compare les deux logits partout. valid vise la présence d’une lettre, three et tokens visent le gagnant avec une classe hors format ou un score par jeton distinct. both et full imposent en plus le classement A contre B même si un autre jeton gagne. Un autre jeton jamais gagnant peut recevoir une constante suffisamment négative.
* [courbure.py](courbure.py) vérifie [les 432 certificats](axes.json.gz). Un signe nul dans [la table](courbure.csv) indique l’impossibilité. Un signe non nul indique l’orientation nécessaire du terme ajouté. Deux orientations possibles impliqueraient par convexité une solution sans ce terme, déjà réfutée. Les retraits sont vérifiés sur toutes les autres lignes.
* [rang.py](rang.py) examine les rangs par contraintes adjacentes et [288 certificats](ordres.json.gz). Les témoins élémentaires comparent quatre paires dont le rapport de signe est lisible directement. La régénération initiale de certains certificats a échoué avec une approximation séparée des fractions. Une élimination rationnelle sur le support proposé a levé cet échec. La vérification finale porte sur les entiers obtenus.
* Pour rechercher d’autres certificats, travailler sur une copie de calcul et lancer séparément les trois scripts précédents sans l’option --check avec SciPy, ici 1.18.1. Les témoins peuvent changer entre solveurs, voire entre versions. Rejouer les fichiers d’origine pour vérifier les témoins publiés. Aucun accès réseau, poids ni service d’inférence n’est requis pour les calculs présentés.

Le [script de rejeu](rejouer.py) donne l’ordre des autres analyses. Les 255 permutations sont communes aux mesures d’une même histoire et au sein de chaque strate. Le témoin de prévision est réajusté sur les historiques de calibration réaffectés. Les expériences de récupération par [mélange](melange.py) vérifient l’égalité avec [l’énumération](collectif.py), y compris les ex æquo dans les coûts. L’exercice ne suppose pas de permutations inconnues d’un auditeur externe. Tous les tableaux comptent les mesures et les comparaisons, sans transformer ces effectifs en tailles d’échantillons indépendants.
