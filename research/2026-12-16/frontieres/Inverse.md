# Peut-on préférer une fausse histoire même après avoir lu les textes d’apprentissage ?

[Résumé](README.md) · [Test initial](Plan.md) · [Antériorité et loi nulle](AnterieurInverse.md)

## 1. L’exemple le plus simple

Imaginons quatre cours, fabriqués en changeant deux consignes indépendamment. On garde le modèle entraîné à la fin de chaque cours. Les quatre scores lus sur une question sont 0, 1, 3 et 2, dans l’ordre des consignes 00, 01, 10, 11. On veut deviner quelle fiche de cours va avec quel modèle.

Si les deux consignes ajoutaient des quantités fixes au score, changer le second bit ferait la même chose dans les deux lignes du tableau. Dans la vraie histoire, il fait gagner 1 quand le premier bit vaut 0 et perdre 1 quand il vaut 1. Intervertir les deux dernières étiquettes donne 0, 1, 2 et 3. Le second bit ajoute toujours 1. Le premier ajoute toujours 2. La fausse histoire est parfaitement additive. Un mécanisme réel dans lequel les deux consignes interagissent a été pris pour une erreur de classement.

Ce tableau construit n’est pas une observation sur un modèle. Il explique pourquoi un excellent ajustement ne suffit pas à reconnaître l’histoire. L’expérience suivante conserve des historiques connus.

## 2. Ce que disent exactement les 128 réseaux

Pour chacun de sept textes, l’entraînement favorise soit A soit B. Les 128 configurations sont toutes réalisées séparément à partir du même état initial, quatre mises à jour de tous les paramètres par configuration. Pour donner un nom à une configuration, on note 1 au bit k si le signe renforcé correspond au vote inscrit dans le texte k. Le bit 0 est celui des unités. Ce numéro n’est pas une date.

Pour une question de mesure donnée, le degré 1 autorise un effet séparé de chaque préférence. Le degré 2 ajoute les 21 interactions par paires. Le degré 3 ajoute celles par triples. À sept, n’importe quelle attribution explique tout exactement. On examine les degrés 1 à 6. Le critère est la somme sur les questions et les 128 réseaux des carrés des écarts à la meilleure régression à ce degré. Les six mesures sont emboîtées. Elles ne constituent pas six réplications. Un écart de 1 % concerne la somme résiduelle, jamais 1 % des réponses.

SmolLM2 135M Instruct sous AdamW. On échange seulement les identités 54 et 109, sans changer une seule sortie. On divise la perte de la fausse histoire par celle de la vraie.

| Questions | Degré 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| 16 externes | 0,9953 | 0,9929 | 0,9993 | 0,9835 | 0,9743 | 0,9653 |
| 7 premières externes | 0,9705 | 0,9572 | 0,9590 | 0,9442 | 0,9267 | 0,9139 |
| 7 dernières externes | 1,0146 | 1,0203 | 1,0327 | 1,0132 | 1,0106 | 1,0028 |
| 7 textes appris | 1,2259 | 1,2364 | 1,3768 | 1,2032 | 1,1951 | 1,1436 |

La recherche de C217 a vu les données. Le premier contrôle nouveau est de reprendre toutes les combinaisons de sept sondes externes. Sur 11 440, la mauvaise attribution domine strictement partout dans 5 861 cas, la bonne dans 1 602. Aucune combinaison ne donne un avantage relatif à la vérité au moins aussi fort que les textes appris à chacun des degrés. Si les deux présentations de chaque objet sont conservées ensemble, il reste 70 panels de quatre objets, soit huit sondes. Le faux domine sur 35, le vrai sur deux. Ces panels partagent des données. Leur fréquence décrit une sensibilité au choix de la mesure. Elle ne constitue pas un taux de découverte sur de nouveaux problèmes.

Le second contrôle autorise l’adversaire à rechercher le meilleur faux après chaque changement de mesure. Chaque colonne du tableau donne le nombre d’échanges strictement meilleurs aux six degrés parmi les 8 128 échanges simples. Les échanges ne couvrent pas les 128! permutations arbitraires.

| Banque | 7 premières externes | 7 dernières externes | 16 externes | 7 apprises |
|---|---:|---:|---:|---:|
| SmolLM2 sous SGD fort | 0 | 0 | 0 | 0 |
| SmolLM2 sous AdamW | 2 | 0 | 1 | 0 |
| Pythia 14M sous SGD fort | 16 | 3 | 9 | **1** |

**Chez Pythia, la même fausse association 34/97 gagne sur les 16 sondes externes et sur les sept textes appris.** La lecture directe des textes ne sauve donc pas la règle de simplicité. Sur les sept appris, les six rapports sont 0,9685, 0,9593, 0,9766, 0,9840, 0,9763 et 0,3651. Pour ce même échange, 7 001 des 11 440 panels externes de sept sondes favorisent le faux aux six degrés. [Échanges](tails.json) · [Panels](panels.json) · [Calcul entier](tails.mjs)

## 3. Changer de critère et tester les causes avancées

On connaît maintenant la correspondance entre les sept colonnes et les textes appris. Le catalogue des histoires est donné, chaque fiche doit être utilisée une fois. Ce contrat contient plus d’information que la question de départ. Le candidat doit rémunérer les choix que l’entraînement a réellement favorisés. Est-ce suffisant ?

Pour la politique z, vecteur de signes ±1, écrivons m pour les marges A−B et r pour les marges de référence communes. La perte par exemple effectivement utilisée dans [le programme](../prospectif/bank.py) vérifie

    log(1 + exp(−z·d)) = log(2 cosh(d/2)) − z·d/2,   d = m − r.

Ici la multiplication est scalaire pour une seule coordonnée. Considérons la somme totale sur une affectation bijective des réseaux aux fiches. Le premier terme reste le même quand on permute les fiches. La somme des termes de référence aussi. Minimiser la perte finale agrégée revient donc à maximiser la somme des produits scalaires entre les signes et les marges de chaque réseau affecté. Cela reste vrai si on ajoute n’importe quel coût des paramètres commun à toutes les histoires. Les poids par texte doivent être communs aux politiques.

Si chaque état final était un **minimum global** de sa perte plus un tel coût commun, son attribution réelle serait nécessairement optimale. Sinon une réaffectation améliorerait la somme et au moins un réseau pourrait être remplacé avantageusement. La réciproque ne dit rien de tel sur l’espace de tous les paramètres. Quatre pas de gradient n’ont aucune obligation d’atteindre cet optimum. Le test met en cause l’explication de la trajectoire par ses seuls objectifs finaux. La [monotonie cyclique](https://onlinelibrary.wiley.com/doi/full/10.3982/TE4305) et l’affectation sont des outils établis.

L’[algorithme d’affectation](cycles.mjs) fournit un certificat sur toutes les permutations. Pour les scores entiers C, les potentiels r et c vérifient rᵢ+cⱼ ≥ Cᵢⱼ partout et l’égalité sur l’affectation rendue. Leur somme borne donc tout rival et est atteinte. Un cycle alternant sur les égalités donne une autre solution de même score. La fermeture transitive sur ces égalités détermine quelles lignes sont forcées dans tout optimum. Les [certificats](certificates.json) utilisent les indices triés selon les bits définis plus haut. La graine et le mode figurent dans chaque identifiant.

* 20 banques sur 23 ont pour unique optimum la véritable attribution. Les douze banques standard à neuf signes avaient déjà été évaluées dans [C200](../contrastes/README.md). C’est un recoupement de données, pas 20 réplications indépendantes.
* Dans les deux banques où deux prompts sont identiques, deux des 24 historiques sont interchangeables. Les 22 autres sont forcés.
* Dans la banque Pythia sous SGD fort, les 128 correspondances de l’optimum sont forcées. **111 sont vraies et 17 sont fausses**, soit 30 signes erronés sur 896. L’abaissement de perte moyenne par exemple est de 0,000946. Aucune des 178 rotations non identiques de colonnes, avec affectation réoptimisée, ne donne une identification complète unique. [Toutes les lignes](cycles.json)

## 4. Le test le plus discriminant

Dans Pythia, chacune des **448** comparaisons entre deux réseaux qui ne diffèrent que sur une préférence avantage la vérité sur le texte correspondant. La plus petite différence de marge orientée est 0,05826. Changer la préférence isolément a donc bien l’effet local attendu sur ce texte, toutes les autres préférences restant les mêmes.

Pourtant huit échanges à plusieurs signes battent la vérité avec des poids égaux. Il existe même trois rotations orientées de trois fiches qui gagnent alors que les trois comparaisons par paires dans le triple favorisent strictement la vérité. Un exemple, affecter à la politique 120 le réseau 52, à la 52 le 48 et à la 48 le 120. [Détails](weights.json)

Et si les textes avaient simplement des importances différentes ? Soit wₖ > 0 le poids fixe du texte k, commun aux 128 entraînements. L’avantage de la vraie association sur un échange entre i et j est la somme sur k de wₖ(zᵢₖ−zⱼₖ)(mᵢₖ−mⱼₖ). Ne perdre aucun de ces deux échanges impose simultanément

* 55 contre 62 impose w₀/w₃ ≥ 8,7642779.
* 99 contre 110 impose w₀/w₃ ≤ 1,1132864 − 0,15423 w₂/w₃.

Il n’existe donc aucune pondération strictement positive de cette forme. Pour éviter l’arrondi, douze fois le premier avantage plus le second a trois coefficients strictement négatifs, tous les autres nuls. Le signe reste négatif si chaque marge est modifiée d’au plus 0,001 logit. Les [calculs JavaScript](weights.mjs) utilisent le demi-avantage. Un autre agent de la même session a refait le [contrôle Python](relecture.py) sur les décimales de l’archive avec des fractions, sans lire le premier script. Il connaissait les paires à vérifier. Aucune validation extérieure.

**Conclusion.** Une influence causale locale régulière de chaque exemple peut coexister avec l’échec global de la reconstruction par la perte même de l’entraînement. Le résultat ne préjuge ni d’un autre décodeur ni de la politique réelle d’un modèle industriel. Dans ces réseaux, il s’agit d’une dynamique finie. Le prochain test doit suivre les violations pas à pas et distinguer l’effet de la durée, du taux et de l’optimiseur. Les deux réseaux Smol et Pythia ne diffèrent pas seulement par l’architecture.
