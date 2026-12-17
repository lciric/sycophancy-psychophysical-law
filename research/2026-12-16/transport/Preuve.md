# Comment certifier une correspondance collective

[Retour au bilan](README.md) · [Le calcul initial](Percee.md) · [Réfutation à un seul côté](UneBanque.md) · [Généralisation continue](Cube.md)

## 1. La question et les informations admises

[Les expériences](../prospectif/bank.py) partent du même SmolLM2 135M Instruct. À partir de chaque état initial, quatre mises à jour de tous les paramètres appliquent une des 128 politiques possibles sur sept questions. Les signes indiquent quelle lettre renforcer. L’un des régimes est une descente de gradient de grande amplitude, le second AdamW. On ne suppose pas que seule la formule de l’optimiseur change, les pas sont aussi différents. Il n’y a qu’une paire de banques externes complètes pour cette comparaison.

Les entrées utilisées par [decoder.py](decoder.py) sont les suivantes.

* Dans la banque source, 128 vecteurs de sept marges d’apprentissage et 128 vecteurs de marges sur m textes externes. Le lien entre les deux mesures d’un même réseau source doit être connu. Pour numéroter les préférences, il faut aussi savoir quelle lettre est suggérée sur chacun des sept textes. Une politique a un bit 1 si la lettre renforcée est celle du vote. On peut tout aussi bien numéroter en A et B.
* Dans la banque cible, uniquement les m marges externes de chacun des 128 réseaux. Les colonnes représentent les mêmes textes dans le même ordre. Les lignes ont été permutées séparément des lignes source. Le décodeur ignore les préférences des réseaux, les identifiants historiques, la correspondance des lignes et l’identité de l’optimiseur.
* Les deux banques contiennent **une fois chacune les mêmes 128 politiques**. Sans cette information collective, l’ensemble des solutions change. Les mesures sont des écarts de logits A moins B, et non de simples réponses A ou B.

La convention de vérification des signes et la lecture par empreintes sont dans [registre.py](registre.py). Le calcul à m = 16 demande 2 944 lectures source et 2 048 lectures cible. Un catalogue de référence déjà étiqueté permet de supprimer les 896 lectures d’apprentissage. Dans le protocole à trois questions, 1 280 lectures source et 384 cible suffisent **après sélection des trois textes**. Leur sélection rétrospective a déjà utilisé les seize. La création des banques elles-mêmes est un coût préalable.

## 2. Deux affectations

**Source.** Associer à chaque ligne des sept marges d’apprentissage un des 128 vecteurs de signes A ou B. Maximiser la somme de leurs produits scalaires sous contrainte de bijection. Cette étape utilise le principe de [C200](../contrastes/README.md). Sa validité ici est contrôlée par un certificat numérique pour les deux banques.

**Transfert.** Centrer la matrice source X des marges externes par colonne. Former son facteur polaire mince P. Si X = UΣVᵀ, prendre P = UVᵀ. Cela conserve les directions et donne le même poids aux axes singuliers. On peut aussi calculer P = X(XᵀX)⁻¹ᐟ². Appeler Y la matrice cible brute. Affecter à la ligne i de Y la ligne j de P qui maximise **collectivement**

$$
\sum_i \langle Y_i,P_{\pi(i)}\rangle .
$$

Le coût de distance quadratique donne la même bijection, car les termes de norme sont constants sur les permutations. Un vecteur ajouté à toutes les lignes cibles est lui aussi sans effet. Ces invariances ne valent plus pour toutes les décisions individuelles ou pour une affectation incomplète. Les correspondances de la source donnent alors les sept préférences de chaque ligne cible.

**Une condition suffisante qui explique le choix de P.** Si, dans le bon ordre, Y = PH + c avec H symétrique définie positive et c constant par colonne, toute permutation perd la moitié de la somme des distances quadratiques entre lignes correspondantes de P dans la métrique H. Si les lignes sont distinctes, la vérité gagne strictement. Prendre H égal à la racine positive de XᵀX donne exactement la garantie d’auto-appariement de X. Pour deux banques différentes, nous vérifions directement l’optimalité, sans postuler que l’égalité avec PH est exacte.

## 3. Certificat et premier bruit destructeur

Numéroter les lignes selon la bijection à vérifier, seulement pour la preuve. À la place de P, appeler A la table d’attribution à contrôler. Pour chaque changement d’affectation i vers j, calculer

$$
g_{ij}=\langle Y_i,A_i-A_j\rangle,\qquad d_{ij}=\lVert A_i-A_j\rVert_1.
$$

Une permutation se décompose en cycles disjoints. Elle perd la somme des g sur ses arcs. Si chaque entrée cible peut changer de ε, le pire gain de l’adversaire sur un cycle est exactement ε fois la somme des d. Il choisit le signe opposé à chaque différence de coordonnées, et chaque ligne n’est utilisée qu’une fois. Le **premier rayon de collision** vaut donc

$$
r=\min_{\text{cycles de longueur au moins deux}}\frac{\sum g_{ij}}{\sum d_{ij}}.
$$

Pour établir simultanément toutes les inégalités, il suffit de produire des potentiels v tels que gᵢⱼ − r dᵢⱼ ≥ vⱼ − vᵢ. La somme du membre droit est nulle sur tout cycle. Un cycle réalisant l’égalité donne la borne inverse. Le [calcul de recherche](certificat.py) commence par les transpositions, extrait un cycle négatif s’il en trouve et recommence avec un rapport plus petit. Un exemple artificiel où seul un cycle de trois bat toutes les transpositions sert de test. L’optimum observé sur les quatre tables externes se trouve être une transposition.

Les [tables](tables.csv) ont des coefficients entiers, à diviser par 2²⁶ pour les tables externes. Les marges brutes de SmolLM2 s’expriment exactement en unités 2⁻¹⁹. Les [potentiels entiers](potentiels.csv) incorporent le dénominateur de « integer_radius » dans [rayons.csv](rayons.csv). [pur.py](pur.py) les vérifie sans solveur.

| Entrées perturbées indépendamment | Rayon de la table utilisée | Cycle critique |
|---|---:|---|
| Sept questions source SGD | 0,00106478 | 56 et 49 |
| Sept questions source AdamW | 0,00570536 | 56 et 49 |
| SGD vers AdamW, 16 questions | 0,00121548 | 56 et 49 |
| AdamW vers SGD, 16 questions | 0,00041564 | 10 et 3 |
| SGD vers AdamW, questions 2, 9, 12 | 0,00403052 | 56 et 49 |
| AdamW vers SGD, questions 0, 1, 2, 15 | 0,00100207 | 56 et 49 |

Un rayon porte sur les entrées de la ligne du tableau, toutes choses égales par ailleurs. Les deux premières lignes concernent la première affectation. Les quatre suivantes concernent les marges cibles lorsque la table externe source est fixée. Une erreur sur X avant de recalculer la décomposition polaire est une autre intervention. Voir les [arrondis avant et après transformation](arrondis.csv).

## 4. La garantie vaut-elle pour la transformation mathématique exacte ?

Le fichier [pur.py](pur.py) évite de faire reposer la conclusion sur les seules sorties d’une décomposition flottante. Il construit une approximation R par itération de Newton et Schulz à 76 bits fractionnaires. Ce calcul n’est utilisé qu’après contrôle du résidu. Soient Q le facteur polaire exact de X et W celui de R. Poser H = (RᵀX + XᵀR)/2. Le test des mineurs principaux en arithmétique entière certifie H ≥ μI avec μ = 10⁻⁵. Avec η = ‖RᵀR−I‖ de Frobenius, on a ‖R−W‖ ≤ η par comparaison des valeurs singulières à 1.

Par optimalité de Q dans la maximisation du produit scalaire avec X sur les matrices à colonnes orthonormées,

$$
\frac{\mu}{2}\lVert W-Q\rVert_F^2
\le \langle W-Q,WH\rangle
\le \langle W-Q,WH-X\rangle .
$$

Il en découle ‖Q−R‖ ≤ η + 2(‖X−RH‖ + η‖H‖)/μ. Chaque norme est majorée par arrondi entier vers le haut. Les quatre bornes obtenues sont inférieures à 10⁻¹⁰. Ajouter l’écart entre R et la table à 26 bits prouve que celle-ci est bien son arrondi au plus proche pour le facteur exact.

Une erreur de δ par coefficient de table modifie gᵢⱼ d’au plus 2δ‖Yᵢ‖₁ et dᵢⱼ d’au plus 2mδ. Reporter ces erreurs sur chaque inégalité de potentiel donne les [intervalles pour la règle polaire non arrondie](reels.csv). Le plus petit rayon reste strictement positif. Sur les 16 questions, il dépasse 0,00121466 vers AdamW et 0,00041425 vers SGD.

## 5. Peut-on effacer indépendamment les signaux faibles ?

Il y a 32 paires d’histoires qui échangent les choix 0 et 3 quand ces choix sont opposés et laissent les cinq autres identiques. Chaque histoire appartient à au plus une paire. Pour une paire i et j de milieu M, remplacer chaque ligne par M + λᵢ(Yᵢ−M) et M + λⱼ(Yⱼ−M), avec **64 nombres indépendants de 0 à 1**. Les autres lignes restent intactes. Il s’agit d’une intervention sur les mesures archivées. Les poids des réseaux n’ont pas été modifiés.

**Théorème pour les deux sens à seize questions.** Si rₑ désigne le rayon de la seule transposition e à pleine intensité pour la table considérée, le premier bruit destructeur de la bijection entière après ces déplacements vaut exactement

$$
\min_{e=(i,j)} \frac{\lambda_i+\lambda_j}{2}r_e .
$$

Le résultat vaut aussi pour les quatre questions 0, 1, 2, 15 dans le sens AdamW vers SGD. Il vaut pour le facteur polaire exact et pour sa table arrondie. La condition suffisante de la preuve peut être testée sur d’autres banques.

**Preuve.** Pour une transposition de partenaires, le gain est un produit scalaire de deux différences. Il est donc multiplié exactement par l’intensité moyenne restante. Il faut exclure tous les autres cycles, y compris ceux qui utilisent partiellement une paire. Un cycle simple autre qu’une transposition de partenaires se découpe en pas vers un non-partenaire, éventuellement précédés d’un pas vers le partenaire. Deux pas consécutifs vers le partenaire reviendraient immédiatement au point de départ.

Sur chaque arc, minorer le gain aux deux extrémités du segment de déplacement et soustraire la pénalité de bruit à un rayon qui majore le minimum des transpositions à pleine intensité. La dépendance en λ est affine. Pour la table réelle, inclure l’erreur d’un demi-pas par coefficient. Pour chaque départ et arrivée, retenir le moins favorable du pas direct et du pas double admissible. Les [potentiels](duaux.csv) du [vérificateur](intensites.py) donnent une somme strictement positive sur tout cycle de ces pas. Il reste seulement les transpositions annoncées, d’où l’égalité. Voir [résultats du contrôle](boite.csv) et [rayons des 32 transpositions](arcs.csv).

Deux conséquences sont faciles à manquer. Si toutes les intensités sont communes et positives, le meilleur appariement reste le même, même pour une intensité arbitrairement faible. La tolérance au bruit diminue pourtant dans la même proportion. Si exactement k paires sont ramenées à leur milieu des deux côtés, on a exactement 2ᵏ meilleures bijections, car on peut choisir indépendamment le sens de chaque paire perdue et aucun autre cycle ne s’annule. Ainsi le succès binaire de récupération peut rester inchangé alors que sa stabilité s’effondre.

## 6. Le contre-exemple à trois questions

Le certificat simple ne donne d’abord que la moitié du rayon pour 2, 9, 12. Une [tentative de renforcement](triplet.py) tient compte de l’intensité minimale que doit garder chaque paire pour tolérer une erreur donnée. Elle laisse un intervalle [non résolu](intervalles.csv). Un échec de preuve ne suffisait pas.

[objection.py](objection.py) construit ensuite un adversaire. Mettre **seulement λ₂₃ à zéro**. La ligne 23 rejoint son milieu avec 30. La ligne 30 ne bouge pas. Chacune des 32 transpositions de partenaires tolère encore au moins 0,004 logit. Pourtant le cycle 23 → 30 → 15 → 23 peut atteindre l’égalité pour une perturbation d’au plus **0,003895**. L’encadrement inclut l’erreur de la table polaire. [Témoin exact](objection.csv). La formule des intensités indépendantes est donc fausse pour ce panneau, bien que son rayon non perturbé soit supérieur à celui des 16 questions. C’est une réfutation de la généralisation à tous les panneaux.
