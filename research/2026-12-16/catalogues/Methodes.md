# Certificats, décodeurs et réplication

G réformé, version de référence b82ec7f34f2a17725e618676c1f79cf904729f67, coordination G ultime. Ce volet suit [le plan exploratoire](Plan.md). La règle d’abstention initiale, les deux témoins et la recherche du bit suspect en font partie. La correction par résidus binaires a été conçue pendant le calcul. Les certificats par voisinage, la frontière du quart et l’analyse du cube complet sont des prolongements exploratoires. Les catalogues et les mesures de C196 avaient été examinés. Aucune nouvelle observation, aucune réplication extérieure et aucun préenregistrement ne sont revendiqués.

## 1. Comment vérifier une famille de catalogues sans énumérer les permutations

Coder les lignes en bits 0 et 1. Pour chaque catalogue candidat, former X en ajoutant une colonne constante. Le projecteur de l’espace de lecture affine est P = X(XᵀX)⁻¹Xᵀ. Une permutation des réseaux conjugue P par la matrice de permutation. Le multiensemble des éléments diagonaux est donc invariant. Un catalogue dont ce multiensemble diffère de tous les autres ne peut donner une lecture générique commune avec un autre candidat, à permutation près. Dans le catalogue, si les éléments diagonaux sont tous différents, seule l’identité préserve P. En cas d’égalité on peut comparer les profils formés de la diagonale et de la ligne entière triée. Des profils tous distincts excluent encore les symétries.

Ces comparaisons portent sur les **catalogues candidats**, avant toute utilisation d’une mesure. Une seule lecture ne permet généralement pas de calculer P directement. Le certificat prouve l’unicité générique par le [théorème](Theoreme.md). Il ne fournit pas un décodeur rapide pour un scalaire. Quand la matrice de mesures augmentée par la constante engendre l’espace complet du modèle affine, son projecteur est directement accessible.

Toutes les entrées de P sont rationnelles. Une différence après réduction modulo un nombre premier, avec inverse existant, prouve une différence rationnelle. Une égalité modulaire reste indécise. [rigidite.py](rigidite.py) vérifie la primalité de 2³¹−1 par division et emploie les entiers de Python. [profils.py](profils.py) réexamine les diagonales égales sur les voisinages d’un bit. Les nombres dans [petits.csv](petits.csv) représentent les bits de chaque ligne en commençant par le moins significatif. Les petits exemples ont été trouvés par recherche puis vérifiés directement. Pour sept choix, le témoin de onze lignes permet de distinguer 78 possibilités, y compris les 77 changements de bit. Une recherche infructueuse à dix lignes ne prouve aucune impossibilité. En dimensions 24, 28 et 32, [temoins.csv](temoins.csv) donne des exemples à p+2 lignes. Le rang et l’ambiguïté d’une base affine à p+1 lignes prouvent la minimalité pour ces trois dimensions sous les hypothèses du problème.

### Remplacer une ligne ou effacer des lectures

[ligne.py](ligne.py) examine, autour de chacune des 64 listes nominales, le catalogue inchangé et chacun des n(128−n) remplacements par une ligne absente. Deux autres épreuves enlèvent une puis deux observations, sans remplacement simultané. Pour une édition de la ligne i par un incrément Δ, écrire G = XᵀX et

    u = X G⁻¹ Δ,    a = ΔᵀG⁻¹Δ,    q = (I−P)eᵢ,    b = 1 + uᵢ.

Les colonnes correspondant aux directions orthogonales à Δ dans l’espace des paramètres gardent le même effet. Leur espace de lecture a pour projecteur P − uuᵀ/a. La direction résiduelle après édition est proportionnelle à bu + aq. Le nouveau projecteur s’obtient donc par

    P′ = P − uuᵀ/a + (bu + aq)(bu + aq)ᵀ / [a(b² + aqᵢ)].

Pour supprimer des lignes I, sur le complément J le nouveau projecteur est P_JJ + P_JI (I − P_II)⁻¹ P_IJ, formule obtenue en remplaçant G par G − X_Iᵀ X_I puis en multipliant. Les inverses et les cas dégénérés sont contrôlés. Les calculs directs sur des cas choisis vérifient les mises à jour.

[direct.mjs](direct.mjs) recalcule les 216 832 catalogues candidats sans aucune mise à jour, par élimination sur la matrice de Gram de chaque candidat, modulo 1 000 003. Les produits et sommes intermédiaires restent des entiers inférieurs à 2⁵³ en valeur absolue. La fonction de calcul a été exécutée dans un moteur JavaScript. Les 192 décisions et les effectifs concordent entre [ligne.csv](ligne.csv) et [direct.csv](direct.csv). Il s’agit d’un double calcul par le même auteur. Les nombres de collisions intermédiaires peuvent différer selon le premier utilisé.

## 2. Essai sur les réseaux ajustés

Les valeurs proviennent des deux collections à sept préférences des fichiers `new-smol` et `new-pythia` du [dossier de mesures](../prospectif/mesures/). Les modèles, versions et textes sont dans [tinyweights.py](../prospectif/tinyweights.py) et [bank.py](../prospectif/bank.py). SmolLM2 135M Instruct fournit deux cubes, descente à pas fort et AdamW, et Pythia 14M un cube à pas fort. Dans chacun des trois cubes, les 128 configurations sont obtenues par quatre mises à jour de tous les paramètres. Les seize colonnes de lecture sont les écarts de logits A moins B sur des textes distincts de l’entraînement. Elles partagent une structure de question et de vote. Les premières lettres libres ne servent pas à ces calculs.

Les graines de catalogue 19600 à 19631 déterminent les sous-listes de taille 24 puis 36. Les modèles se répètent entre les listes, et une liste à 24 est contenue dans celle à 36 de même graine. Les graines 19629 pour 24 et 19625 pour 36, retenues dans C196 par séparation des profils, sont isolées par `selected=1`. Les autres listes sont les 31 de chaque taille. Elles avaient déjà été évaluées sans les pivots. Ni intervalle binomial ni conclusion sur des trajectoires indépendantes.

[essai.py](essai.py) reproduit les tirages de C196. Les deux ordres de lignes sont mélangés indépendamment. Les colonnes de lecture sont mélangées et leur orientation est tirée au hasard. Le décodeur accède seulement aux valeurs et au catalogue désordonné. Dans le premier leurre, les colonnes sont indépendamment remélangées entre les réseaux. Dans le second, on choisit uniformément un des bits dont l’inversion donnerait une ligne non déjà présente. Chaque catalogue a la même altération dans les trois cubes. Les trois entrées reçoivent la même recherche, y compris le leurre. Les indices vrais ne servent qu’à noter les propositions et à isoler l’essai informé.

Le projecteur A des mesures utilise une constante et les sept premières directions singulières à gauche après centrage. Le projecteur B du catalogue utilise toutes ses colonnes et la constante. [Les pivots de C196](../anonyme/pivots.py) commencent par un appariement de profils puis essaient les n destinations de chacune des trois lignes de levier minimal, médian et maximal. Chaque départ autorise des échanges améliorants. Le coût final est calculé sur les projecteurs arrondis au cent-millième. Le budget est 3n+1 départs par entrée. Le nombre d’échanges et le temps de calcul peuvent varier. Ce budget ne certifie pas l’optimum global.

L’écart entre projecteurs, en norme de Frobenius divisée par √14, est comparé à 0,40. Le carré du résidu de prédiction de la ligne i à partir des autres est la diagonale de (I−B)A(I−B) divisée par (1−Bᵢᵢ)². La règle exige simultanément que le maximum ne dépasse pas quatre fois la médiane. La réparation initiale essaie chaque bit admissible de la ligne de plus grand résidu, sans modifier l’affectation des lignes. Elle retient la meilleure amélioration stricte. On la calcule sur toutes les entrées, y compris quand la règle d’abstention refuse.

## 3. Deuxième critère et correction conditionnelle

[syndrome.py](syndrome.py) reprend le même budget et oppose à B la matrice de Gram des vecteurs de signes centrés divisée par n, plus le projecteur sur les constantes. Si Z est la liste déjà appariée de signes et D = I−A, minimiser le carré de la distance entre A et cette seconde matrice revient, avant arrondi, à minimiser ‖DZ‖². Les normes séparées sont invariantes par permutation et seul leur produit scalaire varie. L’option `oracle` conserve le véritable appariement. C’est une mesure de diagnostic plus informée, sans coût de recherche comparable.

Appelons syndrome le résidu DZ. Inverser le bit zᵢⱼ change la colonne j de ce résidu de −2zᵢⱼ Deᵢ. La réduction de son énergie est exactement 4(zᵢⱼ(DZ)ᵢⱼ − Dᵢᵢ). On compare cette correction à celle qui minimise le plus grand résidu absolu normalisé par Dᵢᵢ, en conservant la possibilité de ne rien changer. Les colonnes sont orientées dans le catalogue. Le calcul du projecteur A reste invariant aux permutations et changements de signes des colonnes de mesure.

**Portée du certificat conditionnel.** On suppose ici la correspondance des lignes correcte. Si dᵢ = Dᵢᵢ > 0 et ρ = max pour i différent de j de |Dᵢⱼ|/√(dᵢdⱼ), deux listes différentes à au plus un bit du catalogue fourni ont des résidus normalisés séparés d’au moins 2(1−ρ) en norme maximale. En effet, si elles diffèrent sur une seule case dans une colonne, la différence vaut 2 sur cette case. Si deux bits d’une même colonne diffèrent, examiner la ligne des deux dont dᵢ est le plus grand. La contribution diagonale de 2 y est compensée d’au plus 2ρ. L’inégalité triangulaire garantit donc au plus une liste de résidu strictement inférieur à 1−ρ. L’existence d’une liste sous ce seuil ne garantit jamais que l’histoire réelle satisfait ce seuil. La comparaison directe avec le second meilleur résidu vérifie aussi l’unicité sous une tolérance de 1. Les tests de ce second script utilisent des marges de sécurité numériques. Une inversion globale d’une colonne est indétectable si l’on retire la restriction d’une erreur et qu’on ne connaît pas les conventions des choix.

## 4. Origine des fausses corrections sur la grille d’entraînement

Après examen des bits modifiés, [spectre.py](spectre.py) et [energie.py](energie.py) utilisent les **128 identités vraies**. C’est une expérience de diagnostic accessible à l’expérimentateur. Cette information serait indisponible pour la reconstruction anonyme. Les colonnes de la matrice H sont les produits des sous-ensembles des sept signes, y compris le produit vide. On vérifie HᵀH = 128 I. Pour la matrice M des mesures externes, les coefficients de Walsh sont HᵀM/128. Avec l’identité de Parseval, la part d’un ordre est la somme des carrés de ses coefficients, divisée par celle de tous les ordres non constants. Cette part quantifie une variance sur le plan factoriel et ne constitue pas un score de prédiction hors de la grille.

Le défaut du choix j est ‖(I−A)Yⱼ‖²/128 où Yⱼ est la colonne des signes du choix j sur le cube entier. Il vaut zéro si le choix appartient à l’espace estimé et un s’il lui est orthogonal. Le défaut total, entre zéro et sept, est la somme sur les choix. Dans [directions.csv](directions.csv), la colonne `separate` mesure la partie du vecteur d’effet principal qui reste après sa régression sur les six autres. [echanges.csv](echanges.csv) compare aussi les 32 paires d’histoires obtenues en échangeant deux signes opposés à autres signes constants.

Trois contrôles numériques confrontent le retrait de toutes les composantes d’ordre deux à d’autres changements de M. Le premier retire 21 composantes d’ordre supérieur parmi 99, avec 32 sélections. Les deux autres atténuent en bloc les ordres trois à sept. Si r est le rapport entre l’énergie des paires et celle des ordres supérieurs, soustraire la fraction √r des ordres supérieurs égale la **norme du changement**. En soustraire 1−√(1−r) égale la **variance retirée**. Les deux égalités sont vérifiées dans le code. L’espace de rang sept est ensuite réestimé. [dommages.csv](dommages.csv) maintient la correspondance vraie et cherche les corrections destructrices et les échanges améliorants. Aucun de ces retraits ne réentraîne un modèle.

[paire.py](paire.py) retire séparément chaque interaction du signal mesuré et la réintroduit séparément dans le signal additif. [rang.py](rang.py) rapporte la norme carrée du contraste des colonnes 0 et 3 qui échappe à chaque sous-espace des mesures, ainsi que la décomposition de chaque direction singulière en ordres factoriels.

## 5. Comment rejouer

Conserver côte à côte les répertoires [prospectif](../prospectif/README.md), [anonyme](../anonyme/README.md) et celui-ci dans la révision scientifique. Le calcul original a employé Python 3.14.3, NumPy 2.5.5, SciPy 1.18.1 et un fil OpenBLAS. Les programmes de preuve combinatoire et modulaire, hormis la génération des listes, demandent uniquement la bibliothèque standard. L’ordre de lecture des matrices et les égalités proches de la précision machine peuvent dépendre de l’environnement. Garder les fins de ligne LF. Aucun téléchargement ni accès aux poids n’est nécessaire.

Depuis ce répertoire, exécuter les commandes suivantes. Le premier bloc vérifie l’intégrité et les résultats enregistrés, sans relancer les recherches par pivots. Le second permet un recalcul complet plus long. Le contrôle direct JavaScript utilise Node. Les calculs JavaScript publiés ont également une fonction autonome prenant le contenu du CSV en entrée.

```sh
python -B -X utf8 verifier.py
python -B -X utf8 bilan.py --check
node direct.mjs --check
```

```sh
export OPENBLAS_NUM_THREADS=1
for f in listes rigidite profils ligne quart effacer essai syndrome bilan spectre energie paire rang figure
do
  python -B -X utf8 "$f.py" --check || exit 1
done
```

Sans `--check`, les programmes régénèrent leurs tableaux. [bilan.py](bilan.py) contrôle les 1 152 permutations estimées, les 576 diagnostics à ordre connu et les corrections associées. La première recherche par pivots des projecteurs a été effectuée dans deux programmes. Les appariements publiés redonnent les scores de l’essai initial. La recherche binaire, les certificats et les tableaux n’ont pas tous fait l’objet d’un second rejeu intégral. Le manifeste ne certifie que les octets. Les contrôles croisés sont décrits séparément.
