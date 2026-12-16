# Un quart de lignes remplacées, ou la moitié des lignes manquantes

Proposition mathématique de C198. Aucun droit de priorité n’est revendiqué. La démonstration porte sur un modèle affine exact avec catalogue fourni. L’extension à des réseaux effectivement ajustés est une question distincte.

## Question précise

Un catalogue nominal C contient n vecteurs binaires distincts de dimension p. Chaque vecteur spécifie les p préférences utilisées pour produire un réseau. La véritable liste observée S a m = n − s lignes distinctes. Au plus t de ses lignes sont extérieures à C. C’est exactement la famille obtenue en supprimant s lignes puis en remplaçant au plus t autres lignes par des vecteurs binaires arbitraires. Ni les indices supprimés, ni les anciens indices d’éventuels remplacements ne sont fournis.

Pour chaque x dans S on lit une valeur réelle

    z(x) = b₀ + b₁x₁ + … + bₚxₚ.

On reçoit les m valeurs mélangées. Le même b inconnu sert pour toutes les lignes. Le codage des bits en 0 et 1 ou en −1 et +1 est interchangeable après changement de b. **Le problème est de retrouver le vecteur x attaché à chaque valeur reçue.** On n’exige ni de deviner le vecteur d’origine d’une ligne remplacée, ni de reconstruire les valeurs jamais reçues.

Un catalogue garantit l’identification si, pour toute liste S admissible, celle-ci est de rang affine p et, pour presque tout b, une seule affectation de vecteurs admissibles explique les valeurs, même en autorisant des coefficients concurrents différents. « Presque tout » exclut une union finie de sous-espaces propres pour la dimension considérée. La condition de rang fait partie de la définition.

## Théorème

* **Obstruction finie.** Pour p ≥ 2, aucune liste nominale de n lignes ne garantit l’identification dès que **2t + s ≥ ⌊n/2⌋**. En particulier, sans suppression, une attaque existe avec au plus ⌈⌊n/2⌋/2⌉ remplacements.
* **Réciproque asymptotique.** Pour chaque δ entre 0 et 1/2, il existe une constante Cδ telle que, pour p assez grand et n = ⌈Cδ p⌉, il existe un catalogue garantissant l’identification simultanément pour tous les s et t entiers tels que **2t + s ≤ (1/2 − δ)n**. Un tirage uniforme de n points indépendants du cube convient avec une probabilité tendant vers un.
* Ainsi, au sens de ce problème de conception optimale de catalogues, le seuil asymptotique des remplacements seuls est **1/4**. Pour les suppressions seules il est **1/2**, sous l’exigence de rang. On peut approcher la frontière avec une taille linéaire en p pour tout écart fixé. La démonstration n’affirme rien sur la difficulté algorithmique de l’attribution optimale ni sur sa précision avec des mesures arrondies.

## 1. Pourquoi une seule lecture peut suffire

Pour une liste ordonnée de candidats S, soit X sa matrice augmentée d’une colonne de uns, et V son espace de colonnes. Si deux matrices X et Y de même rang p+1 ont le même espace, alors Y = X A pour une matrice inversible A. La première colonne de A est imposée par la constante. Les lignes sont donc reliées par une même bijection affine de l’espace ambiant. La réciproque est immédiate.

Si les deux espaces diffèrent, leur intersection est stricte dans V, et les coefficients pour lesquels le premier donne un vecteur de cette intersection forment un sous-espace propre. Il n’y a qu’un nombre fini de listes binaires ordonnées, y compris toutes les permutations. Hors de l’union des exceptions, une ambiguïté ne peut venir que d’une transformation affine inversible **non identique** qui envoie une liste admissible sur une autre, éventuellement sur elle-même en permutant les lignes. En sens inverse, une telle transformation permet de réécrire tous les coefficients et donne deux affectations. C’est la version à liste incertaine du [critère de C196](../anonyme/Preuve.md).

## 2. Attaque qui vaut pour tout catalogue

Échanger les deux premières coordonnées, en complémentant les deux après l’échange si nécessaire. L’une de ces involutions f fixe les lignes dont les deux bits sont égaux, l’autre celles dont les bits diffèrent. On en choisit une qui fixe au moins la moitié des n lignes. Les lignes restantes forment des paires déjà complètes et h lignes isolées dont le partenaire manque. Ainsi h ≤ ⌊n/2⌋.

Si s < h, supprimer s lignes isolées. Pour chaque couple d’isolées restantes, en garder une et remplacer l’autre par le partenaire de celle gardée. Si une isolée subsiste, remplacer une ligne fixe par le partenaire manquant de cette isolée. Le nombre de remplacements est ⌈(h−s)/2⌉. Il y a au moins une ligne fixe disponible. L’ensemble obtenu est stable par f et contient une paire déplacée. L’attribution est ambiguë même avec des lectures affines supplémentaires en nombre arbitraire, si leurs coefficients restent inconnus.

Si s ≥ h, supprimer toutes les isolées. Parmi les lignes fixes et les paires, garder m lignes en prenant le plus possible de paires entières puis des fixes. C’est possible car il y a au moins une ligne fixe et m ≤ n−h. Si une paire est gardée, f déplace deux lignes. Sinon toutes les lignes choisies sont dans l’hyperplan fixe et l’exigence de rang échoue. Ceci explique précisément l’usage de cette exigence dans le volet suppressions. Si m < p+1, la condition de rang échouait déjà.

L’attaque est donc possible dès que 2t+s ≥ h, ce qui donne l’obstruction annoncée. [quart.py](quart.py) traite les substitutions seules. [effacer.py](effacer.py) vérifie la construction mixte sur les petits cubes et en fournit des exemples directs sur les sept choix de la campagne.

## 3. Ce que doit empêcher un bon catalogue

Pour une bijection affine non identique f de l’espace ambiant, compter les lignes x de C pour lesquelles f(x) est encore dans C. Si f envoie S sur S′ avec les mêmes budgets, parmi les m lignes de S, au plus t sont hors de C et au plus t ont une image hors de C. Il y aurait donc au moins m−2t correspondances dans C. Il suffit que toutes les transformations non identiques aient strictement moins de m−2t correspondances, et que tout ensemble admissible engendre l’espace affine.

Le défi apparent est de contrôler une infinité de transformations. On sépare les correspondances fixes et les correspondances déplacées. Une transformation non identique a ses points fixes dans un sous-espace affine propre, éventuellement vide. Et parmi L correspondances déplacées, on peut extraire au moins ⌈L/3⌉ paires disjointes. En effet, dans le graphe orienté de l’application, chaque sommet a au plus un entrant et un sortant. Garder une arête et supprimer celles qui touchent ses extrémités en enlève au plus trois, y compris l’arête gardée. L’argument couvre les cycles de longueur deux.

## 4. Borne finie vérifiable

Tirer n vecteurs indépendants uniformes du cube de cardinal N = 2ᵖ. Choisir un entier h dans ((n+p)/2, n), avec h ≤ m−2t. Ici h est un seuil de concentration, sans rapport avec le nombre d’isolées dans l’attaque. Poser

    a = h − p,    b = n − h,    k = ⌈(m − 2t − h + 1)/3⌉.

Trois événements empêchent le certificat. Leur probabilité totale est majorée par la somme suivante.

    B₁ = n(n−1)/(2N)
    B₂ = binom(n,p) (a+b)^(a+b) / (2^(a+b) a^a b^b)
    B₃ = n^(2k) · 2^(−p max(0,k−p−1))

**Doublons.** La somme des probabilités d’égalité pour chaque paire donne B₁.

**Sous-espace trop chargé.** Tout sous-espace affine propre contient au plus la moitié du cube. Dans une équation affine non triviale qui s’y annule, fixer toutes les coordonnées sauf une de coefficient non nul laisse au plus un bit possible. Si h observations sont dans un même sous-espace propre, on peut en choisir p dont l’enveloppe affine contient les h, en complétant une base affine par des observations du même ensemble si nécessaire. Pour un choix fixé des p indices, conditionner sur leurs valeurs. Les autres tirages ont indépendamment une probabilité au plus 1/2 de tomber dans cette enveloppe. Si X compte ces succès, alors pour x > 1

    Pr(X ≥ a) ≤ E[x^X]/x^a ≤ ((1+x)/2)^(a+b) / x^a.

Prendre x = a/b et sommer sur les choix des p indices donne B₂. Hors de cet événement, tout S considéré a le rang requis car il comporte au moins m−t ≥ h points de C.

**Trop de correspondances non fixes.** Pour chaque choix ordonné de k paires d’indices tous distincts, conditionner sur les k vecteurs de départ. Leurs images désignées sont encore indépendantes et uniformes. Les valeurs d’une application affine sur au plus p+1 départs formant une base de leur enveloppe imposent les autres images. On choisit cette base uniquement à partir des départs. Chaque image imposée a probabilité au plus 2⁻ᵖ de coïncider, même si on permet une application non inversible. Il y a au plus n^(2k) choix de paires, d’où B₃. En l’absence des trois événements, une bijection affine non identique réunissant m−2t correspondances aurait au plus h−1 fixes et donc au moins k paires déplacées disjointes, contradiction.

**Si B₁+B₂+B₃ < 1, un bon catalogue existe.** [Le calcul entier](quart.py) utilise la condition suffisante plus restrictive que chaque terme soit strictement sous 1/3. Les logarithmes du [tableau](borne.csv) sont fournis pour la lecture. À p = 64 et n = 16 384, le certificat permet t = 2 048 substitutions sans suppression, ou toute combinaison avec 2t+s ≤ 4 096. Il ne construit pas à lui seul un tel catalogue. À p = 7 et n = 24 ou 36, cette borne probabiliste est muette.

## 5. Passage à la limite

Supposer 2t+s ≤ (1/2−δ)n. Pour rendre l’argument simultané, utiliser le plus grand budget entier possible dans cette inégalité. Prendre h = ⌈(1/2+δ/2)n⌉. On a k ≥ δn/6. Avec n = ⌈Cδ p⌉, choisir Cδ assez grand pour avoir k ≥ 2(p+1) et a/(a+b) ≥ 1/2 + δ/4. Alors B₁ tend vers zéro et le logarithme de B₃ est au plus 2k log n − pk(log 2)/2, qui tend vers moins l’infini.

Pour B₂, écrire q = a/(a+b). Le logarithme du facteur suivant le coefficient binomial vaut −(n−p)D(q), avec D(q) = q log(2q) + (1−q) log(2−2q). Cette fonction vaut zéro en 1/2 et croît strictement ensuite. Elle est donc minorée ici par une constante positive dépendant de δ. Comme binom(n,p) ≤ (en/p)^p, il suffit d’augmenter Cδ pour que (Cδ−1)D(1/2+δ/4) dépasse log(e Cδ). L’inégalité binomiale découle par exemple de la comparaison du terme de degré p dans (1+p/n)^n avec exp(p). Le choix de Cδ étant fixe, B₂ tend vers zéro. Le même événement contrôle tous les budgets moindres. Cela termine la preuve.
