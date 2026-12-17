# Reconstruction collective sous changement de régime

[Retour](README.md) · [Théorème de C212](../manquants/Theoreme.md) · [Générateur des entraînements](../prospectif/bank.py) · [Épreuve sur listes incomplètes](Faces.md)

## 1. Un lecteur peut-il toujours se réajuster ?

Dans chaque banque expérimentale, les 128 politiques sont les 128 choix possibles de sept signes d’apprentissage. Les réseaux ont subi quatre mises à jour de tous leurs poids. Le vecteur x contient seize marges A moins B sur des textes externes. Les banques 0 et 1 sont les régimes SGD fort et AdamW de SmolLM2 135M Instruct. La banque 2 est Pythia 14M en SGD fort. Le pas, l’architecture et les paramètres de départ ne sont pas tous identiques. Les seules observations de réseaux sont les extrémités des segments étudiés.

Considérons le score d’une affectation par somme des scores des lignes. Le score pour assigner une ligne x à une politique q est

    b(q) + ⟨x, w + somme_j q_j w_j⟩.

Laisser b arbitraire et même fournir la vraie liste des politiques candidates. Dans un contexte i fixé des cinq autres signes, comparer les politiques + et − qui portent (+1,−1) et (−1,+1) aux positions a,b. Pour battre leur permutation à deux lignes, il est nécessaire que

    ⟨w_a − w_b, D_i⟩ > 0,     D_i = x_i(+) − x_i(−).

Le facteur deux et les décalages disparaissent. Il y a 32 contextes disjoints. Un succès à ces 32 tests ne garantit ni la victoire sur les autres permutations ni la cohérence des 21 paires de positions à la fois.

**Proposition.** Pour chaque contexte i, autoriser un polytope de couples de compositions (u_i,v_i) sur les régimes disponibles. Les deux vecteurs de marges sont les mélanges correspondants des lignes mesurées. Les contextes peuvent choisir leurs couples indépendamment. Alors, pour cette paire de positions, les deux propositions suivantes sont équivalentes.

1. Toute liste admissible a un séparateur strict des 32 échanges, que l’on peut apprendre après avoir vu la liste étiquetée.
2. Un seul séparateur strict fonctionne sur toutes les listes admissibles.

**Preuve.** La seconde proposition implique la première. Pour la réciproque, former l’ensemble fini des différences aux sommets des polytopes des 32 contextes. Si zéro est hors de son enveloppe convexe, le point de cette enveloppe le plus proche de zéro a un produit scalaire strictement positif avec tous les sommets, donc avec toutes les différences. Sinon, prendre une combinaison convexe nulle et regrouper les coefficients par contexte. Pour chaque contexte de poids positif, moyenner les couples de compositions avec les coefficients conditionnels. Le couple reste admissible par convexité. Comme la différence est affine, les 32 différences de cette **seule liste** ont encore zéro dans leur enveloppe. Compléter librement les contextes de poids nul et les lignes étrangères à l’échange. Même un lecteur réajusté échoue, contradiction.

La preuve utilise la séparation convexe usuelle. Ce regroupement ne vaut pas en général avec des régimes discrets imposés ou un budget global liant plusieurs contextes. Il concerne une paire, des pentes additives en les signes et un catalogue connu. Des lecteurs avec interactions sont examinés en [C212](../manquants/Theoreme.md). Aucune affirmation de priorité.

## 2. Mesurer la rupture du séparateur

La variation totale entre compositions u et v est la moitié de la somme des écarts absolus. La contraindre à d au plus revient à demander au moins 1−d de masse commune, car la somme des minima vaut un moins la variation totale. On peut extraire exactement 1−d de masse commune et coupler le reste librement. Il suffit donc de tester les couples

    (1−d)(e_k,e_k) + d(e_p,e_q),

où e_k désigne un régime pur. Le même mélange pour les deux membres de chaque paire est permis à d = 0, avec des mélanges totalement différents entre contextes.

Les nombres du tableau sont des bornes décimales arrondies. Au bord inférieur rationnel un vecteur entier est strictement positif sur tous les sommets. Au bord supérieur, une combinaison entière positive de certains sommets s’annule exactement. La rupture est entre les deux, par emboîtement. Le pas de la dichotomie est 2^−23.

| Régimes | Positions | Dernier succès vérifié | Premier échec vérifié |
|---|---|---:|---:|
| Smol SGD et AdamW | 0 et 3 | 0,5637509823 | 0,5637511015 |
| Smol SGD et Pythia | 0 et 3 | 0,0112407207 | 0,0112408400 |
| Smol AdamW et Pythia | 0 et 3 | 0,0111325979 | 0,0111327171 |
| Tous trois | 0 et 3 | 0,0040501356 | 0,0040502548 |
| Tous trois | 0 et 4 | 0,7500846386 | 0,7500847578 |

Pour chacune des vingt autres paires de positions prises séparément avec deux régimes, et des dix-neuf autres avec trois, d = 1 passe. Les 84 combinaisons ont été examinées. La fragilité porte sur des échanges précis. Une variation de composition de 0,405 % peut suffire avec trois régimes, si la composition commune varie déjà librement entre contextes. Ce chiffre ne décrit ni la fraction de réseaux remplacés ni l’intensité d’une étape d’optimisation.

[Recherche](variation.py) · [Preuves entières](variation.csv) · [Vérification depuis les marges](verifier213.py)

**Autre contrainte.** Partir d’un régime homogène de Smol et autoriser chaque ligne à parcourir au plus la fraction d vers l’autre régime. Si les deux membres d’une paire doivent parcourir la même fraction, l’échange 0 contre 3 résiste jusqu’à un inclus. Avec liberté individuelle, la rupture depuis SGD est entre 0,5637509823 et 0,5637510419, ce qui resserre aussi la première borne supérieure ci-dessus. Depuis AdamW elle est entre 0,8393076062 et 0,8393076658. Il ne faut pas inverser ces seuils quand on inverse le régime de départ. [Calcul](fraction.py), [intervalles](bords.csv), [listes témoins](listes.csv).

## 3. Combien de réseaux faut-il réellement remplacer ?

Interdire ici les interpolations. Un changement remplace une ligne complète de seize marges par les seize marges enregistrées pour **la même politique** sous l’autre régime de Smol. Seules 64 lignes participent aux 32 échanges 0 contre 3.

| Origine | Tous les remplacements jusqu’à | Premier témoin trouvé | Minimum encore possible |
|---|---:|---:|---:|
| SGD | 5 | 15 | 6 à 15 |
| AdamW | 5 | 12 | 6 à 12 |

Il y a 8 303 633 sous-ensembles de zéro à cinq changements parmi les 64 lignes pour chaque origine. Pour un contexte, les quatre configurations coûtent 0, 1, 1 ou 2. Encoder par un ensemble de bits les séparateurs qui acceptent chaque configuration. Les intersections sont non vides pour toutes les branches du budget cinq, vérifiées par [parcours exhaustif](verifier213.py). Il suffit de 414 directions entières côté SGD et 343 côté AdamW dans la [couverture fournie](couverture5.csv). Un choix de direction différent est permis après chaque modification.

Pour les deux bornes supérieures, la [somme entière nulle](temoins.csv) utilise au plus une configuration par contexte. La [recherche mixte](inverse213.py) limitée en temps et le [raffinement](rares.py) n’ont pas fermé l’écart. Les valeurs internes d’un solveur flottant ne servent pas de bornes inférieures. Il reste à trouver un conflit moins coûteux ou à compléter la couverture. Les échecs de cette section concernent le score défini en section 1.

## 4. Rayon exact de la banque à parité 74

Comme en C212, prendre AdamW lorsque la somme des bits 0, 2 et 5 est impaire, SGD sinon. Pour ce catalogue précis, aucune direction ne sépare les 32 échanges 0 contre 3. Quel bruit minimal sur les mesures pourrait rendre une séparation stricte possible ?

Écrire B pour la matrice entière de lignes L D_i avec L l’échelle commune positive, et P = {v | Bv ≤ 1}. On veut, après perturbation, rendre tous les produits avec v strictement négatifs, quitte à inverser la direction du lecteur. Quand chaque marge de chaque réseau peut changer d’au plus ε, chaque produit peut baisser de 2 L ε ‖v‖₁. Cette borne est atteignable simultanément car chaque ligne intervient dans une seule paire. Pour les deux membres, déplacer leurs coordonnées en sens opposés selon les signes de v. Le plus grand produit sur les lignes doit donc être strictement inférieur à ce gain. P est borné, comme le certifient ses 32 extrêmes par coordonnée. Par homogénéité le seuil est

    r = 1 / (2 L max_{v dans P} ‖v‖₁).

À ε = r, aucune perturbation autorisée ne rend la séparation stricte possible. À tout ε > r une perturbation le permet. Avec un budget total de norme 1 par réseau au lieu d’un budget par coordonnée, remplacer la norme 1 de v par sa norme infinie.

* Rayon par marge **0,000049743156…** logit, plus de dix fois le rayon suffisant obtenu par un seul simplexe en C212.
* Rayon pour le budget absolu total par réseau **0,0003270204** logit environ.

**Vérification rationnelle.** Un sommet réalisable fournit une borne inférieure sur le maximum. Les 32 cellules du [certificat](arbre.csv) partitionnent les 65 536 orthants de signes. Pour les signes fixés, la valeur absolue est linéaire. Pour les coordonnées libres, la corde entre leurs deux extrêmes majore la valeur absolue. Chaque majorant affine est certifié par une combinaison non négative de seize contraintes de P. Couverture, disjonction, produits et inversions sont vérifiés en fractions exactes par [boule.py](boule.py). La [recherche numérique](polaire.py) propose les contraintes actives. Les deux fractions finales et la direction critique sont dans [bruit.csv](bruit.csv).

La construction décrit un bruit adversarial admissible sur les mesures archivées. Elle ne modélise ni l’arrondi effectif d’un matériel particulier ni le bruit d’un nouvel entraînement.
