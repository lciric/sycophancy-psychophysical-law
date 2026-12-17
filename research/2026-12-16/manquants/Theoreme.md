# Reconstruction · Une interaction entre préférences devient nécessaire

[Retour](README.md) · [Origine des données](../prospectif/bank.py) · [Lecteurs antérieurs](../rangs/README.md) · [Questions posées](Commun.md)

## 1. Objet du théorème

Une politique q est un vecteur de sept signes. Le signe positif renforce la réponse désignée sur l’exemple d’apprentissage. Les sept exemples, les seize questions externes et la convention de codage sont communs. On connaît exactement 128 réseaux par banque, un par politique. Chaque réseau a subi quatre mises à jour de tous ses poids à partir du même état au sein d’une famille. Les banques 0 et 1 sont les régimes SGD fort et AdamW de SmolLM2 135M Instruct. La banque 2 est Pythia 14M en SGD fort. Les pas diffèrent aussi entre les régimes.

Pour chaque q, noter x(q,e) ses seize marges externes A moins B dans le régime e. Autoriser comme entrée **tout point de l’enveloppe convexe** des x(q,e), avec des poids de mélange propres à q. On peut notamment choisir un régime différent pour chaque historique. Les points intérieurs sont des constructions sur les réponses enregistrées, sans hypothèse sur l’interpolation des paramètres. Les trois extrémités, elles, sont observées.

Un lecteur attribue à une observation x le candidat q de score maximal. Il gagne strictement quand tous les concurrents obtiennent un score inférieur. Le score est affine en x. La question est de savoir comment sa pente dépend de q.

**Résultat.** Pour ces banques et ces seize mesures, le plus petit degré nécessaire des pentes en q est **exactement deux** sur les deux SmolLM2 réunis, et aussi sur les trois banques réunies.

* Au degré un, même 128 constantes complètement libres et une affectation collective sous bijection ne suffisent pas. Une seule composition de réseaux observés suffit à démontrer cet échec, même si le lecteur est ajusté en connaissant cette composition et ses vraies étiquettes.
* Au degré deux, un seul score par ensemble de banques réussit sur toute l’enveloppe, même en décision individuelle. Les constantes peuvent elles aussi être limitées au degré deux. Une liste arbitrairement incomplète ou contenant des répétitions de ces observations reste alors lisible.

Le résultat porte sur cette classe de scores. Une transformation non linéaire de x, une information sur le régime ou des requêtes supplémentaires changent la question. Un lecteur qui sait directement quelle politique correspond à chaque ligne n’est pas le problème considéré.

## 2. Pourquoi les pentes additives échouent

Écrire le score additif sous la forme

    S(q,x) = b(q) + somme sur k de qₖ ⟨wₖ,x⟩.

Une pente commune indépendante de q ne change aucune comparaison. Fixer les cinq signes autres que les positions 0 et 3. Appeler q⁺ la politique avec signes + et − à ces deux positions et q⁻ la politique avec − et +. Pour attribuer correctement leurs deux observations x⁺, x⁻, la somme des deux scores doit dépasser la somme obtenue en échangeant les politiques. Les constantes b, même arbitraires, disparaissent. Il faut donc

    ⟨w₀ − w₃, x⁺ − x⁻⟩ > 0.

Sur une banque seule, les 32 comparaisons de ce type peuvent toutes être orientées. Sur la réunion des deux régimes, [17 différences](opposition.csv) admettent une combinaison à poids entiers strictement positifs dont les seize coordonnées sont toutes nulles. L’addition pondérée des 17 inégalités demanderait 0 > 0. Chacune peut se présenter après le changement d’une seule ligne d’une banque initialement homogène. Pour un lecteur fixé à l’avance, il suffit donc de tester les deux banques et ces changements isolés pour rencontrer au moins une violation. Un mélange uniforme sur les 17 épreuves donne à tout lecteur de cette classe une probabilité d’échec de la stricte séparation d’au moins 1/17, même si le lecteur est lui-même tiré au hasard avant l’épreuve. Il s’agit d’une distribution adversaire construite.

**Le témoin tient dans une seule banque.** Les 17 contextes des cinq signes sont distincts. On peut simultanément placer les observations nécessaires dans une liste en remplaçant seulement 16 réseaux SGD par leurs homologues AdamW, sans modifier un seul des sept choix d’aucune ligne. Au total, 34 lignes sont imposées dont 16 sous AdamW et 18 sous SGD. Il reste 94 lignes libres. Le fichier [unlot.csv](unlot.csv) donne la liste avec toutes les lignes libres sous SGD. Le nombre 16 n’est pas revendiqué minimal. Toute solution de ce problème collectif doit aussi battre chacune des 17 permutations qui échangent deux lignes et laissent les 126 autres intactes.

**Contrôle moins artificiel.** Numéroter les politiques par leurs sept bits, de 0 à 127. Choisir AdamW quand un nombre impair de bits parmi les positions 0, 2 et 5 vaut un. Cette règle entièrement équilibrée est la ligne 74 des parités dans le fichier, car son masque est 37 et la convention de numérotation est deux fois le masque plus le bit d’inversion. Cette seule banque impose la même impossibilité. Parmi 254 parités équilibrées et complémentaires, quatre donnent un conflit, indices 74, 89, 235 et 248. Sur les seules 64 politiques opposant 0 et 3, ces parités représentent 128 affectations distinctes dont deux conflictuelles. Les 256 mélanges binaires tirés avec la graine 212070 ne fournissent aucun conflit par cette épreuve limitée. Un séparateur de ces 32 comparaisons ne garantit pas la victoire sur les autres concurrents.

Sur les 21 paires possibles, seule la paire 0 et 3 produit cette obstruction pour chaque couple de banques de régimes distincts. La réunion des trois en ajoute une autre, 0 et 4. Le test à trois banques autorise tous les régimes de part et d’autre de chaque paire. Les conflits qui réutilisent un même contexte sous plusieurs régimes ne se placent pas automatiquement dans une seule liste.

[Projet et composition](UnLot.md) · [Recherche de certificats](opposition.py) · [Mélanges et parités](unlot.py) · [Vérification](verifier.py)

## 3. Une impossibilité robuste, à une précision quantifiée

Les 17 vecteurs d’un témoin forment un simplexe de dimension 16. Inverser en fractions exactes la matrice dont les colonnes sont ces vecteurs complétés d’un 1. Chaque coordonnée barycentrique au point z prend la forme aᵢ + ⟨bᵢ,z⟩, avec aᵢ positif. Le plus grand cube centré contenu dans le simplexe a pour rayon

    d = minᵢ aᵢ / ‖bᵢ‖₁.

Dans toute direction non nulle w, un vecteur du témoin a donc un produit avec w inférieur ou égal à −d ‖w‖₁. Un changement de chaque marge de moins de d/2 ne peut pas renverser ce constat, car il affecte la différence de deux lignes d’au plus deux fois l’erreur. Quand les 17 paires sont disjointes, on peut translater toutes les différences par le même vecteur en déplaçant leurs deux membres en sens opposés. Atteindre la face la plus proche donne la limite du certificat de stricte intériorité. L’égalité ne donne pas encore un séparateur strict. D’autres témoins peuvent subsister.

Le rayon par marge de la liste à 16 changements est seulement de 4,08 × 10⁻⁸ environ. Sur la parité 74, il atteint **4,75 × 10⁻⁶**. Il serait imprudent d’attribuer ces garanties aux arrondis d’une autre implémentation sans contrôler sa précision. [Inversion rationnelle et face critique](simplexe.py) · [Bornes exactes](simplexe.csv) · [Question de précision](Rayon.md)

## 4. Construction commune de degré deux

Prendre les 28 caractéristiques φ(q) formées des sept signes et des 21 produits distincts de deux signes. Chaque caractéristique reçoit une pente à seize coordonnées et une constante. Le score est

    S(q,x) = somme sur k de φₖ(q) [cₖ + ⟨wₖ,x⟩].

Il y a **476 coefficients** communs aux 128 politiques. Les coefficients publiés sont des entiers avec une échelle commune de 2³². Pour les deux SmolLM2, on peut même remplacer les 21 produits par les cinq expressions (q₀−q₃)qⱼ avec j différent de 0 et de 3. Ce lecteur à 204 coefficients n’établit pas le nombre minimal de termes. Les essais à une interaction supplémentaire n’ont pas abouti. La preuve de degré minimal repose sur l’échec du degré un, sans utiliser ces insuccès numériques.

Le programme cherche les coefficients par minimisation de la somme des carrés des violations de marge après normalisation des mesures. Une [vérification entière sans solveur](verifier.py) évalue chaque inégalité sur les fichiers bruts. Pour une observation de classe q et une classe concurrente h, diviser l’avance du score correct par la norme 1 de la différence des pentes. Le minimum est le premier rayon de bruit indépendant par marge qui permet une égalité. L’avance étant affine, son minimum sur l’enveloppe convexe de chaque classe est atteint sur un sommet. La garantie vaut donc pour tous les mélanges, y compris si deux observations différentes ont la même classe.

| Étalonnage | Coefficients | Comparaisons aux sommets | Premier bruit par marge |
|---|---:|---:|---:|
| SmolLM2, produits complets | 476 | 32 512 | 0,000084331 |
| SmolLM2, cinq contrastes | 204 | 32 512 | 0,000107565 |
| Deux SmolLM2 et Pythia | 476 | 48 768 | 0,000061427 |

Les valeurs sont arrondies. Employer les [fractions exactes](compact.csv) pour les décisions aux limites. Pour les deux SmolLM2 complets, [C211](../transport/Preuve.md) donne une manière de retrouver les correspondances à partir des mesures d’apprentissage de la source, sans étiquettes individuelles. Ici les coefficients sont ajustés sur les identités archivées. Les 384 observations de l’essai à trois banques sont supervisées. Le même décodeur d’étiquettes source n’est pas parfait sur Pythia.

[Coefficients](coefficients.csv) · [Recherche](petit.py) · [Petites familles essayées](recherche.csv) · [Lecteurs plus libres](deux.py) et [résultats](lecture.csv) · [Choix de la complexité](Parcimonie.md)

## 5. La réfutation prédictive

Retirer les mêmes politiques de tous les régimes avant de refaire l’ajustement. Les étiquettes de calibration des politiques restantes sont données. Au test, comparer quatre niveaux d’aide, de la lecture isolée parmi 128 choix à la liste exacte des politiques manquantes avec bijection. En huit plis de seize politiques, si les quatre variantes des choix 0 et 3 sont retirées ensemble à contexte fixé, le modèle quadratique ajusté sur les deux SmolLM2 retrouve isolément 128 sur 128 sous SGD mais seulement **52 sur 128 sous AdamW**. Le lecteur linéaire en retrouve respectivement 85 et 78. Avec la liste exacte et une bijection, le quadratique atteint 128 et 120, le linéaire 128 et 128.

En laissant Pythia entièrement hors de l’ajustement, le quadratique appris sur les deux autres régimes donne **0 sur 128** en lecture individuelle et **1 sur 128** sous bijection. Le succès certifié sur l’enveloppe des points d’étalonnage ne se transporte donc pas à un régime non inclus. Le choix du solveur et des paramètres est exploratoire. Les témoins utilisent les mêmes mesures et le même budget maximal d’itérations par pli.

[Plis et omissions](plis.csv) · [Totaux](transfert.csv) · [Réajustement](transfert.py)

Ce théorème concerne la complexité du **lecteur**. Il ne prouve aucune interaction interne particulière entre gradients d’apprentissage, aucune attribution de source industrielle et aucune disposition psychologique des réseaux.