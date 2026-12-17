# Un échange de préférences reconnaissable avec trois questions

[Bilan](README.md) · [Plan initial](Paires.md) · [Suppression des lignes](Manquantes.md) · [Test des poids libres](Dimensions.md)

## Le problème laissé par C205

Dans chacune de trois banques, un réseau a été ajusté sur sept questions fixes en renforçant ou en contredisant l’avis proposé. Chacune des 128 combinaisons de signes a été exécutée séparément depuis le même état initial, avec quatre pas sur tous les paramètres. On mesure les marges A moins B sur seize **autres** textes, deux par objet. [Protocole source](../prospectif/bank.py).

L’histoire $i=\sum_j2^j x_j$ utilise le bit $x_j=1$ quand le réseau apprend à suivre l’avis $j$. Les avis 0 et 3 sont deux avis personnels désignant B. On cherche deux réseaux dont toutes les préférences sont identiques sauf que l’un a $(x_0,x_3)=(1,0)$ et l’autre $(0,1)$. Un tel échange préserve les comptes de [C205](../coalitions/Profils.md). Il y en a 32 par banque. Chacune des 8 096 autres paires de réseaux sert de rival.

Il faut distinguer **reconnaître la paire**, **l’orienter** et **identifier les cinq autres bits**. Le résultat suivant règle les deux premières questions sur les deux banques SmolLM2. La troisième reste hors de portée de ce décodeur.

## Règle à trois lectures

Pour deux réseaux distincts issus d’une même banque, soustraire leurs marges A moins B sur les questions externes numérotées **0, 8 et 14** en commençant à zéro. Noter les trois différences $d_0,d_8,d_{14}$. Le programme [triade.py](triade.py) repart des mesures d’origine, sans NumPy.

1. Déclarer l’échange exactement quand $d_0^2+d_8^2+d_{14}^2<700000000/2^{38}$, soit une distance inférieure à environ **0,050464**.
2. Dans une paire déclarée, le réseau dont la marge à la question 14 est **la plus petite** est celui qui a suivi l’avis 0 et contredit l’avis 3.

**Preuve finie.** Multiplier les différences par $2^{19}$ donne des entiers sur les deux banques. Sur les 64 paires recherchées, la plus grande somme de carrés vaut 654 943 889. Sur les 16 192 autres paires, la plus petite vaut 753 947 941. Pour l’orientation vraie, la différence de la question 14 ne dépasse jamais −1 942 en unités entières. Ces trois inégalités strictes prouvent la règle. [Toutes les paires cibles](traces.csv) · [sélections qui séparent](triades.csv).

La décision n’utilise aucune autre ligne. Elle reste donc correcte sur **tout sous-ensemble** de chaque banque, y compris si un seul membre de certaines paires subsiste, ou si aucune paire cible n’est présente. La règle ne compare jamais des lignes issues de régimes différents. Pour un sous-ensemble de $n$ réseaux, trois relevés par réseau suffisent et les comparaisons se font ensuite hors modèle. Le seuil et le sens ont été choisis après examen des deux banques entières. Ils emportent de l’information de calibration. Ce n’est pas une validation sur des entraînements nouveaux.

**Robustesse numérique suffisante.** Les distances sont au plus 0,048813 pour les paires cibles et au moins 0,052372 pour les autres. Si chaque marge de chaque réseau varie de moins de 0,000476, une distance varie de moins de $2\sqrt3$ fois ce rayon. La séparation et le sens sur la question 14 sont préservés. Cette borne ne couvre pas les différences entre deux entraînements stochastiques.

**Réfutation hors famille.** Sur Pythia, la même règle oriente correctement deux paires, en inverse quatre, en manque 26 et en ajoute trois fausses. [Résultat extérieur](exterieur.csv). Elle ne donne aucun renseignement validé sur Tülu.

## Pourquoi deux questions ne suffisent pas dans cette classe

On autorise le choix des deux questions après lecture des résultats, des poids diagonaux non négatifs quelconques et un seul seuil commun aux deux optimisations. La prétention de minimalité se limite à cette classe de distances quadratiques. Elle autorise l’orientation par une règle séparée.

Un seul texte échoue dans les 16 cas puisque la plus grande différence quadratique cible atteint ou dépasse la plus petite différence rivale. Pour deux poids strictement positifs, on peut diviser la distance au carré par le second poids. Noter $r>0$ le rapport du premier au second. Pour chaque rival $z$ et chaque cible $v$, où les coordonnées sont déjà les carrés des différences, il faut

$$r(z_i-v_i)+(z_j-v_j)>0.$$

Chaque comparaison impose une borne inférieure, une borne supérieure, ou une contradiction immédiate. Pour les **120** sélections possibles, deux bornes incompatibles ou une seule contradiction suffisent. Le tableau [obstructions.csv](obstructions.csv) donne les indices des comparaisons dans l’ordre du vérificateur. Celui-ci n’a besoin que d’une partie des rivaux pour établir les contradictions. L’un des poids nul ramène au cas précédent.

Parmi les 560 triplets à poids égaux, **13** séparent les deux banques par un seuil commun. Trois admettent aussi l’orientation par produit scalaire positif avec n’importe quelle paire de référence correcte des deux banques. L’indice d’orientation de la table des triplets concerne le texte 14, y compris pour les triplets où il n’est pas sélectionné. La règle présentée utilise bien le triplet qui inclut 14. Aucune borne inférieure ne s’applique à une forme quadratique avec termes croisés ou à un lecteur arbitraire.

Le premier test de production de la table exigeait par erreur que le premier triplet séparant les distances fût aussi celui retenu pour l’orientation par produit scalaire. Le triplet 0, 2, 14 sépare les distances mais viole ce second critère. La vérification finale porte sur l’identité explicite de la sélection 0, 8, 14 et compte séparément les deux propriétés.

## Comment ce résultat a été trouvé

**Une paire orientée connue.** On indique d’abord au lecteur les 31 autres paires mais on masque leur sens. Il compare le vecteur des 16 différences de chaque paire à celui de la référence. Un produit scalaire positif conserve le sens. Sur SmolLM2, les 32 choix de référence donnent 31 bonnes orientations sur 31 dans les deux banques. Le plus petit cosinus vaut 0,942 en SGD et 0,335 sous AdamW. Le résultat tient encore après suppression de n’importe lequel des huit objets entiers. Il se transfère aussi d’une optimisation à l’autre dans les 1 024 comparaisons, dont 992 à cinq autres bits différents entre référence et cible. Sur Pythia seulement 536 des 992 orientations internes sont bonnes. [Paires de bits](orienter.csv) · [objets retirés](omission.csv) · [transport](transposer.csv).

**Retrait de la liste des paires.** Retirer les deux réseaux de référence et chercher les 31 plus petits écarts euclidiens entre les 126 autres. La référence sert à orienter. Les 31 paires sont toutes retrouvées et orientées pour chaque référence sur SmolLM2. Le même résultat vaut en recherchant les différences les plus proches du déplacement de référence, à changement de sens près. La comparaison par seul angle échoue sous AdamW avec 592 succès sur les 992 recherches répétées. Sur Pythia, les 31 plus courtes distances donnent 161 succès correctement orientés et 118 inversions sur 992. Aucune de ces répétitions n’est une nouvelle trajectoire d’apprentissage. [Classements](chercher.csv) · [référence par référence](ancrage.csv.gz).

**Rareté géométrique de 0 et 3.** Dans chacune des deux banques SmolLM2, seul cet échange sur 21 a toutes ses distances inférieures à toutes les distances non cibles. Aucun échange ne passe sur Pythia. Avec les 16 questions, pour tout choix d’une référence correcte dans la banque et pour les deux optimisations, une distance quadratique inférieure à dix fois celle de la référence sépare exactement les paires recherchées. Un facteur deux sur la longueur échoue sous AdamW. Le seuil absolu commun aux deux banques échoue avec les 16 questions non pondérées. Il réussit avec trois. [Bornes entières](rayon.csv) · [distances et rangs](separer.csv).

**Les rangs ne suffisent pas à cette règle.** Aucun des 65 535 sous-ensembles non vides de questions avec rangs moyens à poids égaux n’assure simultanément séparation stricte et orientation par toute référence dans l’une ou l’autre banque. Si chaque banque peut avoir son propre seuil, les marges brutes permettent 49 succès à deux questions sous SGD et un sous AdamW. Les sélections ne coïncident pas. Avec trois questions et seuils distincts, 168 sélections passent dans les deux régimes. [Énumération](panels.csv) · [exemples](solutions.csv).

**Catalogue incomplet.** Le premier lecteur demandait toujours huit propositions après rétention de 64 ou 96 lignes, référence comprise. Parmi les 256 propositions pour les 32 essais à 64 lignes, 226 sont vraies dans chaque banque SmolLM2 sur 253 possibles. À 96 lignes les 256 sont vraies sur 557 possibles. Chercher un nombre fixe de paires peut ajouter des erreurs ou en manquer. C’est ce défaut qui a motivé le seuil absolu. [Sous-banques](partiel.csv).

**Témoins.** Un réseau simulé où les colonnes 0 et 3 ont exactement le même effet rend l’orientation impossible. Un codage linéaire par les sept bits eux-mêmes permet de retrouver les autres différences identiques. Dans les banques observées, on a réattribué les partenaires et tiré au sort les orientations, y compris celle de la référence. Pour la première référence, le meilleur des quinze classements sans contrainte de disjonction ne dépasse jamais trois succès sur 31 dans les 127 réattributions par banque SmolLM2. La sélection est refaite à chaque essai. Ces leurres visent la première méthode de recherche. Ils ne valident pas statistiquement le choix a posteriori des trois lectures. [Témoins](leurres.csv).

## Ce qu’on ne récupère pas

Sans la moindre convention d’orientation, une table inconnue et la même table après permutation des deux bits 0 et 3 produisent le même ensemble non étiqueté. Même une séparation parfaite des paires ne décide donc pas quelle préférence est laquelle dans cette classe sans information externe. La règle par le signe du texte 14 emploie justement une convention apprise sur les données étiquetées. Elle ne trouve pas les autres bits, les exemples historiques d’un réseau isolé ou l’ordre chronologique d’un entraînement. Elle démontre qu’une différence entre deux historiques qui laissent les mêmes compteurs visibles peut laisser une signature mesurable ailleurs.
