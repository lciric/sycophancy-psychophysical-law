# Une seule ligne peut briser un classement qui résiste au remplacement de toutes

[Retour](README.md) · [Objet de l’essai](Melange.md) · [Appariement polaire C211](../transport/Preuve.md) · [Limite de la famille de lecteurs](Theoreme.md)

## 1. L’expérience sur les deux banques SmolLM2

La table source est le facteur polaire centré en colonnes, arrondi à 26 bits fractionnaires, sur les seize marges externes. Le code choisit une bijection de score maximal entre les observations et les lignes de cette table. La transformation et les associations de la source restent ici fixées. Le résultat concerne exactement ces [tables archivées](../transport/tables.csv).

| Source de la table | Banque cible de départ | Échecs stricts sur les 128 substitutions isolées | Échecs après remplacement de toutes les lignes |
|---|---|---:|---:|
| SGD | SGD | 53 | 0 |
| SGD | AdamW | 50 | 0 |
| AdamW | SGD | 42 | 0 |
| AdamW | AdamW | 41 | 0 |

La substitution remplace la mesure d’une politique par celle de la **même politique** sous l’autre régime. Les sept choix n’ont pas changé. Pour une observation i et une ligne de table j, appeler gᵤ(i,j) la perte de score par rapport à la bonne affectation dans le régime u. C’est le produit scalaire de l’observation i et de la différence des lignes i et j de la table. Chaque cycle non trivial de réaffectation perd une somme strictement positive dans chacune des banques homogènes.

Après modification de la seule observation i, le cycle dangereux doit passer par i. Il suffit de prendre le minimum de la nouvelle perte i vers j plus le chemin le moins coûteux de j vers i dans le graphe d’origine. Ce chemin peut être pris sans répétition puisque chaque cycle non trivial coûte strictement. Le contrôle entier ne trouve aucune égalité sur ces 512 cas. [Tous les signes et chemins de départ](isolations.csv) · [Calcul](frontiere.py)

![Bruit critique du lecteur polaire selon la dispersion des régimes](frontiere.svg)

## 2. Le seuil exact d’hétérogénéité

Autoriser chaque ligne à interpoler ses deux marges vectorielles enregistrées avec une intensité λᵢ dans [0,1]. Une intensité nulle signifie SGD, une intensité un signifie AdamW. On ne suppose aucune interpolation des trajectoires ou des poids. Si les intensités sont toutes égales, chaque perte de cycle est une combinaison convexe de deux nombres positifs. **Aucune intensité commune ne brise donc le classement.**

Soit d une borne sur la différence entre le maximum et le minimum des λᵢ. Soit D(i,j) la norme 1 de la différence des deux lignes de la table. Pour un point de départ u, poser

    hᵤ(i,j) = max(0, gᵤ(i,j) − g₁₋ᵤ(i,j)).

Tant qu’il n’y a pas encore d’égalité, le premier bruit indépendant maximal par coordonnée qui peut la produire est

    r(d) = minimum sur u et sur les cycles C de
           [somme sur C de (gᵤ − d hᵤ)] / [somme sur C de D].

**Preuve.** Pour un cycle fixé et un intervalle [a,a+d], choisir séparément pour chaque ligne du cycle l’extrémité qui coûte le moins. Ce choix dépend du signe de la pente, indépendamment de a. Le coût total est donc affine en a. Il atteint son minimum en 0 ou 1−d. Ce sont exactement les deux régimes de départ de la formule. Tout ensemble d’intensités de dispersion au plus d tient dans un de ces intervalles de longueur d avant minimisation sur a. Le bruit ajoute au pire une perte négative de ε fois la somme des D, atteignable simultanément sur toutes les lignes d’un cycle simple. La décomposition d’une permutation en cycles termine la preuve.

Sur la table SGD, la première dispersion qui permet l’égalité est **30513083081/674174632654**, soit environ 4,5260 %. Elle est atteinte en déplaçant seulement la ligne 55 à partir de SGD, par échange avec 62. Sur la table AdamW, elle est **19515154513/423863586720**, soit environ 4,6041 %, par déplacement de 88 à partir de SGD et échange avec 81. Ce sont des pourcentages de déplacement sur le segment des réponses. Ils ne mesurent ni une fraction d’exemples d’apprentissage ni une proportion de réseaux contaminés.

**Contrôle du continuum.** Le rapport est l’enveloppe inférieure d’un nombre fini de droites. Aux bornes de chaque intervalle publié, des potentiels entiers vérifient que chaque perte d’arc après pénalités est au moins la différence des potentiels. La somme est donc non négative sur tout cycle. Un cycle témoin atteint le rapport aux deux extrémités. Par interpolation linéaire des inégalités et conservation de ce témoin, la borne est exacte entre les deux. Certains sommets tabulés sont des points de contrôle redondants. Le calcul de recherche propose les cycles, le [vérificateur](verifier.py) contrôle les deux régimes et la couverture de chaque intervalle avec des entiers.

[Points et cycles](frontiere.csv) · [Potentiels](potentiels.csv) · [Limites depuis chaque extrémité](extremes.csv)

## 3. À quel moment la dégradation intervient-elle ?

Autre intervention, cette fois sur la source. La cible complète est l’autre régime. Changer une politique source pour le même historique sous l’autre régime, puis recalculer la transformation des 128 lignes avec l’identité de chaque politique conservée, détruit 47 ou 62 classements sur 128 selon la source. Si l’on refait aussi la première attribution avec les sept mesures d’apprentissage de la source modifiée, 46 ou 62 classements finaux échouent. Substituer seulement une ligne du facteur déjà calculé par celle du facteur de l’autre banque donne 8 ou 2 échecs. Les deux opérations numériques sont distinctes. Si la ligne est modifiée dans les seules mesures cibles, le calcul flottant donne 50 ou 42 échecs, comme la table arrondie sur ces deux cas.

[Résultats](recalcul.csv) · [Recalcul](recalcul.py) · [Plan de sensibilité](Rayon.md)

La défaillance vient ici de la règle appliquée à une collection hétérogène. Le [lecteur quadratique](Theoreme.md) construit sur les deux collections complètes peut reconnaître toutes ces observations. Son accès à la calibration est plus étendu que celui du lecteur polaire.