# Reconstruction de la moitié d’un catalogue dont un signe est fixé

[Retour](README.md) · [Données](../prospectif/bank.py) · [Échec antérieur](../manquants/Absences.md) · [Codage et étalonnage](../transport/polar.py)

## 1. Quel supplément d’information répare l’échec ?

On connaît une banque source de 128 réseaux. La banque cible ne montre que les 64 politiques portant un même signe sur l’une des sept questions. Il y a quatorze faces possibles, numérotées deux fois la position du signe plus le bit fixé. Le lecteur connaît cette structure de sélection. Il ignore la position et la valeur du signe fixé, ainsi que l’ordre des lignes. Les clés d’évaluation servent à assembler chaque tableau amputé et à le noter. Chaque réseau intervient dans sept tableaux, les dénominateurs qui suivent se recouvrent.

Sur des mesures exactement affines en les signes, deux faces opposées pour un même axe se déduiraient l’une de l’autre par translation. Une fois centrées, elles pourraient être identiques. Une observation supplémentaire devient donc pertinente, la réponse du réseau **avant** les quatre mises à jour.

Pour chaque face de la source, soustraire la mesure initiale à toutes les lignes. Faire la même chose dans la cible avec sa propre mesure initiale. Diviser chaque tableau par sa norme de Frobenius. Minimiser la distance quadratique par affectation de ses 64 lignes. On retient la face de plus petit coût, puis on attribue les politiques par produit scalaire avec le facteur polaire de la face source centrée. Cette seconde affectation est distincte du calcul du coût. Le lecteur a seize marges par réseau, plus les seize du point initial de chaque banque. La source est étalonnée une fois par affectation des sept marges d’apprentissage orientées par le vote sur le catalogue complet.

**Résultat exploratoire.** Entre régimes de Smol, avec seize questions externes, 12 puis 9 listes sur 14 sont exactement résolues dans les sens SGD vers AdamW puis AdamW vers SGD. En remplaçant les deux dernières questions externes par les questions d’apprentissage 0 et 3 identifiées comme difficiles auparavant, on obtient 12 puis 12. Après centrage seul, 9 puis 3. Donner gratuitement la bonne face permet 14 puis 14 avec les deux requêtes. [Comparaison](bilan_faces.csv) et [méthode](face.py).

Les résultats à seize questions externes et à quatorze externes plus deux connues n’ont pas le même contenu informationnel. Le nombre de mesures par cible est maintenu mais il faut connaître deux textes d’apprentissage, la convention de vote et l’origine. L’accès au point initial et l’étalonnage source sont des coûts supplémentaires par rapport à une banque seule.

## 2. Le contraste entre deux questions permet de retrouver le signe manquant

Avec ces deux requêtes, les mêmes deux faces échouent dans chaque sens, 1 est lue comme 7 et 6 comme 0. Le signe commun a la bonne valeur, l’axe 0 ou 3 est échangé. La [correction](FaceFaible.md) a été conçue après examen de ces erreurs.

Lorsque le lecteur propose l’une des deux positions, refaire l’affectation en supposant l’autre position et le même signe. Les deux hypothèses prédisent pour Smol le même groupe de 32 lignes où les deux signes diffèrent. On calcule sur ce groupe la moyenne de

    d = variation de marge orientée par le vote sur la question 0
      − variation de marge orientée par le vote sur la question 3.

Une moyenne positive indique le profil (+,−), une moyenne négative le profil (−,+). Retenir la face compatible avec ce profil et le signe fixé proposé. Tous les autres signes ont moyenne nulle dans ce groupe lorsque la partition est correcte.

**Justification limitée.** Dans un modèle linéaire de variation des marges orientées z = Kq, K symétrique positive, la moyenne projetée est ±(e₀−e₃)ᵀK(e₀−e₃). La règle exige une énergie strictement positive sur cette direction. Un déplacement indépendant des signes, une projection nulle ou une erreur du groupe peut l’invalider. Les réseaux effectivement entraînés ne satisfont pas par hypothèse ce modèle. Dans le code la correction s’applique aussi hors Smol si la partition estimée ne concorde pas, sans garantie.

| Régime cible Smol | Moyenne (+,−) | Moyenne (−,+) | Signes individuels conformes |
|---|---:|---:|---:|
| AdamW | +0,017708 | −0,027316 | 29 et 31 sur 32 |
| SGD | +0,002110 | −0,002713 | 28 et 28 sur 32 |

Le signe de la moyenne survit aux dix demi-groupes obtenus en fixant l’un des cinq autres facteurs. Le plus petit écart orienté est 0,0006006956. À groupe fixé, un biais sur la différence d’origine de 0,002111 dans le sens défavorable suffit à tromper le groupe positif du SGD. Un changement d’origine avant tout le calcul pourrait aussi déplacer l’affectation. Le produit scalaire avec la direction externe moyenne de la source échoue sur les deux faces initialement difficiles quand la source est SGD.

Le lecteur corrigé restitue **14 listes sur 14 dans chaque sens**, soit 896 attributions correctes par sens, avec des réseaux réutilisés. [Origines et sous-groupes](origine.csv) · [Lecteur](corriger.py) · [Par face](corriger.csv).

## 3. Réfutation du transfert et témoin plus simple

Le [pari documenté](Transport.md) était qu’au moins un sens de transport impliquant Pythia resterait exact. Le résultat le réfute nettement avec les deux questions connues parmi les seize.

| Source → cible | Faces reconnues sur 14 | Lignes justes sur 896 | Listes entièrement justes |
|---|---:|---:|---:|
| SGD Smol → AdamW Smol | 14 | 896 | 14 |
| AdamW Smol → SGD Smol | 14 | 896 | 14 |
| SGD Smol → Pythia | 4 | 213 | 0 |
| AdamW Smol → Pythia | 4 | 209 | 0 |
| Pythia → SGD Smol | 2 | 206 | 0 |
| Pythia → AdamW Smol | 7 | 324 | 0 |

L’assertion de calibration parfaite de la source a d’abord échoué sur Pythia, 111 politiques correctes sur 128. On a conservé cette calibration dans le tableau et ajouté le témoin donnant les clés de source. Même avec ces clés, zéro liste entièrement juste sur les deux sens sortant de Pythia. En donnant seulement le numéro de la face cible, aucune liste parfaite non plus pour les quatre transports. Inverser l’ordre des lignes ne modifie aucune des affectations contrôlées. L’échec va au-delà de la seule reconnaissance de la face. La taille, le modèle et la dynamique changent ensemble.

**Témoin direct.** Si l’on connaît les sept textes d’apprentissage, maximiser directement la somme des produits des signes candidats par les sept variations orientées de la cible, parmi les quatorze faces et les bijections. On obtient les 14 listes Smol dans les deux régimes sans utiliser de source. Pour Pythia seulement 11 faces et 717 lignes, zéro liste exacte. Même en donnant la face, 815 lignes et une seule liste exacte. Avec cet accès riche, l’apport d’un transfert entre optimiseurs n’est donc pas démontré. Avec deux textes connus, la solution observée reste spécifique à ces banques. Aucun minimum du nombre de requêtes n’est établi.

[Contrôles](transport213.py) · [Bilan](resultats213.csv) · [Toutes les affectations agrégées par face](transport213.csv)

Une réplication réellement nouvelle devrait conserver la règle et le choix des deux questions sans les réajuster après examen, varier l’initialisation et le catalogue, masquer les clés du côté de l’évaluateur et garder les 14 succès comme critère strict. On n’a ici ni parcours industriel ni catalogue exhaustif des préférences de Tülu.
