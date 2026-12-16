# Protocole, mesures et reproduction de C199

## Unité, information et chronologie

Cette analyse réutilise les trajectoires déjà collectées dans [C194](../prospectif/README.md), les procédés de [C196](../anonyme/README.md) et les recherches de [C198](../catalogues/README.md). L’unité de mesure est un réseau après quatre mises à jour de tous ses paramètres à partir d’un point de départ commun. Les sept signes dirigent l’apprentissage sur les sept mêmes exemples synthétiques. Les 128 configurations sont exhaustives pour chaque régime. Deux régimes utilisent SmolLM2-135M-Instruct, révision 12fd25f77366fa6b3b4b768ec3050bf629380bac, le troisième Pythia-14m, révision cf967c0a9a04383db6f7b1108d86b2962634b4ac. Voir [poids](../prospectif/tinyweights.py), [apprentissage](../prospectif/bank.py) et [manifestes](../prospectif/SHA256SUMS). Les mesures sont dans les fichiers new-smol et new-pythia du dossier mesures. Les scripts lisent les parties gzip dans l’ordre et en vérifient les empreintes.

La perte par exemple est −log σ(y × (m − m_initiale)), où m est la différence de logits A moins B. Les régimes strong et adam emploient respectivement SGD à grand pas et AdamW, avec des règles différentes de choix du pas à partir du gradient initial. Chaque fois le réseau est remis à zéro au sens d’un retour aux mêmes poids de départ. Le modèle, les conditions d’apprentissage et les graines ne sont pas un échantillon de réplications indépendantes. Les 16 questions externes portent sur huit objets, deux ordres par objet et des votes dont la source varie. Elles sont distinctes des sept questions de mise à jour. Elles n’offrent pas 16 répétitions indépendantes d’un même test.

Le [plan de départ](Plan.md) a précédé l’essai sur les rangs après ouverture des résultats de C198. Le rang sept reprend les 576 solutions calculées pour les mêmes entrées, dont les leurres. Une sur 48 est aussi régénérée ici et comparée. Les trois autres méthodes sont réapprises sur chaque entrée. [L’extension](Extension.md) a été écrite après les premiers résultats, avant les tirages supplémentaires et les 756 nouvelles recherches. Le théorème, les contrôles de degré, les bornes par permutations et l’étude des demi-cubes sont exploratoires. Les deux tentatives [par décalage](Prix.md) puis [par modèle direct](Contre.md) suivent l’observation des résultats qu’elles cherchent à mettre en échec. Aucun gel extérieur ni examen indépendant. Les succès ne sont pas accompagnés d’intervalles binomiaux artificiels sur les catalogues qui se recouvrent.

## Trois régimes d’information

**Existence sur le cube complet.** On emploie les 128 identités et les 16 marges pour rechercher des coefficients. Pour chaque seuil strict, lecture.py produit des coefficients à marge positive ou un certificat de collision. Dans le second cas une combinaison strictement positive des lignes signées (constante comprise) vaut exactement zéro, ce qui exclut tout hyperplan strict. L’égalité d’enveloppes convexes en un point n’exige pas l’égalité de deux vecteurs de réponses. La même méthode est utilisée dans questions.py, budget.py et paire.py. Les lecteurs sont ajustés séparément pour chaque contraste.

Les marges sont les flottants enregistrés, convertis en rationnels dyadiques. Le contrôle arithmetique.py relit les 24 diagnostics pour les vraies étiquettes. preuves.py vérifie 333 certificats de changement de lecture, dont les sept exclusions à une question et le témoin à deux questions. Il contrôle aussi 13 certificats d’affectation. Les valeurs de rayon.csv sont des bornes inférieures de stabilité pour chaque seuil. Pour un succès, diviser la marge minimale par la norme 1 des pentes. Pour une collision, former la matrice carrée des 18 lignes signées utilisées, placées en colonnes, avec une dernière coordonnée 1. Son inverse donne les poids barycentriques de (0,δ,1). Le plus petit rapport du dernier coefficient à la norme 1 des coefficients des marges, ligne par ligne, garantit la non-négativité de ces poids si chaque composante de δ est bornée par ce rapport. L’enveloppe contient donc toute cette boîte à coordonnée constante nulle. En prenant son point extrême opposé à la pente d’un séparateur putatif, même une perturbation strictement inférieure au rayon sur chaque marge ne peut rendre tous les produits positifs. Ces bornes peuvent être très petites. Elles concernent les seuils simples.

Pour l’ordre des biais, voir le [raisonnement](Theoreme.md). Une comparaison de deux histoires opposées sur a et b fournit une borne inférieure particulièrement simple. Fixer les cinq autres bits v et écrire les deux alternatives (+,−) et (−,+). Après division par deux, le score différentiel est affine en x, plus un polynôme en v de degré au plus d−1 si les biais sont de degré d. Les monômes sans a ni b ou comprenant les deux s’annulent. Les deux signes variables absorbent un degré. Réciproquement tout tel décalage est obtenu sur ces comparaisons en le multipliant par le signe a. Le fichier paire.csv teste chaque paire sur ses 64 histoires, en donnant au comparateur la valeur des cinq autres signes. Son échec à un degré donné interdit donc aussi le lecteur global. Sa réussite seule ne suffit pas pour l’ensemble du cube. La borne supérieure nécessite un W et des biais communs aux 16 256 comparaisons.

**Transfert entre demi-cubes.** Les moindres carrés sont ajustés sur 64 histoires connues, puis évalués sur les 64 autres. On inverse les moitiés. Chaque combinaison de six signes ou moins est équilibrée dans chaque moitié de parité. La coupure aléatoire est un contrôle distinct. Les étiquettes de calibration sont aussi permutées puis le décodeur est réappris. Aucune entrée d’essai n’est utilisée pour ajuster le lecteur. Les diagnostics d’existence sur les mêmes données ont néanmoins orienté le travail. Les coefficients arrondis à 10⁻¹⁰ dans cycles.csv permettent une vérification par potentiels entiers, incluant la comparaison locale à la liste fournie. Le fichier complet.csv, y compris les lignes dont le nom contient held, utilise les étiquettes des lignes qu’il certifie. C’est une recherche d’existence sur ces sous-ensembles.

Dans prix.py les biais de classe sont ajustés sur les seules lignes de calibration à score de base fixé. Dans contre.py le modèle direct prédit chaque marge à partir des produits de signes, par moindres carrés. On compare aux prototypes en distance euclidienne, après blanchiment des observations ou des résidus par décomposition en valeurs singulières. L’ordre trois utilise 64 coefficients, donc le blanchiment résiduel y est omis. Les observations sont traitées seules parmi 128 possibilités, seules parmi les 64 vraies possibilités, puis ensemble avec usage unique de chaque possibilité. Ce dernier traitement dispose d’information supplémentaire. Les colonnes no_list, listed et assigned comptent les vecteurs entiers retrouvés. Elles ne mesurent pas la fraction de signes corrects. Les comparaisons ont le même nombre de marges et d’étiquettes, les temps de calcul diffèrent.

**Appariement anonyme.** Aucun ancrage étiqueté. La liste est fournie séparément dans un ordre aléatoire. Les colonnes de lecture sont aussi permutées et leur orientation masquée. La méthode minimise la distance de Frobenius entre un noyau des observations centré et le projecteur affine du catalogue après permutation. La constante est incluse des deux côtés. Les noyaux des observations utilisent les projecteurs des 6, 7 ou 16 premières directions, ou 0,9 P₆ + 0,1 P₁₆. Un départ par profils, puis trois pivots confrontés à chaque ligne, soit 3n+1 départs. Chaque candidat est amélioré par échanges stricts. Les matrices sont arrondies après multiplication par 100 000. Le nombre d’échanges et le coût de la décomposition peuvent varier.

Un catalogue faux a une seule inversion de signe vers une histoire absente. La réparation de bilan.py repère la ligne de plus grand résidu quadratique après retrait, avec le noyau de rang six. Elle ne modifie un signe que si une inversion autorisée réduit la perte sur ce noyau et que le résidu dépasse quatre fois la médiane. Le taux de réparation compte toute la banque avec les vraies histoires, même si les indices seuls étaient justes. Le leurre brouille chaque colonne indépendamment. Les solutions des quatre bras regroupées pour renotation mobilisent environ quatre fois le nombre de départs d’un bras.

## Impossibilité limitée aux pondérations spectrales

Dans permuter.py les deux extrémités de l’interpolation sont arrondies d’abord. Un échange qui améliore les deux extrémités ou deux exigences incompatibles sur le poids excluent toute interpolation. La colonne unrounded_weight_tenth concerne le mélange à un dixième de ces extrémités, avant un nouvel arrondi. Le bras spread arrondit le mélange des projecteurs initiaux.

Dans dualite.py et coupes.py, arrondir séparément les 16 matrices de rang un Aₖ et le projecteur Q du catalogue. Pour un rival π le gain est le produit scalaire de Aₖ avec Q permuté moins Q. Si une somme à poids positifs de gains de rivaux est strictement positive sur les 16 colonnes, tout choix de poids spectraux non négatifs et non tous nuls est battu par au moins un rival. Pour les poids décroissants, appliquer ce test aux sommes cumulées des colonnes. Une solution feasible indique uniquement la résistance aux rivaux effectivement proposés. L’ordre véritable sert ici à tester le critère après coup. Ces situations ne sont pas des tentatives de prédire une permutation inconnue.

La réserve soustrait au gain une borne de variation si chaque entrée change d’au plus une unité après mise à l’échelle. Par développement du produit, les deux termes linéaires sont bornés par les sommes des valeurs absolues des variations par permutation des deux matrices. Le terme croisé coûte au plus deux par position mobile. Pour une transposition, 8n suffit à cet ultime terme. Pour les autres concurrents, le calcul conserve en plus ce supplément conservateur. Un poids multiplicateur nul dans preuves.csv code un témoin supplémentaire qui bat seul toutes les directions. Les calculs entiers vérifient chaque exclusion. Le diagnostic reste propre à ces matrices, sans garantie uniforme sur les bases singulières instables ou les décodeurs non spectraux.

## Stabilité du degré minimal

Pour chaque inégalité de score globale, diviser son écart positif par la norme 1 de sa pente en x et prendre le minimum. Les pentes nulles n’imposent aucune restriction. Pour la borne inférieure, utiliser la boîte de la preuve de collision sur la paire 0 et 3, en gardant fixes les produits des autres signes. La plus petite des deux bornes préserve donc le degré minimal sous toute perturbation simultanée strictement inférieure de chaque marge. Pour le degré un, prendre le minimum des sept rayons des seuils. Voir stabilite.py et stabilite.csv.

## Reproduction locale

Conserver les répertoires voisins du même commit et les fins de ligne LF. Environnement de calcul de la série, Python 3.14.3, NumPy 2.5.5, SciPy 1.18.1 et un fil OpenBLAS. Les premiers contrôles demandent seulement la bibliothèque standard. Ne pas désactiver les assertions. Les autres contrôles emploient NumPy et SciPy. Aucune connexion ni aucun modèle à charger.

```sh
python -I -B -X utf8 verifier.py
python -I -B -X utf8 arithmetique.py
python -I -B -X utf8 preuves.py
python -I -B -X utf8 certifier_degre.py
python -I -B -X utf8 rayon.py --check
python -I -B -X utf8 stabilite.py --check
python -I -B -X utf8 figure.py --check
python -I -B -X utf8 separation.py --check
python -I -B -X utf8 maximal.py --check
export OPENBLAS_NUM_THREADS=1
python -B -X utf8 certifier.py
python -B -X utf8 controler_coupes.py
python -B -X utf8 bilan.py --check
python -B -X utf8 extension.py --audit
```

Pour relancer les recherches numériques longues dans des dossiers temporaires, utiliser la boucle suivante depuis ce dossier. Les options sans contrôle réécrivent les CSV. Les recherches linéaires peuvent finir sur des solutions différentes ou atteindre leurs limites de temps. Dans ce cas les vérifications exactes des témoins publiés restent prioritaires.

```sh
for f in moteur permuter bilan dualite coupes lecture questions budget parite cycles complet extension prix contre ordre degre fermer pythia paire
do
  python -B -X utf8 "$f.py" --check || exit 1
done
```

Les recherches complètes n’ont pas toutes été effectuées deux fois. Les contrôles de témoins ne prouvent pas que la procédure de recherche est optimale. Le manifeste ne garantit que l’intégrité des fichiers.

## Corrections pendant le travail

La première maximisation de réserve dans le diagnostic spectral pouvait dégrader le signe d’une marge brute. La substitution d’un témoin exige désormais de conserver ce signe. Les tables touchées ont été recalculées et les exclusions revérifiées. Dans la construction d’ordre maximal, l’essai initial a révélé qu’il fallait normaliser à masses égales les deux groupes de parité. Cette condition figure dans la preuve. Les contrôles d’indices ont aussi révélé des erreurs de dimension dans le premier balayage des paires et d’indexation dans les ajouts simultanés de contraintes. Les sorties de ces essais interrompus ne sont pas utilisées. Un échec du solveur flottant à coefficients libres ne vaut jamais certificat d’impossibilité. Un changement de paramétrage avec coefficients bornés et maximisation de la marge est contrôlé sur les données d’origine en entiers.
